# -*- coding: utf-8 -*-
"""
01_veri_hazirlik.py — Veri envanteri + servis_id gruplama + küme ayrımı.

Dokümanın md.4/md.9'u: aynı fiziksel tabağın tekrar fotoğrafları BAĞIMSIZ örnek
sayılmaz ve eğitim/test kümelerine DAĞITILMAZ. Bu script, görsel parmak izine
(dhash) göre aynı tepsinin tekrarlarını 'servis_id' altında gruplar.

- Hiçbir dosyayı silmez/taşımaz. Sadece okur, rapor + manifest.csv üretir.
- Etiketlere ihtiyaç duymaz; fotoğraflar eksikken de çalışır, tekrar çalıştırılabilir.

Kullanım:
    python 01_veri_hazirlik.py --girdi "C:\\yol\\fotograflar" --cikti "./rapor"
    python 01_veri_hazirlik.py --girdi "..." --bol        # küme ayrımı da yap
"""

import argparse
import csv
import re
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from PIL import Image
from PIL.ExifTags import TAGS

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RESIM_UZANTILARI = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".heic"}

# Dosya adından tarih yakalama: 20261124, 2026-11-24, 2026_11_24, IMG-20261124-WA
TARIH_DESENI = re.compile(r"(20\d{2})[-_]?(\d{2})[-_]?(\d{2})")


# ---------------------------------------------------------------------------
# dhash: 64 bitlik algısal parmak izi (metadata olmasa da çalışır)
# ---------------------------------------------------------------------------
def dhash(resim: Image.Image, kenar: int = 8) -> int:
    gri = resim.convert("L").resize((kenar + 1, kenar), Image.LANCZOS)
    pikseller = gri.tobytes()  # mod 'L': piksel başına 1 bayt, sürüm-bağımsız
    genislik = kenar + 1
    bitler = 0
    for satir in range(kenar):
        for sutun in range(kenar):
            sol = pikseller[satir * genislik + sutun]
            sag = pikseller[satir * genislik + sutun + 1]
            bitler = (bitler << 1) | (1 if sol > sag else 0)
    return bitler


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


# ---------------------------------------------------------------------------
# Tarih çıkarımı: önce EXIF, olmazsa dosya adı
# ---------------------------------------------------------------------------
def tarih_bul(yol: Path, resim: Image.Image):
    try:
        exif = resim.getexif()
        for etiket_id, deger in exif.items():
            if TAGS.get(etiket_id) in ("DateTimeOriginal", "DateTime"):
                t = datetime.strptime(str(deger), "%Y:%m:%d %H:%M:%S")
                return t.strftime("%Y-%m-%d"), "exif"
    except Exception:
        pass
    m = TARIH_DESENI.search(yol.name)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}", "dosya_adi"
    return "bilinmiyor", "yok"


# ---------------------------------------------------------------------------
# servis_id: dhash'leri birbirine yakın fotoğrafları birleştirir (union-find)
# ---------------------------------------------------------------------------
def servis_grupla(kayitlar, esik=10):
    n = len(kayitlar)
    ebeveyn = list(range(n))

    def bul(x):
        while ebeveyn[x] != x:
            ebeveyn[x] = ebeveyn[ebeveyn[x]]
            x = ebeveyn[x]
        return x

    def birlestir(a, b):
        ra, rb = bul(a), bul(b)
        if ra != rb:
            ebeveyn[rb] = ra

    # Aynı klasördeki yakın dhash'ler aynı tepsi sayılır
    for i in range(n):
        for j in range(i + 1, n):
            if kayitlar[i]["klasor"] != kayitlar[j]["klasor"]:
                continue
            if hamming(kayitlar[i]["dhash_int"], kayitlar[j]["dhash_int"]) <= esik:
                birlestir(i, j)

    kok_to_sid = {}
    for i in range(n):
        kok = bul(i)
        if kok not in kok_to_sid:
            kok_to_sid[kok] = f"S{len(kok_to_sid) + 1:04d}"
        kayitlar[i]["servis_id"] = kok_to_sid[kok]
    return len(kok_to_sid)


