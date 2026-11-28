"""Tests fuer die SPC-Logik. Ausfuehren mit: pytest"""
from pathlib import Path

import pytest

import spc

DATEN = spc.lade_messdaten(Path(__file__).resolve().parent.parent / "data/messdaten/messdaten_k300.csv")


def test_sr2_drift_wird_erkannt():
    r = spc.analysiere(DATEN, "A_MASS", "SR-2", von="2026-11-09")
    assert r["stabilitaet"].startswith("NICHT stabil")
    assert r["kennzahlen"]["Ppk"] < 1.0
    assert r["werte_ausserhalb_toleranz_gesamt"] > 0
    assert r["trend"]["steigung_je_untergruppe"] < 0


def test_sr1_ist_stabil_und_faehig():
    r = spc.analysiere(DATEN, "A_MASS", "SR-1", von="2026-10-21")
    assert r["regelverletzungen_gesamt"] == 0
    assert r["kennzahlen"]["bewertung"] == "faehig"


def test_bohrung_nur_bedingt_faehig():
    r = spc.analysiere(DATEN, "BOHRUNG_D", "BZ-1")
    assert r["kennzahlen"]["bewertung"] == "bedingt faehig"


def test_unbekanntes_merkmal():
    with pytest.raises(ValueError):
        spc.analysiere(DATEN, "XYZ", "SR-1")
