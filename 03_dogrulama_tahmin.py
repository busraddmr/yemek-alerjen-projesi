# -*- coding: utf-8 -*-
"""
03_dogrulama_tahmin.py — best.pt'yi doğrulama kümesinde çalıştırıp
`esik_tarama.py`'ın beklediği CSV'yi üretir.

NEDEN: md.11 τ1/τ2/δ eşiklerinin keyfî seçilmemesini, doğrulama kümesinde
taranıp gerekçelendirilmesini istiyor. `esik_tarama.py` taramayı yapıyor ama
girdi olarak `dosya,gercek_sinif,tahmin_sinif,guven` sütunlu bir CSV bekliyor.
Bu script o CSV'yi üretir; aradaki eksik halka buydu.

EŞLEŞTİRME MANTIĞI: Her görüntü için YOLO etiket dosyasındaki EN BÜYÜK alanlı
kutu "o görüntünün gerçek sınıfı" sayılır; modelin aynı görüntüdeki EN YÜKSEK
güvenli tespiti de "tahmin" sayılır. esik_tarama.py görüntü düzeyinde
çalıştığı için bu basitleştirme gerekli; raporda böyle belirtilmeli.

KULLANIM:
    python 03_dogrulama_tahmin.py <veri_klasoru> --kume val
    python esik_tarama.py --girdi dogrulama_tahmin.csv

<veri_klasoru> içinde images/<kume>/ ve labels/<kume>/ olmalı (YOLO düzeni).
Sınıf adları best.pt'den okunur — siniflar.txt'den DEĞİL (sıra farkı tuzağı,
bkz. README). Etiket dosyalarındaki sınıf id'leri de aynı haritaya göre
çözülür; veri seti farklı bir sırayla dışa aktarıldıysa sonuç anlamsız olur,
bu yüzden --siniflar ile harici bir liste verilebilir.
"""

import sys
import csv
import argparse
from pathlib import Path

UZANTILAR = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def etiket_oku(yol: Path):
    """YOLO etiket dosyasından en büyük alanlı kutunun sınıf id'sini döndürür."""
    if not yol.exists():
        return None
    en_iyi, en_alan = None, -1.0
    with open(yol, encoding="utf-8") as f:
        for satir in f:
            parca = satir.split()
            if len(parca) < 5:
                continue
            try:
                sid = int(float(parca[0]))
                g, y = float(parca[3]), float(parca[4])
            except ValueError:
                continue
            alan = g * y
            if alan > en_alan:
                en_alan, en_iyi = alan, sid
    return en_iyi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("veri_klasoru", help="images/ ve labels/ içeren klasör")
    ap.add_argument("--kume", default="val", help="val | test | train (varsayılan val)")
    ap.add_argument("--agirlik", default="best.pt")
    ap.add_argument("--cikti", default="dogrulama_tahmin.csv")
    ap.add_argument("--conf", type=float, default=0.01,
                    help="Çok düşük tutulur: eşik taraması zaten üstünde yapılacak")
    ap.add_argument("--siniflar", default=None,
                    help="Etiket id->ad haritası için harici liste dosyası "
                         "(satır başına bir ad). Varsayılan: ağırlıktan oku.")
    a = ap.parse_args()

    kok = Path(a.veri_klasoru)
    img_dir = kok / "images" / a.kume
    lbl_dir = kok / "labels" / a.kume
    if not img_dir.is_dir():
        sys.exit(f"HATA: {img_dir} yok.")
    if not lbl_dir.is_dir():
        sys.exit(f"HATA: {lbl_dir} yok. Etiketler olmadan gerçek sınıf bilinemez.")

    from ultralytics import YOLO
    sys.path.insert(0, str(Path(__file__).parent))
    from sunucu.model import siniflar_modelden

    model = YOLO(a.agirlik)
    model_siniflari = siniflar_modelden(model)
    if a.siniflar:
        etiket_siniflari = [s.strip() for s in
                            Path(a.siniflar).read_text(encoding="utf-8").splitlines()
                            if s.strip()]
        print(f"[not] Etiket haritası {a.siniflar} dosyasından okundu "
              f"({len(etiket_siniflari)} sınıf).")
    else:
        etiket_siniflari = model_siniflari
    print(f"[not] Model sınıf sayısı: {len(model_siniflari)}")

    goruntuler = [p for p in sorted(img_dir.rglob("*"))
                  if p.suffix.lower() in UZANTILAR]
    if not goruntuler:
        sys.exit(f"HATA: {img_dir} içinde görüntü yok.")
    print(f"[not] {len(goruntuler)} görüntü işlenecek...")

    satirlar, etiketsiz = [], 0
    for i, yol in enumerate(goruntuler, 1):
        sid = etiket_oku(lbl_dir / (yol.stem + ".txt"))
        if sid is None or sid >= len(etiket_siniflari):
            etiketsiz += 1
            continue
        gercek = etiket_siniflari[sid]

        sonuc = model(str(yol), conf=a.conf, verbose=False)[0]
        if len(sonuc.boxes):
            en = max(sonuc.boxes, key=lambda k: float(k.conf[0]))
            tahmin = model_siniflari[int(en.cls[0])]
            guven = float(en.conf[0])
        else:
            tahmin, guven = "", 0.0   # hiç tespit yok: güven 0, her eşiğin altında

        satirlar.append({"dosya": yol.name, "gercek_sinif": gercek,
                         "tahmin_sinif": tahmin, "guven": round(guven, 4)})
        if i % 100 == 0:
            print(f"  {i}/{len(goruntuler)}")

    with open(a.cikti, "w", newline="", encoding="utf-8") as f:
        yaz = csv.DictWriter(f, fieldnames=["dosya", "gercek_sinif",
                                            "tahmin_sinif", "guven"])
        yaz.writeheader()
        yaz.writerows(satirlar)

    print(f"\nYazıldı: {a.cikti}  ({len(satirlar)} satır)")
    if etiketsiz:
        print(f"[uyarı] {etiketsiz} görüntü etiketsiz/geçersiz, atlandı.")
    print(f"\nSonraki adım:\n    python esik_tarama.py --girdi {a.cikti}")


if __name__ == "__main__":
    main()
