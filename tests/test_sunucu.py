# -*- coding: utf-8 -*-
"""Sunucu uç noktaları + durum mantığı testleri.

Bu testler EŞİK MANTIĞINI sınar (tanindi/kararsiz/kategori_belirsiz/taninamadi),
modelin tanıma başarısını değil. Bu yüzden `modeller/` klasöründe gerçek
ağırlıklar dursa bile bilerek SAHTE modelle koşarlar: sabit tespitlerle 4 durumun
hepsi deterministik üretilir. Sabitleme `conftest.py`'de `YEMEK_MODEL=sahte`
ortam değişkeniyle yapılır (ModelDeposu bunu her şeyin önüne alır).
Gerçek modelin doğruluğu EVREN metrikleriyle ölçülür.
"""
import pytest
from fastapi.testclient import TestClient

from sunucu.main import app

istemci = TestClient(app)


def analiz():
    y = istemci.post("/analiz", files={"dosya": ("t.jpg", b"x", "image/jpeg")})
    assert y.status_code == 200
    veri = y.json()
    assert veri["basarili"] is True
    return veri["tespitler"]


def test_saglik():
    v = istemci.get("/saglik").json()
    assert v["durum"] == "ayakta"
    assert v["yemek_sayisi"] == 9


def test_alerjen_db_14_grup():
    v = istemci.get("/alerjen-db").json()
    assert len(v["gruplar"]) == 14


def test_analiz_donuyor():
    assert len(analiz()) > 0


def test_doner_kategorisi_ana_yemek():
    # Düzelttiğimiz bug: et_doner kategorisi 'ana_yemek_et' değil 'ana_yemek'
    for t in analiz():
        if t.get("yemek") == "Et Döner":
            assert t["kategori"] == "ana_yemek"
            break
    else:
        pytest.fail("Et Döner tespiti bulunamadı")


def test_doner_alerjen_cikti():
    # Tanınan dönerde KESİN süt + OLASI soya çıktıya gelmeli
    for t in analiz():
        if t.get("yemek") == "Et Döner" and t["durum"] == "tanindi":
            kesin = {a["kod"] for a in t["alerjenler"]}
            olasi = {o["kod"] for o in t["olasi_alerjenler"]}
            assert "sut" in kesin and "soya" in olasi
            break
    else:
        pytest.fail("Tanınmış Et Döner bulunamadı")


def test_belirsiz_durumda_alerjen_yok():
    # KRİTİK (md.8): tanindi/kararsiz dışındaki durumlarda alerjen boş olmalı
    for t in analiz():
        if t["durum"] in ("kategori_belirsiz", "taninamadi"):
            assert t["alerjenler"] == []


def test_kararsiz_iki_yemek():
    # md.10: kararsız durumda alternatif yemek + onun alerjeni gelmeli
    kararsizlar = [t for t in analiz() if t["durum"] == "kararsiz"]
    assert kararsizlar, "Sahte model kararsız örnek üretmeli"
    assert len(kararsizlar[0]["alternatifler"]) >= 1


def test_tanindi_alerjen_dolu():
    # Bulgur tanındıysa glüten uyarısı gelmeli
    for t in analiz():
        if t.get("yemek") == "Bulgur Pilavı" and t["durum"] == "tanindi":
            kodlar = {a["kod"] for a in t["alerjenler"]}
            assert "gluten" in kodlar
            break
    else:
        pytest.fail("Tanınmış Bulgur Pilavı bulunamadı")


# ---------------------------------------------------------------------------
# ÇOKLU MODEL uç noktaları (6 Aralık: modeller/ klasöründe 4 ağırlık var)
# Bu testler YEMEK_MODEL=sahte ile koşar (conftest.py), yani hangi ağırlığın
# klasörde durduğundan bağımsızdır; yalnızca sözleşmeyi doğrular.
# ---------------------------------------------------------------------------


def test_modeller_listesi():
    v = istemci.get("/modeller").json()
    assert "aktif" in v and isinstance(v["modeller"], list)
    for m in v["modeller"]:
        # Mobil/CLI tarafı bu alanlara güveniyor
        assert {"ad", "dosya", "boyut_mb", "yuklu", "aktif"} <= set(m)
        assert m["boyut_mb"] > 0


def test_model_sec_olmayan_model_hata_verir():
    # Yanlış ad verilince sunucu çökmez, mevcut listeyi geri söyler
    v = istemci.post("/model-sec", params={"ad": "boyle_bir_model_yok"}).json()
    assert v["basarili"] is False
    assert "modeller" in v


def test_analiz_yaniti_mobil_ile_uyumlu():
    # KRİTİK: mobil uygulama 'basarili' + 'tespitler' okuyor. Çoklu model
    # eklenirken bu iki alan korunmalı (yoksa telefon sonuç göstermez).
    y = istemci.post("/analiz", files={"dosya": ("t.jpg", b"x", "image/jpeg")})
    v = y.json()
    assert v["basarili"] is True
    assert isinstance(v["tespitler"], list) and v["tespitler"]
    # Yeni alanlar: hangi modelle ve ne kadar sürede
    assert "model" in v and "sure_ms" in v and "tespit_sayisi" in v
    assert v["tespit_sayisi"] == len(v["tespitler"])


def test_karsilastir_ozet_uretiyor():
    v = istemci.post("/karsilastir",
                     files={"dosya": ("t.jpg", b"x", "image/jpeg")}).json()
    assert v["basarili"] is True
    assert v["sonuclar"], "en az bir model sonucu dönmeli"
    ozet = v["sonuclar"][0]["ozet"]
    # Model seçimi bu üç sayıya bakıyor
    assert {"tanindi", "kararsiz", "belirsiz", "ort_guven", "yemekler"} <= set(ozet)
    assert 0 <= ozet["ort_guven"] <= 1
