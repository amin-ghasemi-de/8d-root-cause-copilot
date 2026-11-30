"""SPC-Auswertung (X-quer/R-Karte) und Prozessfaehigkeit (Cpk/Ppk).

Bewusst ohne numpy/pandas geschrieben, damit der Container klein bleibt
und die Logik leicht nachvollziehbar ist.
"""
from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass
from pathlib import Path

# Konstanten fuer Untergruppengroesse n = 5
A2, D3, D4, d2 = 0.577, 0.0, 2.114, 2.326

SPEZIFIKATION = {
    # merkmal: (bezeichnung, einheit, UGW, OGW, sollwert)
    "A_MASS": ("Kehlnahtdicke a-Mass", "mm", 2.70, 3.60, 3.15),
    "DREHMOMENT": ("Anzugsdrehmoment M10", "Nm", 23.0, 27.0, 25.0),
    "BOHRUNG_D": ("Bohrungsdurchmesser", "mm", 10.00, 10.10, 10.05),
}

LAUF_GLEICHE_SEITE = 7   # Regel 2: 7 Punkte in Folge auf einer Seite der Mittellinie
LAUF_TREND = 6           # Regel 3: 6 Punkte in Folge stetig steigend oder fallend
MAX_VERLETZUNGEN = 20    # Antwort fuer das LLM kurz halten


@dataclass
class Untergruppe:
    datum: str
    schicht: str
    los: str
    werte: list[float]

    @property
    def mittel(self) -> float:
        return statistics.fmean(self.werte)

    @property
    def spannweite(self) -> float:
        return max(self.werte) - min(self.werte)


