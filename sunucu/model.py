# -*- coding: utf-8 -*-
"""
Model katmanı — ÇOKLU MODEL destekli.

EVREN/Colab/HPC'de eğitilen her ağırlık `modeller/` klasörüne konur:

    modeller/
      yolo11s_e100.pt
      yolo11m_e150.pt
      yolo26s_e100.pt
      ...

Sunucu açılışta bu klasörü tarar ve AKTİF modeli yükler. Aktif model
`/model-sec` ile sunucu çalışırken değiştirilebilir (yeniden başlatma yok) —
mobil uygulamada hiçbir değişiklik gerekmez, telefon her zaman "o an aktif
olan" modeli kullanır. Modelleri tek tek denemek böyle yapılır:

    python model_sec.py yolo11m_ham      # laptopta modeli değiştir
    (telefonda fotoğraf çek -> sonucu not et)
    python model_sec.py yolov8m_ham      # sonraki modele geç

`YEMEK_MODEL` ortam değişkeni her şeyin önüne geçer: `YEMEK_MODEL=sahte`
ağırlıklardan bağımsız sabit tespitler verir (testler bunu kullanır).

Hangi modelin açılışta yükleneceği `modeller/aktif.txt` dosyasında yazar
(`python model_sec.py <ad> --kalici` bunu yazar). Dosya yoksa alfabetik ilk
model kullanılır.

Üç uygulama var:
  - SahteModel : hiç ağırlık YOKKEN boru hattını test eder (sabit tespitler).
  - YoloModel  : gerçek .pt ile tahmin (ultralytics gerekir).
  - ModelDeposu: modelleri bulur, tembel yükler, önbellekte tutar, aktifi seçer.

ÖNEMLİ: sınıf isimleri her modelin KENDİ sırasından (model.names) okunur,
siniflar.txt'den DEĞİL. Farklı modeller farklı sınıf sırasıyla eğitilmiş
olabilir; siniflar.txt yalnızca tutarlılık denetimi içindir.
"""

import os
from pathlib import Path

PROJE = Path(__file__).parent.parent
MODELLER_KLASORU = PROJE / "modeller"
ESKI_AGIRLIK = PROJE / "best.pt"      # geriye dönük uyumluluk (kök dizin)
AKTIF_DOSYASI = MODELLER_KLASORU / "aktif.txt"   # seçilen modelin adı


NL_KARAKTERI = chr(10)


def siniflari_oku():
    with open(PROJE / "siniflar.txt", encoding="utf-8") as f:
        return [s.strip() for s in f if s.strip()]


def siniflar_modelden(model):
    """Ağırlık dosyasındaki sınıf haritasını ({0:'ad'}) id sırasına göre listeler."""
    adlar = model.names
    if isinstance(adlar, dict):
        return [adlar[i] for i in sorted(adlar)]
    return list(adlar)


def siniflari_dogrula(model_siniflari):
    """Modelin sınıf KÜMESİ siniflar.txt ile aynı mı? Değilse hata fırlatır.

    Sıra farkı normaldir (model kendi sırasını kullanır). Ama bir sınıf eksik ya
    da fazlaysa yanlış yemeğe alerjen türetilir.

    NOT: Çoklu model düzeninde YoloModel bunu ÇAĞIRMAZ; onun yerine uyumsuzluğu
    `self.uyumsuzluk` alanına yazıp /durum ile dışarı verir (denenen her ağırlık
    sunucuyu düşürmesin diye). Bu fonksiyon tek bir ağırlığı sert biçimde
    doğrulamak isteyen betikler ve testler için durur.
    """
    beklenen = set(siniflari_oku())
    gelen = set(model_siniflari)
    if beklenen != gelen:
        raise ValueError(
            "Model sınıfları siniflar.txt ile uyuşmuyor. "
            f"Modelde olmayan: {sorted(beklenen - gelen)} | "
            f"Fazladan: {sorted(gelen - beklenen)}"
        )


# ---------------------------------------------------------------------------
# top-2 türetme (test edilebilir olsun diye modül düzeyinde)
# ---------------------------------------------------------------------------

