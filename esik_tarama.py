# -*- coding: utf-8 -*-
"""
esik_tarama.py — τ1 güven eşiğini doğrulama kümesinde tarar (dokümanın md.11'i).

Mantık: 9 gerçek sınıfı DOĞRU tanıma ile "diğer"/bilinmeyen örnekleri DOĞRU
reddetme arasındaki dengeyi en iyi kuran τ1'i bulur. Her eşik için duyarlılık
(sensitivity) ve seçicilik (specificity) hesaplanır; Youden J = duy + seç - 1
en yüksek olan nokta önerilir. Sonuç tablosu rapora konur (eşik eğrisi).

GİRDİ: doğrulama kümesi tahminleri CSV'si. Sütunlar:
    dosya, gercek_sinif, tahmin_sinif, guven
  - gercek_sinif: gerçek etiket (örn. yardimci_yemek_bulgur veya *_diger)
  - tahmin_sinif: modelin dediği
  - guven: modelin güveni (0-1)

Bu CSV, eğitilmiş modelin doğrulama kümesindeki çıktısından üretilir
(YOLO .val veya predict ile). Model yokken ornek_tahminler.csv ile test edilebilir.

Kullanım:
    python esik_tarama.py --girdi ornek_tahminler.csv
    python esik_tarama.py --girdi dogrulama_tahmin.csv --cikti rapor
"""

import argparse
import csv
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _diger_mi(sinif: str) -> bool:
    return sinif.endswith("_diger")


def tara(kayitlar, alt=0.30, ust=0.90, adim=0.05):
    """Her eşik için duyarlılık/seçicilik/Youden J hesaplar."""
    gercek_olumlu = [k for k in kayitlar if not _diger_mi(k["gercek_sinif"])]
    gercek_olumsuz = [k for k in kayitlar if _diger_mi(k["gercek_sinif"])]

    sonuclar = []
    esik = alt
    while esik <= ust + 1e-9:
        # Tanınmış sayılmak için: eşik üstü VE tahmin doğru
        dogru_tanima = sum(
            1 for k in gercek_olumlu
            if k["guven"] >= esik and k["tahmin_sinif"] == k["gercek_sinif"]
        )
        # Doğru reddetme: 'diğer' örneği eşik ALTINDA kalmış (tanınamadı denmiş)
        dogru_reddetme = sum(1 for k in gercek_olumsuz if k["guven"] < esik)

        duyarlilik = dogru_tanima / len(gercek_olumlu) if gercek_olumlu else 0.0
        secicilik = dogru_reddetme / len(gercek_olumsuz) if gercek_olumsuz else 0.0
        youden = duyarlilik + secicilik - 1
        sonuclar.append({
            "esik": round(esik, 2),
            "duyarlilik": round(duyarlilik, 4),
            "secicilik": round(secicilik, 4),
            "youden_j": round(youden, 4),
        })
        esik += adim
    return sonuclar


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--girdi", required=True, help="Tahmin CSV'si")
    ap.add_argument("--cikti", default=".", help="esik_tarama_sonuc.csv klasörü")
    args = ap.parse_args()

    yol = Path(args.girdi)
    if not yol.exists():
        print(f"[HATA] Dosya yok: {yol}")
        return 1

    kayitlar = []
    with open(yol, encoding="utf-8") as f:
        for satir in csv.DictReader(f):
            try:
                satir["guven"] = float(satir["guven"])
            except (KeyError, ValueError):
                continue
            kayitlar.append(satir)

    if not kayitlar:
        print("[HATA] Geçerli satır yok. Sütunlar: dosya,gercek_sinif,tahmin_sinif,guven")
        return 1

    sonuclar = tara(kayitlar)
    en_iyi = max(sonuclar, key=lambda s: s["youden_j"])

    print("=" * 56)
    print("EŞİK TARAMASI (τ1) — md.11")
    print("=" * 56)
    print(f"{'eşik':>6} {'duyarlılık':>12} {'seçicilik':>12} {'Youden J':>10}")
    for s in sonuclar:
        isaret = "  <-- önerilen" if s is en_iyi else ""
        print(f"{s['esik']:>6} {s['duyarlilik']:>12} {s['secicilik']:>12} "
              f"{s['youden_j']:>10}{isaret}")

    print("\n" + "-" * 56)
    print(f"ÖNERİLEN τ1 = {en_iyi['esik']}  "
          f"(duyarlılık {en_iyi['duyarlilik']}, seçicilik {en_iyi['secicilik']})")
    print("Bu tabloyu/eğriyi rapora koy (md.11: eşik nasıl belirlendi).")

    cikti = Path(args.cikti) / "esik_tarama_sonuc.csv"
    with open(cikti, "w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=["esik", "duyarlilik", "secicilik", "youden_j"])
        yazici.writeheader()
        yazici.writerows(sonuclar)
    print(f"CSV yazıldı -> {cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
