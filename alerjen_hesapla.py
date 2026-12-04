# -*- coding: utf-8 -*-
"""
Alerjen türetme modülü.

Kural (dokümanın md.5/md.6/md.8'i):
- Alerjen elle yazılmaz; yemeğin içerik listesinden TÜRETİLİR.
- "Alerjen içermez" denmez; çıktı "reçeteden türetilen bilgilendirme"dir.
- 'diğer' / tanınamadı sonucunda alerjen üretilmez.

Hem FastAPI sunucusu bu modülü import eder, hem de tek başına
`python alerjen_hesapla.py` çalıştırıldığında veritabanı sağlık raporu basar.
"""

import json
import sys
from pathlib import Path

# Windows konsolunda Türkçe karakterlerin düzgün görünmesi için
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

VERITABANI = Path(__file__).parent / "veritabani"

UYARI_METNI = (
    "Bu bilgi reçeteden türetilmiştir; kesin içerik için yemekhane "
    "personeline danışınız. Alerjeniniz varsa personele doğrulatınız."
)


def _oku(dosya):
    with open(VERITABANI / dosya, encoding="utf-8") as f:
        return json.load(f)


_EK_DUYARLILIK = None


def _ek_duyarliliklar():
    """TGK 14 dışı bilgilendirme listesi (baklagil vb.). Bir kez yüklenir."""
    global _EK_DUYARLILIK
    if _EK_DUYARLILIK is None:
        try:
            _EK_DUYARLILIK = _oku("ek_duyarliliklar.json")
        except FileNotFoundError:
            _EK_DUYARLILIK = {"gruplar": {}, "eslestirme": {}}
    return _EK_DUYARLILIK


def veritabanini_yukle():
    """Üç JSON dosyasını okuyup tek sözlükte döndürür."""
    gruplar = _oku("alerjen_gruplari.json")["gruplar"]
    icerik_alerjen = _oku("icerik_alerjen.json")["eslestirme"]
    yemekler = _oku("yemekler.json")["yemekler"]
    return gruplar, icerik_alerjen, yemekler


def alerjen_turet(yemek_anahtari, gruplar, icerik_alerjen, yemekler):
    """
    Tek bir yemek için alerjenleri türetir.

    Döndürür: {
        "yemek": "...", "icerik": [...],
        "alerjenler": [{"kod","ad"}...],
        "bilinmeyen_malzemeler": [...],  # icerik_alerjen'de bulunamayan
        "dogrulandi": bool, "uyari": "..."
    }
    None dönerse yemek veritabanında yok ('diğer'/tanınamadı).
    """
    yemek = yemekler.get(yemek_anahtari)
    if yemek is None:
        return None  # 'diğer' veya tanınamadı -> alerjen üretme

    kod_malzeme = {}   # alerjen kodu -> onu TETİKLEYEN malzemeler
    bilinmeyen = []
    for malzeme in yemek["icerik"]:
        anahtar = malzeme.strip().lower()
        if anahtar not in icerik_alerjen:
            bilinmeyen.append(malzeme)
            continue
        for kod in icerik_alerjen[anahtar]:
            kod_malzeme.setdefault(kod, [])
            if malzeme not in kod_malzeme[kod]:
                kod_malzeme[kod].append(malzeme)

    # Her alerjen hangi malzemeden geldiğini taşır -> "Süt (tereyağı nedeniyle)"
    alerjenler = [
        {"kod": k, "ad": gruplar[k]["ad"], "malzemeler": kod_malzeme[k]}
        for k in kod_malzeme
    ]

    # OLASI alerjenler: hazırlama şekline bağlı, KESİN değil (projenin adı:
    # "Olası Alerjen Tespiti"). Her biri bir koşul taşır.
    olasi = []
    for giris in yemek.get("olasi_alerjenler", []):
        anahtar = giris["malzeme"].strip().lower()
        for kod in icerik_alerjen.get(anahtar, []):
            olasi.append({
                "kod": kod, "ad": gruplar[kod]["ad"],
                "malzeme": giris["malzeme"], "kosul": giris.get("kosul", ""),
            })

    # BİLGİLENDİRME: TGK 14 dışı duyarlılıklar (baklagil vb.) — 'alerjen' DEĞİL
    ek = _ek_duyarliliklar()
    bilgi_map = {}
    for malzeme in yemek["icerik"]:
        anahtar = malzeme.strip().lower()
        for grup in ek["eslestirme"].get(anahtar, []):
            bilgi_map.setdefault(grup, [])
            if malzeme not in bilgi_map[grup]:
                bilgi_map[grup].append(malzeme)
    bilgi_notlari = [
        {"grup": g, "ad": ek["gruplar"][g]["ad"],
         "aciklama": ek["gruplar"][g]["aciklama"], "malzemeler": bilgi_map[g]}
        for g in bilgi_map
    ]

    return {
        "yemek": yemek["ad"],
        "kategori": yemek["kategori"],
        "icerik": yemek["icerik"],
        "alerjenler": alerjenler,
        "olasi_alerjenler": olasi,
        "bilgi_notlari": bilgi_notlari,
        "bilinmeyen_malzemeler": bilinmeyen,
        "dogrulandi": yemek.get("dogrulandi", False),
        "kaynak_farki": yemek.get("kaynak_farki", ""),
        "uyari": UYARI_METNI,
    }