def iou(a, b):
    """İki xyxy kutunun kesişim/birleşim oranı."""
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    kesisim = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    if kesisim <= 0:
        return 0.0
    alan_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    alan_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    return kesisim / (alan_a + alan_b - kesisim)


def top2_esle(ham, w, h, iou_esigi=0.5):
    """Ham kutuları (sinif_id, guven, xyxy) tespit listesine çevirir.

    AYNI YERDEKİ (IoU >= esik) farklı sınıf kutusu, o tespitin top-2'si sayılır.
    Modelin iki yemek arasında kaldığı durum budur; sunucu bunu 'kararsız'
    (md.10) kararında kullanır. Her kutu en çok bir kez eşlenir.
    """
    ham = sorted(ham, key=lambda d: -d["guven"])
    tespitler = []
    kullanilan = set()
    for i, t in enumerate(ham):
        if i in kullanilan:
            continue
        kullanilan.add(i)

        top2_id, top2_guven = None, 0.0
        for j, d in enumerate(ham):
            if j in kullanilan or d["sinif_id"] == t["sinif_id"]:
                continue
            if iou(t["xyxy"], d["xyxy"]) >= iou_esigi:
                top2_id, top2_guven = d["sinif_id"], d["guven"]
                kullanilan.add(j)
                break

        x1, y1, x2, y2 = t["xyxy"]
        tespitler.append({
            "sinif_id": t["sinif_id"],
            "guven": t["guven"],
            "guven_top2": top2_guven,
            "top2_sinif_id": top2_id,
            "kutu": ((x1 + x2) / 2 / w, (y1 + y2) / 2 / h,
                     (x2 - x1) / w, (y2 - y1) / h),
        })
    return tespitler


# ---------------------------------------------------------------------------
# Modeller
# ---------------------------------------------------------------------------

class SahteModel:
    """Sabit tespitler döndürür — sadece boru hattı testi için."""

    ad = "sahte"
    dosya = None

    def __init__(self):
        self.siniflar = siniflari_oku()

    def tahmin(self, goruntu_baytlari):
        # (sinif_id, guven_top1, guven_top2, (x,y,g,y))
        # Gerçekçi bir tepsi taklidi: bulgur(5), baklava(2), döner(7),
        # ve bir de kararsız örnek (pilav/bulgur yakın).
        return [
            {"sinif_id": 5, "guven": 0.91, "guven_top2": 0.12,
             "top2_sinif_id": 3, "kutu": (0.33, 0.60, 0.54, 0.31)},
            {"sinif_id": 2, "guven": 0.88, "guven_top2": 0.09,
             "top2_sinif_id": 1, "kutu": (0.19, 0.78, 0.26, 0.20)},
            {"sinif_id": 7, "guven": 0.79, "guven_top2": 0.20,
             "top2_sinif_id": 9, "kutu": (0.27, 0.22, 0.45, 0.30)},
            # kararsız: pilav(3) vs bulgur(5) yakın
            {"sinif_id": 3, "guven": 0.52, "guven_top2": 0.46,
             "top2_sinif_id": 5, "kutu": (0.70, 0.55, 0.38, 0.28)},
            # kategori belirsiz: corba_diger düşük güven
            {"sinif_id": 13, "guven": 0.34, "guven_top2": 0.10,
             "top2_sinif_id": 11, "kutu": (0.80, 0.20, 0.22, 0.18)},
        ]


