# -*- coding: utf-8 -*-
"""
FastAPI çıkarım sunucusu.

Akış: fotoğraf -> model (tespit) -> eşik mantığı (durum) -> alerjen türetme
      -> API_SOZLESMESI.md formatında JSON.

Çalıştır:
    uvicorn sunucu.main:app --host 0.0.0.0 --port 8000
Tarayıcıda otomatik dokümantasyon: http://localhost:8000/docs
"""

import sys
from pathlib import Path

# Proje kökünü yola ekle (alerjen_hesapla'yı import için)
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import alerjen_hesapla as ah
from sunucu.model import model_yukle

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
MODEL = model_yukle()
SINIFLAR = MODEL.siniflar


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


def tespiti_isle(t: dict) -> dict:
    """Ham tespiti (sinif_id, guven...) API sözleşmesi formatına çevirir."""
    sinif_adi = SINIFLAR[t["sinif_id"]]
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
        top2_adi = SINIFLAR[top2_id]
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
    return {"servis": "Yemek Tanıma ve Alerjen API", "model": type(MODEL).__name__,
            "esikler": {"tau1": TAU1, "tau2": TAU2, "delta": DELTA}}


@app.get("/saglik")
def saglik():
    """Mobil uygulama başlangıçta sunucuya ulaşabiliyor mu diye bunu çağırır."""
    return {
        "durum": "ayakta",
        "model": type(MODEL).__name__,
        "gercek_model": type(MODEL).__name__ == "YoloModel",
        "yemek_sayisi": len(YEMEKLER),
        "alerjen_grubu_sayisi": len(GRUPLAR),
    }


@app.get("/alerjen-db")
def alerjen_db():
    """14 alerjen grubunun tanımları (mobil taraf açıklama göstermek için)."""
    return {"gruplar": GRUPLAR}


@app.post("/analiz")
async def analiz(dosya: UploadFile = File(...)):
    try:
        baytlar = await dosya.read()
        ham_tespitler = MODEL.tahmin(baytlar)
        tespitler = [tespiti_isle(t) for t in ham_tespitler]
        return {"basarili": True, "tespitler": tespitler}
    except Exception as e:
        return {"basarili": False, "hata": str(e)}
