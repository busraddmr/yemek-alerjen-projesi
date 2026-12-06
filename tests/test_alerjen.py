# -*- coding: utf-8 -*-
"""Alerjen türetme doğruluğu testleri."""
import alerjen_hesapla as ah

GRUPLAR, ICERIK, YEMEKLER = ah.veritabanini_yukle()


def turet(anahtar):
    return ah.alerjen_turet(anahtar, GRUPLAR, ICERIK, YEMEKLER)


def kodlar(sonuc):
    return {a["kod"] for a in sonuc["alerjenler"]}


def test_bulgur_gluten():
    # Projenin can damarı: bulgur glüten içermeli
    assert "gluten" in kodlar(turet("yardimci_yemek_bulgur"))


def test_pilav_glutensiz():
    # Şehriyesiz sade pirinç -> glüten OLMAMALI (bulgur ile fark)
    assert "gluten" not in kodlar(turet("yardimci_yemek_pilav"))


def test_baklava_coklu_alerjen():
    k = kodlar(turet("tatli_baklava"))
    assert "gluten" in k and "sert_kabuklu_yemis" in k and "sut" in k


def test_puding_alerjenleri():
    # Yemekhane ev yapımı puding (teyit): süt + un(glüten) + yumurta
    assert kodlar(turet("tatli_puding")) == {"sut", "gluten", "yumurta"}


def test_fasulye_alerjensiz():
    # Taze fasulye baklagildir ama TGK 14 grubunda değil -> alerjen yok
    assert kodlar(turet("ana_yemek_fasulye")) == set()


def test_tetikleyen_malzeme():
    # Pilavın süt alerjeni TEREYAĞINDAN gelmeli (şeffaf/koşullu uyarı)
    sut = [a for a in turet("yardimci_yemek_pilav")["alerjenler"] if a["kod"] == "sut"]
    assert sut and "tereyağı" in sut[0]["malzemeler"]


def test_bilgi_notlari_baklagil_sigir():
    # Etli bezelye: TGK alerjeni yok ama BİLGİ: baklagil (bezelye) + sığır eti (dana)
    # + patates + havuç + domates + biber (sebze/malzeme bazlı TGK-dışı duyarlılıklar)
    sonuc = turet("ana_yemek_bezelye")
    assert kodlar(sonuc) == set()  # TGK alerjeni yok
    gruplar = {b["grup"] for b in sonuc["bilgi_notlari"]}
    assert {"baklagil", "sigir_eti", "patates", "havuc", "domates", "biber"} <= gruplar
    # Taze fasulyede sığır eti ve havuç yok (etsiz, havuçsuz); baklagil+patates+domates var
    ff = {b["grup"] for b in turet("ana_yemek_fasulye")["bilgi_notlari"]}
    assert ff == {"baklagil", "patates", "domates"}


def test_bilgi_notu_ingredient_duzeyinde():
    # Malzeme bazlı TGK-dışı bilgi notları (WHO/IUIS: Sola l, Sola t, Dau c,
    # Cap a, Cit l) çıkar ama HİÇBİRİ 'alerjen' (TGK14) olarak sayılmaz.
    for isim, beklenen_grup in [
        ("yardimci_yemek_makarna", "domates"),
        ("yardimci_yemek_bulgur", "biber"),
        ("ana_yemek_et_doner", "patates"),
        ("tatli_kadayif", "limon"),
    ]:
        sonuc = turet(isim)
        gruplar = {b["grup"] for b in sonuc["bilgi_notlari"]}
        assert beklenen_grup in gruplar
        assert beklenen_grup not in kodlar(sonuc)


def test_doner_alerjenleri():
    # Döner yoğurt + tereyağı ile hazırlanıyor -> KESİN süt; hazır dönerse -> olası soya
    sonuc = turet("ana_yemek_et_doner")
    assert "sut" in kodlar(sonuc)                       # kesin süt (yoğurt/tereyağı)
    olasi_kodlar = {o["kod"] for o in sonuc["olasi_alerjenler"]}
    assert "soya" in olasi_kodlar                       # soya hazırsa -> olası
    assert all(o["kosul"] for o in sonuc["olasi_alerjenler"])  # her olası koşul taşımalı


def test_diger_none_doner():
    # 'diğer'/bilinmeyen yemek -> alerjen üretilmez (None)
    assert ah.alerjen_turet("corba_diger", GRUPLAR, ICERIK, YEMEKLER) is None
    assert ah.alerjen_turet("olmayan_yemek", GRUPLAR, ICERIK, YEMEKLER) is None


def test_tum_malzemeler_tanimli():
    # yemekler.json'daki HER malzeme icerik_alerjen.json'da olmalı (bilinmeyen=0)
    for anahtar in YEMEKLER:
        s = turet(anahtar)
        assert s["bilinmeyen_malzemeler"] == [], \
            f"{anahtar}: tanımsız malzeme {s['bilinmeyen_malzemeler']}"


def test_alerjen_kodlari_gecerli():
    # icerik_alerjen'deki her kod alerjen_gruplari'nda tanımlı olmalı
    for malzeme, kod_listesi in ICERIK.items():
        for kod in kod_listesi:
            assert kod in GRUPLAR, f"'{malzeme}' -> tanımsız kod '{kod}'"
