# -*- coding: utf-8 -*-
"""
Model katmanı.

İki uygulama var:
  - SahteModel: eğitilmiş ağırlık YOKKEN boru hattını test etmek için sabit
    tespitler döndürür. Yemekleri gerçekten tanımaz; sadece sistemin aktığını
    (fotoğraf -> tespit -> alerjen -> JSON) kanıtlar.
  - YoloModel: eğitim bitince best.pt ile GERÇEK tahmin. Şimdilik ultralytics
    kuruluysa çalışır; değilse SahteModel'e düşülür.

Sunucu sadece `model_yukle()` çağırır; hangi modelin geldiğini bilmek zorunda
değildir. Eğitim bitince tek değişiklik: AGIRLIK_DOSYASI'nı best.pt yapmak.
"""

from pathlib import Path

PROJE = Path(__file__).parent.parent
AGIRLIK_DOSYASI = PROJE / "best.pt"   # eğitim bitince buraya konur


def siniflari_oku():
    with open(PROJE / "siniflar.txt", encoding="utf-8") as f:
        return [s.strip() for s in f if s.strip()]


class SahteModel:
    """Sabit tespitler döndürür — sadece boru hattı testi için."""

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
    """Gerçek YOLO11 modeli (best.pt). ultralytics gerektirir."""

    def __init__(self, agirlik):
        from ultralytics import YOLO  # yalnızca gerçek model kullanılırsa import
        self.model = YOLO(str(agirlik))
        self.siniflar = siniflari_oku()

    def tahmin(self, goruntu_baytlari):
        import numpy as np
        import cv2
        dizi = np.frombuffer(goruntu_baytlari, dtype=np.uint8)
        goruntu = cv2.imdecode(dizi, cv2.IMREAD_COLOR)
        sonuc = self.model(goruntu, verbose=False)[0]

        tespitler = []
        h, w = goruntu.shape[:2]
        for kutu in sonuc.boxes:
            sinif_id = int(kutu.cls[0])
            guven = float(kutu.conf[0])
            x1, y1, x2, y2 = kutu.xyxy[0].tolist()
            cx = (x1 + x2) / 2 / w
            cy = (y1 + y2) / 2 / h
            gg = (x2 - x1) / w
            yy = (y2 - y1) / h
            tespitler.append({
                "sinif_id": sinif_id, "guven": guven,
                "guven_top2": 0.0, "top2_sinif_id": None,
                "kutu": (cx, cy, gg, yy),
            })
        return tespitler


def model_yukle():
    """best.pt varsa gerçek modeli, yoksa sahte modeli döndürür."""
    if AGIRLIK_DOSYASI.exists():
        try:
            print(f"[model] Gerçek model yükleniyor: {AGIRLIK_DOSYASI.name}")
            return YoloModel(AGIRLIK_DOSYASI)
        except Exception as e:
            print(f"[model] Gerçek model yüklenemedi ({e}); sahte modele düşülüyor.")
    print("[model] SAHTE model kullanılıyor (boru hattı testi). "
          "best.pt eklenince otomatik gerçek modele geçer.")
    return SahteModel()