# ---------------------------------------------------------------------------
# Küme ayrımı: servis_id bazlı %70/%10/%20 (aynı tepsi aynı kümede)
# ---------------------------------------------------------------------------
def kume_ayir(kayitlar, oranlar=(0.70, 0.10, 0.20), tohum=42):
    import random
    rng = random.Random(tohum)
    sidler = sorted({k["servis_id"] for k in kayitlar})
    rng.shuffle(sidler)

    n = len(sidler)
    n_egitim = int(n * oranlar[0])
    n_dogrulama = int(n * oranlar[1])
    atama = {}
    for i, sid in enumerate(sidler):
        if i < n_egitim:
            atama[sid] = "train"
        elif i < n_egitim + n_dogrulama:
            atama[sid] = "val"
        else:
            atama[sid] = "test"
    for k in kayitlar:
        k["kume"] = atama[k["servis_id"]]


def disa_aktar(kayitlar, etiketler_dir: Path, hedef: Path, siniflar_dosyasi: Path):
    """
    servis_id ayrımına göre YOLO eğitim klasör yapısı + data.yaml üretir.
    Her görsel ve ONA AİT .txt etiketi, kümesine (train/val/test) kopyalanır.
    Kaynak dosyalara dokunulmaz (kopyalanır).
    """
    etiketler_dir = Path(etiketler_dir)
    for alt in ("train", "val", "test"):
        (hedef / "images" / alt).mkdir(parents=True, exist_ok=True)
        (hedef / "labels" / alt).mkdir(parents=True, exist_ok=True)

    kopyalanan = defaultdict(int)
    etiketsiz = 0
    for k in kayitlar:
        kume = k.get("kume")
        if not kume:
            continue
        kaynak_img = Path(k["yol"])
        txt_adi = kaynak_img.stem + ".txt"
        kaynak_txt = etiketler_dir / txt_adi
        if not kaynak_txt.exists():
            etiketsiz += 1
            continue  # etiketlenmemiş fotoğraf eğitime girmez
        shutil.copy2(kaynak_img, hedef / "images" / kume / kaynak_img.name)
        shutil.copy2(kaynak_txt, hedef / "labels" / kume / txt_adi)
        kopyalanan[kume] += 1

    # data.yaml
    siniflar = [s.strip() for s in open(siniflar_dosyasi, encoding="utf-8") if s.strip()]
    yaml = hedef / "data.yaml"
    with open(yaml, "w", encoding="utf-8") as f:
        f.write(f"path: {hedef.resolve().as_posix()}\n")
        f.write("train: images/train\nval: images/val\ntest: images/test\n\n")
        f.write(f"nc: {len(siniflar)}\n")
        f.write("names:\n")
        for i, ad in enumerate(siniflar):
            f.write(f"  {i}: {ad}\n")

    print("\n" + "=" * 56)
    print("DIŞA AKTARMA (YOLO eğitim yapısı)")
    print("=" * 56)
    for alt in ("train", "val", "test"):
        print(f"  {alt:<6} {kopyalanan[alt]} görsel+etiket")
    if etiketsiz:
        print(f"  (etiketi olmayan {etiketsiz} fotoğraf atlandı — henüz etiketlenmemiş)")
    print(f"data.yaml -> {yaml}")
    print("Colab: python egitim_colab.py --data \"%s\"" % yaml.resolve().as_posix())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--girdi", required=True, help="Fotoğraf klasörü (alt klasörler taranır)")
    ap.add_argument("--cikti", default="./rapor", help="Çıktı klasörü")
    ap.add_argument("--esik", type=int, default=10, help="dhash benzerlik eşiği (küçük = daha sıkı)")
    ap.add_argument("--bol", action="store_true", help="Küme ayrımını da yap (train/val/test)")
    ap.add_argument("--disa-aktar", dest="disa_aktar", action="store_true",
                    help="YOLO eğitim klasörü + data.yaml üret (--etiketler gerekir)")
    ap.add_argument("--etiketler", help="EVREN'den inen labels/ klasörü (.txt'ler)")
    args = ap.parse_args()
    if args.disa_aktar:
        args.bol = True  # dışa aktarma küme ayrımı gerektirir

    girdi = Path(args.girdi)
    cikti = Path(args.cikti)
    cikti.mkdir(parents=True, exist_ok=True)

    if not girdi.exists():
        print(f"[HATA] Girdi klasörü yok: {girdi}")
        return 1

    resimler = [p for p in girdi.rglob("*") if p.suffix.lower() in RESIM_UZANTILARI]
    print(f"{len(resimler)} fotoğraf bulundu: {girdi}")
    if not resimler:
        return 1

    kayitlar = []
    bozuk = 0
    for yol in resimler:
        try:
            with Image.open(yol) as im:
                dh = dhash(im)
                tarih, kaynak = tarih_bul(yol, im)
        except Exception as e:
            bozuk += 1
            print(f"  [atlandı] {yol.name}: {e}")
            continue
        kayitlar.append({
            "dosya": yol.name,
            "yol": str(yol),
            "klasor": yol.parent.name,
            "tarih": tarih,
            "tarih_kaynagi": kaynak,
            "dhash": f"{dh:016x}",
            "dhash_int": dh,
        })

    n_servis = servis_grupla(kayitlar, esik=args.esik)
    if args.bol:
        kume_ayir(kayitlar)

    # manifest.csv yaz
    alanlar = ["dosya", "yol", "klasor", "tarih", "tarih_kaynagi", "servis_id", "dhash"]
    if args.bol:
        alanlar.append("kume")
    manifest = cikti / "manifest.csv"
    with open(manifest, "w", newline="", encoding="utf-8") as f:
        yazici = csv.DictWriter(f, fieldnames=alanlar, extrasaction="ignore")
        yazici.writeheader()
        yazici.writerows(kayitlar)

    # ---- Rapor ----
    print("\n" + "=" * 56)
    print("VERİ ENVANTERİ RAPORU")
    print("=" * 56)
    print(f"Toplam fotoğraf      : {len(kayitlar)}")
    print(f"Bozuk/atlanan        : {bozuk}")
    print(f"Benzersiz servis_id  : {n_servis}  (= bağımsız örnek tahmini)")
    tekrar = len(kayitlar) - n_servis
    print(f"Tekrar çekim (fazla) : {tekrar}")

    klasor_say = defaultdict(int)
    for k in kayitlar:
        klasor_say[k["klasor"]] += 1
    print("\nKlasör (ekip üyesi) başına:")
    for ad, s in sorted(klasor_say.items()):
        print(f"  {ad:<24} {s}")

    kaynak_say = defaultdict(int)
    for k in kayitlar:
        kaynak_say[k["tarih_kaynagi"]] += 1
    print("\nTarih kaynağı:")
    for ad, s in kaynak_say.items():
        print(f"  {ad:<12} {s}")

    if args.bol:
        kume_say = defaultdict(int)
        for k in kayitlar:
            kume_say[k["kume"]] += 1
        print("\nKüme ayrımı (servis_id bazlı, aynı tepsi aynı kümede):")
        for ad in ("train", "val", "test"):
            print(f"  {ad:<6} {kume_say[ad]} foto")

    print(f"\nmanifest.csv yazıldı -> {manifest}")
    print("\nNOT: Bağımsız örnek sayısı servis_id'ye göredir. 'test' kümesine")
    print("     mutlaka TAZE tepsi örnekleri de elle eklenmeli (md.4 demo şartı).")

    if args.disa_aktar:
        if not args.etiketler:
            print("\n[HATA] --disa-aktar için --etiketler <labels klasörü> gerekli.")
            return 1
        siniflar_dosyasi = Path(__file__).parent / "siniflar.txt"
        disa_aktar(kayitlar, Path(args.etiketler), cikti / "yolo_veri", siniflar_dosyasi)
    return 0


if __name__ == "__main__":
    sys.exit(main())
