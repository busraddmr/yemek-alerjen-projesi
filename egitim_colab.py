# -*- coding: utf-8 -*-
"""
egitim_colab.py — YEDEK eğitim scripti (YOLO11s).

EVREN eğitilen best.pt'yi İNDİRTMİYORSA bu kullanılır. Google Colab'da
(ücretsiz GPU) veya GPU'lu bir makinede çalışır. Çıktı: best.pt → FastAPI
sunucusunun kök klasörüne konur, sistem otomatik gerçek modele geçer.

------------------------------------------------------------------
COLAB ADIMLARI
------------------------------------------------------------------
1. Colab'da Çalışma Zamanı > Çalışma zamanı türünü değiştir > GPU (T4).
2. Y5 formatında dışa aktardığınız veri setini (images/ labels/ data.yaml)
   Drive'a yükleyin veya zip olarak atıp açın.
3. Aşağıdaki hücreleri sırayla çalıştırın:

    !pip install ultralytics
    from google.colab import drive; drive.mount('/content/drive')
    !python egitim_colab.py --data "/content/drive/MyDrive/.../data.yaml"

4. Bitince en iyi ağırlık: runs/detect/yemek_yolo11s/weights/best.pt
   Onu indirin (files.download) ve yemek_proje/best.pt olarak koyun.
------------------------------------------------------------------

NOT (md.9): data.yaml'daki train/val/test ayrımı servis_id'ye göre yapılmış
olmalı. Rastgele bölünmüş veriyle eğitim doğruluğu YAPAY şişer.
"""

import argparse


def egit(data_yaml, model="yolo11s.pt", epoch=100, imgsz=640, batch=16,
         ad="yemek_yolo11s"):
    from ultralytics import YOLO

    # Önceden eğitilmiş YOLO11s ağırlığından başla (transfer learning)
    net = YOLO(model)

    net.train(
        data=data_yaml,
        epochs=epoch,
        imgsz=imgsz,
        batch=batch,
        patience=30,          # 30 epoch iyileşme yoksa erken dur
        name=ad,
        # 1366 fotoğraf için ılımlı augmentasyon (ezberlemeyi azaltır)
        hsv_h=0.015, hsv_s=0.7, hsv_v=0.4,
        fliplr=0.5, degrees=5.0, translate=0.1, scale=0.3,
        mosaic=1.0, close_mosaic=10,
    )

    # Test kümesinde değerlendirme (rapordaki P/R/F1/mAP için)
    metrikler = net.val(data=data_yaml, split="test")
    print("\n=== TEST METRİKLERİ (rapora) ===")
    print(f"mAP50     : {metrikler.box.map50:.4f}")
    print(f"mAP50-95  : {metrikler.box.map:.4f}")
    print(f"Precision : {metrikler.box.mp:.4f}")
    print(f"Recall    : {metrikler.box.mr:.4f}")
    print("Sınıf bazında P/R için metrikler.box sonuçlarına bakın.")
    print("\nEn iyi ağırlık: runs/detect/%s/weights/best.pt" % ad)
    print("Bunu yemek_proje/best.pt olarak kopyalayın.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="data.yaml yolu")
    ap.add_argument("--model", default="yolo11s.pt")
    ap.add_argument("--epoch", type=int, default=100)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=16)
    args = ap.parse_args()
    egit(args.data, args.model, args.epoch, args.imgsz, args.batch)