class YoloModel:
    """Gerçek YOLO modeli (.pt). ultralytics gerektirir."""

    def __init__(self, agirlik, ad=None):
        from ultralytics import YOLO  # yalnızca gerçek model kullanılırsa import
        self.dosya = str(agirlik)
        self.ad = ad or Path(agirlik).stem
        self.model = YOLO(self.dosya)

        # Sınıf isimleri MODELİN kendi sırasından okunur (bkz. modül açıklaması).
        adlar = self.model.names
        self.siniflar = [adlar[i] for i in range(len(adlar))]

        # siniflar.txt yalnızca tutarlılık denetimi için: isim kümeleri aynı mı?
        self.uyumsuzluk = None
        beklenen = set(siniflari_oku())
        if beklenen != set(self.siniflar):
            eksik = sorted(beklenen - set(self.siniflar))
            fazla = sorted(set(self.siniflar) - beklenen)
            self.uyumsuzluk = {"eksik": eksik, "fazla": fazla}
            print(f"[model:{self.ad}] UYARI: sınıflar siniflar.txt ile örtüşmüyor. "
                  f"siniflar.txt'de olup modelde olmayan: {eksik}; "
                  f"modelde olup siniflar.txt'de olmayan: {fazla}")

    def tahmin(self, goruntu_baytlari, guven_esigi=0.25):
        """Görüntü baytlarından tespit listesi üretir.

        top-2 bilgisi: YOLO her kutu için yalnızca kazanan sınıfı döndürür,
        ham sınıf olasılıklarını vermez. Bu yüzden 'kararsız' durumu (md.10)
        için top-2, AYNI YERDEKİ (IoU yüksek) başka sınıf kutularından
        türetilir — gerçekte modelin iki sınıf arasında kaldığı durum budur.
        """
        import numpy as np
        import cv2
        dizi = np.frombuffer(goruntu_baytlari, dtype=np.uint8)
        goruntu = cv2.imdecode(dizi, cv2.IMREAD_COLOR)
        if goruntu is None:
            raise ValueError("Görüntü çözümlenemedi (bozuk veya desteklenmeyen format).")

        # agnostic_nms=False: aynı yerde farklı sınıf kutuları korunur ->
        # top-2 türetilebilir.
        sonuc = self.model(goruntu, verbose=False, conf=guven_esigi)[0]

        h, w = goruntu.shape[:2]
        ham = []
        for kutu in sonuc.boxes:
            x1, y1, x2, y2 = kutu.xyxy[0].tolist()
            ham.append({
                "sinif_id": int(kutu.cls[0]),
                "guven": float(kutu.conf[0]),
                "xyxy": (x1, y1, x2, y2),
            })
        return top2_esle(ham, w, h)


# ---------------------------------------------------------------------------
# Model deposu — birden fazla ağırlığı yönetir
# ---------------------------------------------------------------------------

