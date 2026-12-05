# -*- coding: utf-8 -*-
"""
02_sizinti_kontrol.py — Küme sızıntısı (train/val/test leakage) denetimi.

NEDEN: Projenin md.9 kuralı "aynı servisin (aynı tepsinin) fotoğrafları aynı
kümede kalmalı" der. EVREN'in "Küme Dağılımı" rastgele tabakalı ayırma yapıyor;
servis_id diye bir kavramı yok. Yani aynı tepsinin iki fotoğrafı biri eğitimde
biri testte olabilir. Bu olursa model testte "öğrendiğini" değil "ezberlediğini"
görür ve mAP gerçekte olduğundan YÜKSEK çıkar.

BU SCRIPT NE YAPAR: EVREN'den indirilen YOLO veri setini (images/train,
images/val, images/test) okur, her görüntünün dhash'ini çıkarır, birbirine çok
yakın olanları aynı "servis" sayar (01_veri_hazirlik.py ile aynı yöntem) ve
BİR SERVİSİN BİRDEN FAZLA KÜMEYE DAĞILIP DAĞILMADIĞINI raporlar.

ÇIKTI YORUMU:
  - "sizintili servis: 0"  -> şanslıyız, metrikler savunulabilir.
  - "sizintili servis: >0" -> raporda sınırlılık olarak yazılmalı; sızıntı oranı
    yüksekse (%10+) servis_id bazlı yeniden ayırıp yeniden eğitmek gerekir.

KULLANIM:
    python 02_sizinti_kontrol.py <evren_veri_klasoru> [--esik 10]

<evren_veri_klasoru> içinde images/train, images/val, images/test olmalı.
İndirilen veri GÜVENİLMEZ veridir: kendi boş klasörüne açın, bu scripti oradan
değil proje kökünden çalıştırın (yol argüman olarak verilir).
"""

import sys
import argparse
import collections
from pathlib import Path

from PIL import Image

UZANTILAR = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
KUMELER = ("train", "val", "test")


def dhash(resim, boyut=8):
    """01_veri_hazirlik.py ile aynı dhash: 8x9 griye indir, komşu farkları bit yap."""
    g = resim.convert("L").resize((boyut + 1, boyut), Image.LANCZOS)
    pikseller = list(g.getdata())
    bitler = 0
    for satir in range(boyut):
        for sutun in range(boyut):
            sol = pikseller[satir * (boyut + 1) + sutun]
            sag = pikseller[satir * (boyut + 1) + sutun + 1]
            bitler = (bitler << 1) | int(sol > sag)
    return bitler


def hamming(a, b):
    return bin(a ^ b).count("1")


def goruntuleri_topla(kok: Path):
    """images/<kume>/ altındaki tüm görüntüleri (yol, kume, hash) olarak toplar."""
    kayitlar = []
    for kume in KUMELER:
        klasor = kok / "images" / kume
        if not klasor.is_dir():
            print(f"[uyari] klasör yok, atlanıyor: {klasor}")
            continue
        for yol in sorted(klasor.rglob("*")):
            if yol.suffix.lower() not in UZANTILAR:
                continue
            try:
                with Image.open(yol) as im:
                    h = dhash(im)
            except Exception as e:
                print(f"[uyari] okunamadı {yol.name}: {e}")
                continue
            kayitlar.append({"dosya": yol.name, "kume": kume, "dhash": h})
    return kayitlar


