# -*- coding: utf-8 -*-
"""
FastAPI çıkarım sunucusu.

Akış: fotoğraf -> model (tespit) -> eşik mantığı (durum) -> alerjen türetme
      -> API_SOZLESMESI.md formatında JSON.

ÇOKLU MODEL: `modeller/` klasöründeki her .pt bir "model" olarak görünür.
  GET  /modeller              -> liste + hangisi aktif
  POST /model-sec?ad=...      -> aktif modeli değiştir (yeniden başlatma yok)
  POST /analiz?model=...      -> tek seferlik başka modelle analiz
  POST /karsilastir           -> AYNI fotoğrafı TÜM modellerle analiz et
Mobil uygulama bu uç noktalarla modelleri tek tek deneyip karşılaştırır.

Çalıştır:
    uvicorn sunucu.main:app --host 0.0.0.0 --port 8000
Tarayıcıda otomatik dokümantasyon: http://localhost:8000/docs
"""

import sys
from pathlib import Path

# Proje kökünü yola ekle (alerjen_hesapla'yı import için)
sys.path.insert(0, str(Path(__file__).parent.parent))

import time

from fastapi import FastAPI, File, UploadFile, Query
from fastapi.middleware.cors import CORSMiddleware

import alerjen_hesapla as ah
from sunucu.model import ModelDeposu

# ----------------------------------------------------------------------------
# EŞİKLER — şimdilik makul varsayılanlar. NİHAİ değerler doğrulama kümesinde
# 0.30–0.90 taranarak seçilecek ve eğrisi rapora konacak (dokümanın md.11'i).
# ----------------------------------------------------------------------------
TAU1 = 0.60   # alt sınıf güven eşiği: altındaysa yemek adı söylenmez
TAU2 = 0.30   # kategori güven eşiği: üstündeyse kategori söylenir
DELTA = 0.15  # top-1/top-2 farkı bundan küçükse "kararsız" (iki yemek birlikte)

app = FastAPI(title="Yemek Tanıma ve Alerjen API")

# Mobil uygulamanın (farklı IP) erişebilmesi için
app.add_middleware(
    CORSMiddleware, allow_origins=["*"],
    allow_methods=["*"], allow_headers=["*"],
)

# Başlangıçta bir kez yükle
GRUPLAR, ICERIK_ALERJEN, YEMEKLER = ah.veritabanini_yukle()
DEPO = ModelDeposu()          # modeller/ klasörünü tarar


# Beş üst kategori (dokümanın sabit listesi). Sınıf adı bunlardan biriyle başlar.
# Uzun olan önce denenir ki 'ana_yemek' 'ana' ile karışmasın.
KATEGORILER = ["yardimci_yemek", "ana_yemek", "yan_urun", "tatli", "corba"]


def _kategori(sinif_adi: str) -> str:
    """'ana_yemek_et_doner' -> 'ana_yemek', 'corba_diger' -> 'corba'."""
    for kat in KATEGORILER:
        if sinif_adi.startswith(kat):
            return kat
    return sinif_adi.rsplit("_", 1)[0]  # beklenmedik durum için yedek


def _alerjen_blogu(yemek_anahtari: str) -> dict:
    """Bir yemek için içerik+alerjen türetir. 'diğer'/bilinmeyen ise None."""
    return ah.alerjen_turet(yemek_anahtari, GRUPLAR, ICERIK_ALERJEN, YEMEKLER)