def lade_messdaten(pfad: str | Path) -> list[dict]:
    with open(pfad, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def maschinen_je_merkmal(zeilen: list[dict]) -> dict[str, list[str]]:
    result: dict[str, set[str]] = {}
    for z in zeilen:
        result.setdefault(z["merkmal"], set()).add(z["maschine"])
    return {k: sorted(v) for k, v in result.items()}


def _untergruppen(zeilen: list[dict], merkmal: str, maschine: str) -> list[Untergruppe]:
    gruppen: dict[tuple[str, str], Untergruppe] = {}
    for z in zeilen:
        if z["merkmal"] != merkmal or z["maschine"] != maschine:
            continue
        key = (z["datum"], z["schicht"])
        if key not in gruppen:
            gruppen[key] = Untergruppe(z["datum"], z["schicht"], z["los"], [])
        gruppen[key].werte.append(float(z["messwert"]))
    # Frueh (F) vor Spaet (S)
    return [gruppen[k] for k in sorted(gruppen, key=lambda k: (k[0], k[1] != "F"))]


def untergruppen(zeilen: list[dict], merkmal: str, maschine: str) -> list[Untergruppe]:
    """Alle Untergruppen (eine je Schicht) fuer ein Merkmal an einer Maschine, zeitlich sortiert."""
    return _untergruppen(zeilen, merkmal, maschine)


def eingriffsgrenzen(ref: list[Untergruppe]) -> tuple[float, float, float, float]:
    """Mittellinie, OEG, UEG (X-quer-Karte) und OEG der R-Karte aus einem Referenzzeitraum."""
    mittellinie = statistics.fmean(u.mittel for u in ref)
    r_quer = statistics.fmean(u.spannweite for u in ref)
    return mittellinie, mittellinie + A2 * r_quer, mittellinie - A2 * r_quer, D4 * r_quer


def _bewertung(cpk: float) -> str:
    if cpk >= 1.33:
        return "faehig"
    if cpk >= 1.0:
        return "bedingt faehig"
    return "nicht faehig"


def _r(x: float, nd: int = 3) -> float:
    return round(x, nd)


def analysiere(
    zeilen: list[dict],
    merkmal: str,
    maschine: str,
    von: str | None = None,
    bis: str | None = None,
    referenz_untergruppen: int = 40,
    max_eintraege: int | None = MAX_VERLETZUNGEN,
) -> dict:
    if merkmal not in SPEZIFIKATION:
        raise ValueError(f"Unbekanntes Merkmal '{merkmal}'. Erlaubt: {sorted(SPEZIFIKATION)}")

    alle = _untergruppen(zeilen, merkmal, maschine)
    if not alle:
        raise ValueError(f"Keine Messdaten fuer Merkmal {merkmal} an Maschine {maschine}.")

    # Eingriffsgrenzen aus einem stabilen Referenzzeitraum (die ersten Untergruppen der Historie)
    ref = alle[:referenz_untergruppen]
    mittellinie, oeg, ueg, oeg_r = eingriffsgrenzen(ref)

    auswahl = [u for u in alle if (von is None or u.datum >= von) and (bis is None or u.datum <= bis)]
    if len(auswahl) < 2:
        raise ValueError("Zu wenige Untergruppen im gewaehlten Zeitraum (mindestens 2 noetig).")

    bezeichnung, einheit, ugw, ogw, soll = SPEZIFIKATION[merkmal]
    einzelwerte = [w for u in auswahl for w in u.werte]
    mittel = statistics.fmean(einzelwerte)
    sigma_innerhalb = statistics.fmean(u.spannweite for u in auswahl) / d2
    sigma_gesamt = statistics.stdev(einzelwerte)
    cpk = min(ogw - mittel, mittel - ugw) / (3 * sigma_innerhalb)
    ppk = min(ogw - mittel, mittel - ugw) / (3 * sigma_gesamt)

    verletzungen: list[dict] = []

    def melde(u: Untergruppe, regel: str, text: str) -> None:
        verletzungen.append({"datum": u.datum, "schicht": u.schicht, "los": u.los,
                             "regel": regel, "beschreibung": text})

    for u in auswahl:
        if u.mittel > oeg or u.mittel < ueg:
            melde(u, "R1", f"Mittelwert {_r(u.mittel)} ausserhalb der Eingriffsgrenzen [{_r(ueg)}; {_r(oeg)}]")
        if u.spannweite > oeg_r:
            melde(u, "R1-R", f"Spannweite {_r(u.spannweite)} ueber OEG der R-Karte ({_r(oeg_r)})")

    lauf_seite, seite_vorher = 0, 0
    lauf_trend, richtung_vorher = 1, 0
    for i, u in enumerate(auswahl):
        seite = 1 if u.mittel > mittellinie else -1
        lauf_seite = lauf_seite + 1 if seite == seite_vorher else 1
        seite_vorher = seite
        if lauf_seite == LAUF_GLEICHE_SEITE:
            lage = "oberhalb" if seite > 0 else "unterhalb"
            melde(u, "R2", f"{LAUF_GLEICHE_SEITE} Mittelwerte in Folge {lage} der Mittellinie")
        if i > 0:
            diff = u.mittel - auswahl[i - 1].mittel
            richtung = 1 if diff > 0 else (-1 if diff < 0 else 0)
            if richtung == 0:
                lauf_trend = 1
            elif richtung == richtung_vorher:
                lauf_trend += 1
            else:
                lauf_trend = 2
            richtung_vorher = richtung
            if lauf_trend == LAUF_TREND:
                art = "steigend" if richtung > 0 else "fallend"
                melde(u, "R3", f"{LAUF_TREND} Mittelwerte in Folge stetig {art}")

    ausserhalb_toleranz = [
        {"datum": u.datum, "schicht": u.schicht, "los": u.los, "messwert": w}
        for u in auswahl for w in u.werte if w < ugw or w > ogw
    ]

    # Trend: lineare Regression der Untergruppen-Mittelwerte ueber den Index
    n = len(auswahl)
    xs = list(range(n))
    ys = [u.mittel for u in auswahl]
    x_m, y_m = statistics.fmean(xs), statistics.fmean(ys)
    steigung = sum((x - x_m) * (y - y_m) for x, y in zip(xs, ys)) / sum((x - x_m) ** 2 for x in xs)

    haelfte = n // 2
    mittel_erste = statistics.fmean(ys[:haelfte])
    mittel_zweite = statistics.fmean(ys[haelfte:])

    regeln = sorted({v["regel"] for v in verletzungen})
    if not verletzungen:
        stabilitaet = "stabil – keine Verletzung der Eingriffsregeln"
    else:
        erste = verletzungen[0]
        stabilitaet = (f"NICHT stabil – {len(verletzungen)} Regelverletzungen ({', '.join(regeln)}), "
                       f"erste am {erste['datum']} ({erste['schicht']})")

    return {
        "merkmal": merkmal,
        "bezeichnung": bezeichnung,
        "maschine": maschine,
        "einheit": einheit,
        "zeitraum": {"von": auswahl[0].datum, "bis": auswahl[-1].datum,
                     "untergruppen": n, "einzelwerte": len(einzelwerte)},
        "spezifikation": {"UGW": ugw, "OGW": ogw, "sollwert": soll},
        "regelkarte": {
            "referenz": f"erste {len(ref)} Untergruppen ({ref[0].datum} bis {ref[-1].datum})",
            "mittellinie": _r(mittellinie), "OEG": _r(oeg), "UEG": _r(ueg), "OEG_R": _r(oeg_r),
        },
        "kennzahlen": {
            "mittelwert": _r(mittel), "sigma_innerhalb": _r(sigma_innerhalb, 4),
            "sigma_gesamt": _r(sigma_gesamt, 4), "Cpk": _r(cpk, 2), "Ppk": _r(ppk, 2),
            "bewertung": (_bewertung(cpk) if not verletzungen else
                          f"{_bewertung(ppk)} (nach Ppk – Prozess nicht stabil, Cpk allein nicht aussagekraeftig)"),
        },
        "trend": {
            "steigung_je_untergruppe": _r(steigung, 5),
            "mittel_erste_haelfte": _r(mittel_erste), "mittel_zweite_haelfte": _r(mittel_zweite),
        },
        "stabilitaet": stabilitaet,
        "regelverletzungen": verletzungen[:max_eintraege],
        "regelverletzungen_gesamt": len(verletzungen),
        "werte_ausserhalb_toleranz": ausserhalb_toleranz[:max_eintraege],
        "werte_ausserhalb_toleranz_gesamt": len(ausserhalb_toleranz),
        "hinweis": "Fiktive Demo-Daten. Eingriffsgrenzen aus Referenzzeitraum, Cpk aus Streuung innerhalb der Untergruppen (R-quer/d2).",
    }
