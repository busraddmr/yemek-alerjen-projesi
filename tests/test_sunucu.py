# -*- coding: utf-8 -*-
"""Sunucu uç noktaları + durum mantığı testleri.

Bu testler EŞİK MANTIĞINI sınar (tanindi/kararsiz/kategori_belirsiz/taninamadi),
modelin tanıma başarısını değil. Bu yüzden best.pt kurulu olsa bile bilerek
SahteModel'e sabitlenirler: sabit tespitlerle 4 durumun hepsi deterministik
üretilir. Gerçek modelin doğruluğu EVREN metrikleriyle ölçülür.
"""
import pytest
from fastapi.testclient import TestClient

import sunucu.main as sm
from sunucu.model import SahteModel
from sunucu.main import app


@pytest.fixture(autouse=True)
def sahte_modele_sabitle(monkeypatch):
    sahte = SahteModel()
    monkeypatch.setattr(sm, "MODEL", sahte)
    monkeypatch.setattr(sm, "SINIFLAR", sahte.siniflar)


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
