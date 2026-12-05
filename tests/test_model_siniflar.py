# -*- coding: utf-8 -*-
"""Sınıf haritası testleri.

KRİTİK: EVREN sınıfları ALFABETİK sıralar, siniflar.txt'deki sıra farklıdır.
Gerçek model sınıf adlarını kendi içinden okumazsa, model 'bezelye' derken
sistem 'puding' anlar ve YANLIŞ alerjen uyarısı üretir.
"""
import pytest

from sunucu.model import siniflar_modelden, siniflari_dogrula, siniflari_oku


class SahteYolo:
    """Ultralytics YOLO nesnesinin sadece .names alanını taklit eder."""

    def __init__(self, names):
        self.names = names


def test_siniflar_modelden_id_sirasina_gore():
    model = SahteYolo({2: "c", 0: "a", 1: "b"})
    assert siniflar_modelden(model) == ["a", "b", "c"]


def test_evren_alfabetik_sirasi_kabul_edilir():
    # best.pt'deki gerçek sıra: alfabetik. siniflar.txt'den farklı ama
    # KÜME aynı olduğu için geçerli olmalı.
    alfabetik = sorted(siniflari_oku())
    siniflari_dogrula(alfabetik)  # hata fırlatmamalı


def test_eksik_sinif_hata_firlatir():
    eksik = siniflari_oku()[:-1]
    with pytest.raises(ValueError):
        siniflari_dogrula(eksik)


def test_fazla_sinif_hata_firlatir():
    fazla = siniflari_oku() + ["ana_yemek_kofte"]
    with pytest.raises(ValueError):
        siniflari_dogrula(fazla)


def test_siniflar_txt_14_sinif():
    assert len(siniflari_oku()) == 14
