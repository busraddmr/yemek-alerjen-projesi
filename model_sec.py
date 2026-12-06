# -*- coding: utf-8 -*-
"""
model_sec.py — sunucunun kullandığı modeli değiştirir.

MOBİL UYGULAMA DEĞİŞMEZ. Telefon her zaman sunucuda "o an aktif" olan modelle
analiz yapar. Modelleri tek tek denemek için akış şu:

    python model_sec.py                      # modelleri listele, aktif olanı gör
    python model_sec.py yolo11m_arttırılmıs   # 1. modele geç
      -> telefondan tepsi fotoğrafı çek, sonucu MODEL_SKORLARI.md'ye yaz
    python model_sec.py yolo11m_ham           # 2. modele geç
      -> aynı tepsiyi tekrar çek, sonucu yaz
    ... dört model de bitince en iyisini seç:
    python model_sec.py <kazanan> --kalici    # sunucu bundan sonra bunu açar

Sunucu AÇIKSA: /model-sec çağrılır, model anında değişir (yeniden başlatma yok).
Sunucu KAPALIYSA: sadece modeller/aktif.txt yazılır, sunucu açılınca o yüklenir.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):          # Windows konsolunda Türkçe
    sys.stdout.reconfigure(encoding="utf-8")

PROJE = Path(__file__).parent
sys.path.insert(0, str(PROJE))

VARSAYILAN_SUNUCU = "http://127.0.0.1:8000"


def modelleri_bul():
    """modeller/ klasöründeki ağırlıklar (sunucu çalışmıyorken de görünür)."""
    from sunucu.model import MODELLER_KLASORU, ESKI_AGIRLIK
    adlar = []
    if MODELLER_KLASORU.is_dir():
        adlar = [p.stem for p in sorted(MODELLER_KLASORU.rglob("*.pt"))]
    if ESKI_AGIRLIK.exists() and "best" not in adlar:
        adlar.append("best")
    return adlar


def kayitli_aktif():
    from sunucu.model import AKTIF_DOSYASI
    try:
        return AKTIF_DOSYASI.read_text(encoding="utf-8").strip() or None
    except OSError:
        return None


def sunucuya_sor(sunucu, yol, veri=None):
    """Sunucu açık mı diye dener; kapalıysa None döner (hata basmaz)."""
    istek = urllib.request.Request(
        sunucu.rstrip("/") + yol,
        method="POST" if veri is not None else "GET",
        data=b"" if veri is not None else None)
    try:
        with urllib.request.urlopen(istek, timeout=90) as y:
            return json.loads(y.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def listele(sunucu):
    adlar = modelleri_bul()
    if not adlar:
        print("⚠️  modeller/ klasöründe hiç .pt yok.")
        print("    EVREN'den indirdiğin ağırlıkları modeller/ içine kopyala.")
        return 1

    canli = sunucuya_sor(sunucu, "/modeller")
    aktif_canli = canli.get("aktif") if canli else None
    kayitli = kayitli_aktif()

    print(f"modeller/ klasöründe {len(adlar)} ağırlık:\n")
    for ad in adlar:
        isaretler = []
        if ad == aktif_canli:
            isaretler.append("◀ ŞU AN AKTİF (sunucuda)")
        if ad == kayitli:
            isaretler.append("kalıcı seçim")
        print(f"  {ad:28s} {' · '.join(isaretler)}")

    print()
    if canli:
        print(f"Sunucu açık ({sunucu}) — aktif model: {aktif_canli}")
    else:
        print(f"Sunucu kapalı ({sunucu}).")
        print(f"Açılışta yüklenecek model: {kayitli or adlar[0]}"
              f"{'' if kayitli else ' (alfabetik ilk)'}")
    print("\nDeğiştirmek için:  python model_sec.py <model_adı>")
    return 0


def sec(ad, sunucu, kalici):
    adlar = modelleri_bul()
    if ad not in adlar:
        print(f"❌ '{ad}' bulunamadı. Mevcut modeller:")
        for a in adlar:
            print(f"   - {a}")
        return 1

    # 1) Sunucu açıksa anında değiştir
    yanit = sunucuya_sor(sunucu, f"/model-sec?ad={urllib.parse.quote(ad)}", veri=b"")
    if yanit is None:
        print(f"ℹ️  Sunucuya ulaşılamadı ({sunucu}) — sadece kalıcı seçim yazılıyor.")
        kalici = True
    elif not yanit.get("basarili"):
        print(f"❌ Sunucu reddetti: {yanit.get('hata')}")
        return 1
    else:
        print(f"✅ Aktif model: {yanit['aktif']}  "
              f"({yanit['tip']}, {yanit['sinif_sayisi']} sınıf, "
              f"yükleme {yanit['yukleme_sn']} sn)")
        if yanit.get("uyumsuzluk"):
            u = yanit["uyumsuzluk"]
            print(f"⚠️  Sınıf listesi siniflar.txt ile örtüşmüyor: "
                  f"eksik={u['eksik']} fazla={u['fazla']}")
        print("   Telefondan fotoğraf çekip sonucu MODEL_SKORLARI.md'ye yaz.")

    # 2) Kalıcı seçim (sunucu bir daha açıldığında da bu model)
    if kalici:
        from sunucu.model import ModelDeposu
        depo = ModelDeposu()
        depo._aktif_ad = ad
        depo.kalici_yap(ad)
        print(f"📌 Kalıcı seçim yazıldı: modeller/aktif.txt -> {ad}")
        print("   Sunucu bundan sonra açılışta bu modeli yükler.")
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="Sunucunun kullandığı modeli değiştirir (mobil değişmez).")
    ap.add_argument("model", nargs="?",
                    help="model adı (uzantısız dosya adı). Boşsa listeler.")
    ap.add_argument("--sunucu", default=VARSAYILAN_SUNUCU,
                    help=f"sunucu adresi (varsayılan {VARSAYILAN_SUNUCU})")
    ap.add_argument("--kalici", action="store_true",
                    help="seçimi modeller/aktif.txt'ye yaz (kalıcı olsun)")
    a = ap.parse_args()

    if not a.model:
        return listele(a.sunucu)
    return sec(a.model, a.sunucu, a.kalici)


if __name__ == "__main__":
    sys.exit(main())
