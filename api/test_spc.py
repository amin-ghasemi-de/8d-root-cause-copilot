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


# --- Los-Rueckverfolgung und Regelkarte ---------------------------------------
import laufkarte  # noqa: E402
import chart  # noqa: E402

LAUFKARTEN = laufkarte.lade_laufkarten(Path(__file__).resolve().parent.parent / "data/messdaten/laufkarten_k300.csv")


def test_los_l26206_kommt_von_sr2_und_ist_nio():
    r = laufkarte.rueckverfolgung("L26206", LAUFKARTEN, DATEN)
    assert r["schweissroboter"] == "SR-2"
    a_mass = [m for m in r["spc_stichprobe"] if m["merkmal"] == "A_MASS"][0]
    assert a_mass["status"] == "niO"


def test_paralleles_los_von_sr1_ist_io():
    r = laufkarte.rueckverfolgung("L36206", LAUFKARTEN, DATEN)
    assert r["schweissroboter"] == "SR-1"
    assert r["drahtcharge"] == laufkarte.rueckverfolgung("L26206", LAUFKARTEN, DATEN)["drahtcharge"]
    assert all(m["status"] == "iO" for m in r["spc_stichprobe"])


def test_unbekanntes_los():
    with pytest.raises(KeyError):
        laufkarte.rueckverfolgung("L99999", LAUFKARTEN, DATEN)


def test_regelkarte_ist_png():
    png = chart.regelkarte_png(DATEN, "A_MASS", "SR-2", von="2026-10-01")
    assert png[:8] == b"\x89PNG\r\n\x1a\n"


# --- Signierter Regelkarten-Link (v3) ------------------------------------------
from urllib.parse import parse_qs  # noqa: E402

import freigabe  # noqa: E402


def _link(stunden=24, jetzt=1_800_000_000):
    query, exp = freigabe.erzeuge_query("A_MASS", "SR-2", "2026-10-01", None, stunden, jetzt=jetzt)
    q = {k: v[0] for k, v in parse_qs(query).items()}
    return q, exp


def test_link_ist_gueltig():
    q, exp = _link()
    assert freigabe.ist_gueltig(q["merkmal"], q["maschine"], q.get("von"), q.get("bis"),
                                int(q["exp"]), q["sig"], jetzt=exp - 60)


def test_manipulierter_link_wird_abgelehnt():
    q, exp = _link()
    assert not freigabe.ist_gueltig(q["merkmal"], "SR-1", q.get("von"), q.get("bis"),
                                    int(q["exp"]), q["sig"], jetzt=exp - 60)
    assert not freigabe.ist_gueltig(q["merkmal"], q["maschine"], q.get("von"), q.get("bis"),
                                    int(q["exp"]) + 3600, q["sig"], jetzt=exp - 60)


def test_abgelaufener_link_wird_abgelehnt():
    q, exp = _link()
    assert not freigabe.ist_gueltig(q["merkmal"], q["maschine"], q.get("von"), q.get("bis"),
                                    int(q["exp"]), q["sig"], jetzt=exp + 1)