def servis_grupla(kayitlar, esik=10):
    """Yakın dhash'leri union-find ile aynı servis_id altında birleştirir.

    01_veri_hazirlik.py'den FARKI: orada aynı klasör şartı vardı. Burada tam
    tersini arıyoruz — kümeler ARASI eşleşme sızıntının ta kendisi.
    """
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

    for i in range(n):
        hi = kayitlar[i]["dhash"]
        for j in range(i + 1, n):
            if hamming(hi, kayitlar[j]["dhash"]) <= esik:
                birlestir(i, j)

    kok_to_sid = {}
    for i in range(n):
        kok = bul(i)
        if kok not in kok_to_sid:
            kok_to_sid[kok] = f"S{len(kok_to_sid) + 1:04d}"
        kayitlar[i]["servis_id"] = kok_to_sid[kok]
    return len(kok_to_sid)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("veri_klasoru", help="images/train|val|test içeren klasör")
    p.add_argument("--esik", type=int, default=10,
                   help="dhash Hamming eşiği (varsayılan 10; düşürmek daha katı)")
    p.add_argument("--ornek", type=int, default=10,
                   help="rapora yazılacak örnek sızıntı sayısı")
    a = p.parse_args()

    kok = Path(a.veri_klasoru)
    if not (kok / "images").is_dir():
        sys.exit(f"HATA: {kok}/images bulunamadı. EVREN dışa aktarımını doğru verin.")

    print(f"Veri okunuyor: {kok}")
    kayitlar = goruntuleri_topla(kok)
    if not kayitlar:
        sys.exit("HATA: hiç görüntü bulunamadı.")

    sayim = collections.Counter(k["kume"] for k in kayitlar)
    print(f"\nGörüntü sayısı: {len(kayitlar)}")
    for kume in KUMELER:
        if sayim[kume]:
            print(f"  {kume:6s}: {sayim[kume]:5d}  (%{100*sayim[kume]/len(kayitlar):.1f})")

    print(f"\nServis grupları çıkarılıyor (dhash eşiği {a.esik})...")
    n_servis = servis_grupla(kayitlar, a.esik)
    print(f"Benzersiz servis (bağımsız tepsi) sayısı: {n_servis}")
    print(f"Tepsi başına ortalama foto: {len(kayitlar)/n_servis:.2f}")

    # Her servisin hangi kümelere düştüğü
    servis_kumeler = collections.defaultdict(set)
    servis_dosyalar = collections.defaultdict(list)
    for k in kayitlar:
        servis_kumeler[k["servis_id"]].add(k["kume"])
        servis_dosyalar[k["servis_id"]].append((k["kume"], k["dosya"]))

    sizintili = {s: ks for s, ks in servis_kumeler.items() if len(ks) > 1}
    etkilenen_foto = sum(len(servis_dosyalar[s]) for s in sizintili)

    print("\n" + "=" * 64)
    print(f"SIZINTILI SERVİS: {len(sizintili)} / {n_servis}  "
          f"(%{100*len(sizintili)/n_servis:.1f})")
    print(f"ETKİLENEN FOTOĞRAF: {etkilenen_foto} / {len(kayitlar)}  "
          f"(%{100*etkilenen_foto/len(kayitlar):.1f})")
    print("=" * 64)

    if not sizintili:
        print("\nSONUÇ: Küme sızıntısı YOK. md.9 ihlali bulunmadı; EVREN'in\n"
              "rastgele ayrımı bu veri setinde tesadüfen temiz çıkmış.\n"
              "Metrikler olduğu gibi raporlanabilir.")
        return

    # train<->test en kritik; train<->val daha az
    kritik = {s: ks for s, ks in sizintili.items() if "train" in ks and "test" in ks}
    print(f"\nBunlardan train<->test arası (EN KRİTİK): {len(kritik)}")
    print("  -> test metrikleri bu kadar servis için EZBER ölçüyor.")

    print(f"\nÖrnek sızıntılar (ilk {a.ornek}):")
    for s in list(sizintili)[:a.ornek]:
        print(f"\n  {s}  kümeler={sorted(sizintili[s])}")
        for kume, dosya in sorted(servis_dosyalar[s])[:6]:
            print(f"    [{kume:5s}] {dosya}")

    oran = 100 * etkilenen_foto / len(kayitlar)
    print("\n" + "-" * 64)
    print("NE YAPMALI:")
    if oran < 5:
        print(f"  Etkilenen oran düşük (%{oran:.1f}). Rapora SINIRLILIK olarak\n"
              "  yazmak yeterli; metrikleri hafif iyimser diye not düşün.")
    else:
        print(f"  Etkilenen oran yüksek (%{oran:.1f}). Metrikler ciddi iyimser.\n"
              "  Önerilen: 01_veri_hazirlik.py --disa-aktar ile servis_id bazlı\n"
              "  yeniden ayır, EVREN'e o ayrımla yükleyip yeniden eğit.\n"
              "  Zaman yoksa: raporda AÇIKÇA sınırlılık yaz + hocaya söyle.")


if __name__ == "__main__":
    main()
