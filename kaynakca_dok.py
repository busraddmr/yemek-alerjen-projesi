"""Reçete kaynaklarını rapor kaynakçası formatında döker.

Kullanım:
    python kaynakca_dok.py            # ekrana yaz
    python kaynakca_dok.py --dosya    # kaynakca_recete.md olarak kaydet

Kaynak: veritabani/yemekler.json (her yemek icin >= 2 kaynak, URL + erisim tarihi).
Rapor §8 ve RAPOR_SUNUM_HAZIRLIK.md §6'da kullanilir.
Bilimsel referans kurali (dokumanin md.8'i): internet kaynaklarinda URL +
erisim tarihi zorunludur.
"""

import argparse
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
YEMEKLER = KOK / "veritabani" / "yemekler.json"


def satirlari_uret():
    """Her kaynak icin (yemek_adi, kaynakca_satiri) uretir."""
    with open(YEMEKLER, encoding="utf-8") as f:
        yemekler = json.load(f)["yemekler"]

    for veri in yemekler.values():
        ad = veri["ad"]
        for kaynak in veri.get("kaynaklar", []):
            baslik = kaynak["baslik"]
            url = kaynak["url"]
            tarih = kaynak["erisim_tarihi"]
            # Bilimsel format: Baslik. URL (Erisim tarihi: GG.AA.YYYY)
            g, a, y = tarih.split("-")[::-1]
            satir = f"{baslik}. {url} (Erişim tarihi: {g}.{a}.{y})"
            yield ad, satir


def main():
    sys.stdout.reconfigure(encoding="utf-8")

    ayristirici = argparse.ArgumentParser(description=__doc__)
    ayristirici.add_argument(
        "--dosya", action="store_true",
        help="kaynakca_recete.md dosyasina yaz (ekrana yazmak yerine)",
    )
    args = ayristirici.parse_args()

    satirlar = list(satirlari_uret())

    cikti = ["# Reçete Kaynakları — Rapor Kaynakçası", ""]
    cikti.append(f"Toplam {len(satirlar)} kaynak, "
                 f"{len({ad for ad, _ in satirlar})} yemek.")
    cikti.append("")

    onceki = None
    for ad, satir in satirlar:
        if ad != onceki:
            cikti.append(f"**{ad}**")
            onceki = ad
        cikti.append(f"- {satir}")
    cikti.append("")

    metin = "\n".join(cikti)

    if args.dosya:
        hedef = KOK / "kaynakca_recete.md"
        hedef.write_text(metin, encoding="utf-8")
        print(f"Yazildi: {hedef} ({len(satirlar)} kaynak)")
    else:
        print(metin)


if __name__ == "__main__":
    main()