def tespiti_isle(t: dict, siniflar: list) -> dict:
    """Ham tespiti (sinif_id, guven...) API sözleşmesi formatına çevirir.

    `siniflar` MODELE AİT sınıf listesidir — modeller arası sıra farklı
    olabileceği için her çağrıda ilgili modelin listesi geçirilir.
    """
    sinif_adi = siniflar[t["sinif_id"]]
    kategori = _kategori(sinif_adi)
    guven = t["guven"]
    cx, cy, gg, yy = t["kutu"]
    kutu = {"x": round(cx, 4), "y": round(cy, 4), "g": round(gg, 4), "y2": round(yy, 4)}

    temel = {
        "kategori": kategori,
        "yemek": None,
        "yemek_anahtari": None,
        "guven": round(guven, 3),
        "kutu": kutu,
        "icerik": [],
        "alerjenler": [],
        "olasi_alerjenler": [],
        "bilgi_notlari": [],
        "alternatifler": [],
        "uyari": ah.UYARI_METNI,
    }

    # 1) 'diğer' sınıfı: kategori biliniyor ama yemek adı yok -> md.9
    if sinif_adi.endswith("_diger"):
        temel["durum"] = "kategori_belirsiz"
        temel["uyari"] = ("Yemek tanınamadı. Lütfen yemekhane personeline "
                          "danışınız.")
        return temel

    # 2) Çok düşük güven: kategori bile söylenemiyor
    if guven < TAU2:
        temel["durum"] = "taninamadi"
        temel["kategori"] = None
        temel["uyari"] = ("Yemek tanınamadı. Lütfen yemekhane personeline "
                          "danışınız.")
        return temel

    # 3) Kararsız: top-1 ile top-2 yakın -> iki yemeği birlikte göster (md.10)
    fark = guven - t.get("guven_top2", 0.0)
    top2_id = t.get("top2_sinif_id")
    if fark < DELTA and top2_id is not None:
        top2_adi = siniflar[top2_id]
        if not top2_adi.endswith("_diger"):
            temel["durum"] = "kararsiz"
            a1 = _alerjen_blogu(sinif_adi)
            if a1:
                temel.update(yemek=a1["yemek"], yemek_anahtari=sinif_adi,
                             icerik=a1["icerik"], alerjenler=a1["alerjenler"],
                             olasi_alerjenler=a1["olasi_alerjenler"],
                             bilgi_notlari=a1["bilgi_notlari"])
            a2 = _alerjen_blogu(top2_adi)
            if a2:
                temel["alternatifler"].append({
                    "yemek": a2["yemek"], "yemek_anahtari": top2_adi,
                    "guven": round(t["guven_top2"], 3),
                    "icerik": a2["icerik"], "alerjenler": a2["alerjenler"],
                })
            return temel

    # 4) Alt sınıf güveni eşik altı ama kategori biliniyor -> kategori_belirsiz
    if guven < TAU1:
        temel["durum"] = "kategori_belirsiz"
        temel["uyari"] = (f"{kategori} — yemek tanınamadı. Lütfen yemekhane "
                          "personeline danışınız.")
        return temel

    # 5) Güvenle tanındı
    a = _alerjen_blogu(sinif_adi)
    temel["durum"] = "tanindi"
    if a:
        temel.update(yemek=a["yemek"], yemek_anahtari=sinif_adi,
                     icerik=a["icerik"], alerjenler=a["alerjenler"],
                     olasi_alerjenler=a["olasi_alerjenler"],
                     bilgi_notlari=a["bilgi_notlari"])
    return temel


@app.get("/")
def kok():
    return {"servis": "Yemek Tanıma ve Alerjen API",
            "aktif_model": DEPO.aktif_ad,
            "modeller": DEPO.adlar(),
            "esikler": {"tau1": TAU1, "tau2": TAU2, "delta": DELTA}}


@app.get("/saglik")
def saglik():
    """Mobil uygulama başlangıçta sunucuya ulaşabiliyor mu diye bunu çağırır."""
    model = DEPO.aktif
    return {
        "durum": "ayakta",
        "model": type(model).__name__,
        "aktif_model": DEPO.aktif_ad,
        "model_sayisi": len(DEPO.adlar()),
        "gercek_model": type(model).__name__ == "YoloModel",
        "yemek_sayisi": len(YEMEKLER),
        "alerjen_grubu_sayisi": len(GRUPLAR),
    }