class ModelDeposu:
    """`modeller/` klasöründeki tüm .pt dosyalarını yönetir.

    - `adlar()`      : bulunan model adları (dosya adı, uzantısız)
    - `al(ad)`       : modeli (tembel) yükler, önbellekte tutar
    - `aktif`        : o an seçili model
    - `sec(ad)`      : aktif modeli değiştirir
    """

    def __init__(self, klasor=MODELLER_KLASORU):
        self.klasor = Path(klasor)
        self._onbellek = {}      # ad -> YoloModel / SahteModel
        self._hatalar = {}       # ad -> hata metni
        self._aktif_ad = None
        self._zorlanan = None    # YEMEK_MODEL ile zorlanan model
        self.tara()

    # -- bulma -------------------------------------------------------------
    def tara(self):
        """Klasörü (yeniden) tarar. Model eklenince /modeller?tara=1 ile çağrılır."""
        bulunan = {}
        if self.klasor.is_dir():
            for p in sorted(self.klasor.rglob("*.pt")):
                bulunan[p.stem] = p
        if ESKI_AGIRLIK.exists() and "best" not in bulunan:
            bulunan["best"] = ESKI_AGIRLIK      # eski düzen: kökteki best.pt
        self._dosyalar = bulunan

        # Aktif model seçim sırası:
        #   1) YEMEK_MODEL ortam değişkeni (testler ve hızlı deneme için;
        #      YEMEK_MODEL=sahte ağırlıklardan bağımsız sabit davranış verir)
        #   2) modeller/aktif.txt (kalıcı seçim)
        #   3) alfabetik ilk model
        zorlanan = os.environ.get("YEMEK_MODEL", "").strip()
        if zorlanan:
            self._zorlanan = zorlanan
            self._aktif_ad = None if zorlanan == "sahte" else zorlanan
            return self._dosyalar

        # Aktif model silinmişse veya ilk taramaysa: önce aktif.txt'ye bak,
        # yoksa alfabetik ilk model.
        if self._aktif_ad not in self._dosyalar:
            kayitli = self._kayitli_aktif()
            self._aktif_ad = (kayitli if kayitli in self._dosyalar
                              else next(iter(self._dosyalar), None))
        return self._dosyalar

    def _kayitli_aktif(self):
        """modeller/aktif.txt içindeki model adı (seçim kalıcı olsun diye)."""
        try:
            return AKTIF_DOSYASI.read_text(encoding="utf-8").strip() or None
        except OSError:
            return None

    def kalici_yap(self, ad=None):
        """Seçilen modeli aktif.txt'ye yazar: sunucu bir daha açıldığında da bu."""
        ad = ad or self._aktif_ad
        if not ad:
            return None
        AKTIF_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
        AKTIF_DOSYASI.write_text(ad + NL_KARAKTERI, encoding="utf-8")
        return ad

    def adlar(self):
        return list(self._dosyalar.keys())

    def karsilastirma_adlari(self):
        """Karşılaştırmaya girecek modeller.

        YEMEK_MODEL ile bir model zorlanmışsa karşılaştırma da onunla
        sınırlıdır — testler ve "tek modelle çalış" durumu için.
        """
        if self._zorlanan:
            return [self._zorlanan]
        return self.adlar() or ["sahte"]

    def bilgi(self):
        """Mobil için model listesi (yükleme yapmadan)."""
        liste = []
        for ad, yol in self._dosyalar.items():
            liste.append({
                "ad": ad,
                "dosya": yol.name,
                "boyut_mb": round(yol.stat().st_size / 1e6, 1),
                "yuklu": ad in self._onbellek,
                "hata": self._hatalar.get(ad),
                "aktif": ad == self._aktif_ad,
            })
        return liste

    # -- yükleme -----------------------------------------------------------
    def al(self, ad=None):
        """Modeli döndürür. ad=None -> aktif model. Hiç model yoksa SahteModel."""
        ad = ad or self._aktif_ad
        if ad is None:
            return self._sahte()
        if ad == "sahte":
            return self._sahte()
        if ad in self._onbellek:
            return self._onbellek[ad]
        if ad not in self._dosyalar:
            raise KeyError(f"Model bulunamadı: {ad}. Mevcut: {self.adlar()}")
        try:
            print(f"[model] yükleniyor: {ad} ({self._dosyalar[ad].name})")
            m = YoloModel(self._dosyalar[ad], ad=ad)
            self._onbellek[ad] = m
            self._hatalar.pop(ad, None)
            return m
        except Exception as e:
            self._hatalar[ad] = str(e)
            print(f"[model] {ad} yüklenemedi ({e}); sahte modele düşülüyor.")
            return self._sahte()

    def _sahte(self):
        if "sahte" not in self._onbellek:
            print("[model] SAHTE model kullanılıyor (boru hattı testi). "
                  "modeller/ klasörüne .pt koyunca gerçek modele geçer.")
            self._onbellek["sahte"] = SahteModel()
        return self._onbellek["sahte"]

    # -- aktif -------------------------------------------------------------
    @property
    def aktif_ad(self):
        if self._zorlanan:
            return self._zorlanan
        return self._aktif_ad or "sahte"

    @property
    def aktif(self):
        return self.al(self._aktif_ad)

    def sec(self, ad):
        """Aktif modeli değiştirir ve hemen yükler (mobil anında denesin diye)."""
        if ad != "sahte" and ad not in self._dosyalar:
            raise KeyError(f"Model bulunamadı: {ad}. Mevcut: {self.adlar()}")
        self._aktif_ad = None if ad == "sahte" else ad
        m = self.al(ad)
        self._aktif_ad = ad if ad != "sahte" else None
        return m


# Geriye dönük uyumluluk: eski kod `model_yukle()` çağırıyordu.
def model_yukle(ad=None):
    """Tek model döndürür (eski API). Yeni kod ModelDeposu kullanmalı."""
    return ModelDeposu().al(ad)