def saglik_raporu():
    """Veritabanı eksiklerini listeler. Çıkış kodu: eksik varsa 1."""
    gruplar, icerik_alerjen, yemekler = veritabanini_yukle()
    sorun_var = False

    print("=" * 60)
    print("ALERJEN VERİTABANI SAĞLIK RAPORU")
    print("=" * 60)

    # 1) Alerjen kodu tutarlılığı
    gecersiz = set()
    for malzeme, kodlar in icerik_alerjen.items():
        for k in kodlar:
            if k not in gruplar:
                gecersiz.add((malzeme, k))
    if gecersiz:
        sorun_var = True
        print("\n[HATA] icerik_alerjen.json'da tanımsız alerjen kodu:")
        for malzeme, k in sorted(gecersiz):
            print(f"   - '{malzeme}' -> '{k}' (alerjen_gruplari.json'da yok)")

    # 2) Her yemek için türetme + eksik malzeme + doğrulama
    print(f"\nToplam {len(yemekler)} yemek kontrol ediliyor:\n")
    for anahtar in yemekler:
        sonuc = alerjen_turet(anahtar, gruplar, icerik_alerjen, yemekler)
        alerjen_str = ", ".join(
            f"{a['ad']} ({', '.join(a['malzemeler'])})" for a in sonuc["alerjenler"]
        ) or "(türetilen yok)"
        durum = "OK  " if sonuc["dogrulandi"] else "BEKLİYOR"
        print(f"  [{durum}] {sonuc['yemek']}")
        print(f"            Alerjen: {alerjen_str}")
        for o in sonuc.get("olasi_alerjenler", []):
            print(f"            Olası: {o['ad']} ({o['kosul']})")
        for b in sonuc.get("bilgi_notlari", []):
            print(f"            Bilgi: {b['ad']} ({', '.join(b['malzemeler'])}) "
                  f"— TGK 14 dışı, bilgilendirme")

        if sonuc["bilinmeyen_malzemeler"]:
            sorun_var = True
            print(f"            [EKSİK] icerik_alerjen.json'da yok: "
                  f"{', '.join(sonuc['bilinmeyen_malzemeler'])}")
        if not sonuc["dogrulandi"]:
            sorun_var = True
            yemek = yemekler[anahtar]
            if not yemek.get("kaynaklar"):
                print("            [ESMA] kaynak girilmemiş (en az 2 gerekli)")

    print("\n" + "=" * 60)
    if sorun_var:
        print("SONUÇ: Eksikler var (yukarıda). Giderilmeli.")
    else:
        print("SONUÇ: Tüm yemekler doğrulanmış, eksik yok. ✓")
    print("=" * 60)
    return 1 if sorun_var else 0


if __name__ == "__main__":
    sys.exit(saglik_raporu())