@app.get("/modeller")
def modeller(tara: bool = False):
    """modeller/ klasöründeki ağırlıkların listesi.

    tara=true: klasörü YENİDEN tarar (sunucu açıkken yeni .pt eklendiyse).
    """
    if tara:
        DEPO.tara()
    return {"aktif": DEPO.aktif_ad, "modeller": DEPO.bilgi()}


@app.post("/model-sec")
def model_sec(ad: str = Query(..., description="model adı (uzantısız dosya adı)")):
    """Aktif modeli değiştirir. Mobilden tek dokunuşla model değiştirmek için."""
    try:
        bas = time.perf_counter()
        model = DEPO.sec(ad)
        sure = time.perf_counter() - bas
    except KeyError as e:
        return {"basarili": False, "hata": str(e), "modeller": DEPO.adlar()}
    return {
        "basarili": True,
        "aktif": DEPO.aktif_ad,
        "tip": type(model).__name__,
        "sinif_sayisi": len(model.siniflar),
        "yukleme_sn": round(sure, 2),
        "uyumsuzluk": getattr(model, "uyumsuzluk", None),
    }


@app.get("/alerjen-db")
def alerjen_db():
    """14 alerjen grubunun tanımları (mobil taraf açıklama göstermek için)."""
    return {"gruplar": GRUPLAR}


def _analiz_et(baytlar: bytes, model) -> dict:
    """Bir modelle analiz + süre ölçümü. Karşılaştırma için ortak yol."""
    bas = time.perf_counter()
    ham = model.tahmin(baytlar)
    sure_ms = round((time.perf_counter() - bas) * 1000)
    tespitler = [tespiti_isle(t, model.siniflar) for t in ham]
    return {
        "model": getattr(model, "ad", type(model).__name__),
        "sure_ms": sure_ms,
        "tespit_sayisi": len(tespitler),
        "tespitler": tespitler,
    }


@app.post("/analiz")
async def analiz(dosya: UploadFile = File(...),
                 model: str = Query(None, description="modeli tek seferlik değiştir")):
    """Fotoğrafı analiz eder.

    model parametresi verilirse AKTİF model değişmeden o modelle analiz yapılır
    (mobilde 'bu fotoğrafı şu modelle de dene' düğmesi için).
    """
    try:
        baytlar = await dosya.read()
        m = DEPO.al(model) if model else DEPO.aktif
        sonuc = _analiz_et(baytlar, m)
        return {"basarili": True, **sonuc}
    except Exception as e:
        return {"basarili": False, "hata": str(e)}


@app.post("/karsilastir")
async def karsilastir(dosya: UploadFile = File(...)):
    """AYNI fotoğrafı TÜM modellerle analiz eder — model seçimi için.

    Mobildeki "Tüm modellerle dene" düğmesi bunu çağırır. Her model için
    tespit sayısı, ortalama güven, süre ve tanınan yemekler döner; hangi
    modelin daha iyi olduğu yan yana görülür.
    """
    try:
        baytlar = await dosya.read()
        adlar = DEPO.karsilastirma_adlari()
        sonuclar = []
        for ad in adlar:
            try:
                s = _analiz_et(baytlar, DEPO.al(ad))
            except Exception as e:
                sonuclar.append({"model": ad, "hata": str(e), "tespitler": []})
                continue
            tanindi = [t for t in s["tespitler"] if t["durum"] == "tanindi"]
            guvenler = [t["guven"] for t in s["tespitler"]]
            s["ozet"] = {
                "tanindi": len(tanindi),
                "kararsiz": sum(1 for t in s["tespitler"] if t["durum"] == "kararsiz"),
                "belirsiz": sum(1 for t in s["tespitler"]
                                if t["durum"] in ("kategori_belirsiz", "taninamadi")),
                "ort_guven": round(sum(guvenler) / len(guvenler), 3) if guvenler else 0.0,
                "yemekler": [t["yemek"] for t in tanindi if t["yemek"]],
            }
            sonuclar.append(s)
        return {"basarili": True, "aktif": DEPO.aktif_ad, "sonuclar": sonuclar}
    except Exception as e:
        return {"basarili": False, "hata": str(e)}
