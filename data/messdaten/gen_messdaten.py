"""Erzeugt fiktive Messdaten und Laufkarten fuer die Konsole K-300 (Velden Komponenten GmbH, fiktiv).

Aufruf:
    python gen_messdaten.py <messdaten.csv> <laufkarten.csv> [seed]

Fertigungsmodell:
- Je Schicht laufen zwei Schweisslinien. Jede Linie fertigt ein eigenes Los:
    Linie 1 = Schweissroboter SR-1 -> Los L36nnn
    Linie 2 = Schweissroboter SR-2 -> Los L26nnn
  (gleiche laufende Nummer nnn je Schicht, damit Lose derselben Schicht leicht zu finden sind)
- Bohrzentrum BZ-1 und Schraubstation MS-1 bearbeiten Teile beider Linien. Die SPC-Stichprobe
  stammt in der Fruehschicht aus Linie 1, in der Spaetschicht aus Linie 2.
- Drahtcharge: gemeinsam fuer beide Roboter, Wechsel alle zwei Wochen.
- Gasflasche: je Roboter, Wechsel jede Woche.

Eingebautes Muster (absichtlich):
- SR-2 / A_MASS: ab 2026-10-26 driftet die Nahtdicke langsam nach unten
  (Ursache in der Story: Kontaktduese verschleisst, kein festes Wechselintervall an SR-2).
- SR-1 / A_MASS: stabil und faehig.
- MS-1 / DREHMOMENT: stabil und faehig.
- BZ-1 / BOHRUNG_D: stabil, aber nur knapp faehig (Cpk ~1.1).

Die Messwerte haengen nur vom Seed ab, nicht von den Losnummern.
"""
import csv
import random
import sys
from datetime import date, timedelta

out_mess = sys.argv[1]
out_lauf = sys.argv[2]
random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 36)

START = date(2026, 9, 1)
END = date(2026, 11, 20)
DRIFT_START = date(2026, 10, 26)
LOSGROESSE = 250

MERKMALE = {
    # merkmal: (einheit, [maschinen])
    "A_MASS": ("mm", ["SR-1", "SR-2"]),
    "DREHMOMENT": ("Nm", ["MS-1"]),
    "BOHRUNG_D": ("mm", ["BZ-1"]),
}


def mean_sd(merkmal, maschine, d):
    if merkmal == "A_MASS":
        if maschine == "SR-1":
            return 3.15, 0.065
        # SR-2
        if d < DRIFT_START:
            return 3.15, 0.075
        total = (END - DRIFT_START).days
        frac = (d - DRIFT_START).days / total
        return 3.15 - 0.40 * frac, 0.08
    if merkmal == "DREHMOMENT":
        return 25.1, 0.45
    if merkmal == "BOHRUNG_D":
        return 10.045, 0.014
    raise ValueError(merkmal)


def digits(merkmal):
    return {"A_MASS": 2, "DREHMOMENT": 1, "BOHRUNG_D": 3}[merkmal]


def los_linie(nr, linie):
    return f"L{36 if linie == 1 else 26}{nr:03d}"


def los_fuer_messung(maschine, schicht, nr):
    if maschine == "SR-1":
        return los_linie(nr, 1)
    if maschine == "SR-2":
        return los_linie(nr, 2)
    # BZ-1 und MS-1: Stichprobe Fruehschicht aus Linie 1, Spaetschicht aus Linie 2
    return los_linie(nr, 1 if schicht == "F" else 2)


def drahtcharge(d):
    woche = (d - START).days // 14
    return f"DC-G3Si1-{2609 + woche:04d}"


def gasflasche(roboter, d):
    kw = d.isocalendar()[1]
    return f"GF-M21-{roboter}-KW{kw:02d}"


mess_rows, lauf_rows = [], []
d = START
nr = 90
while d <= END:
    if d.weekday() < 5:
        for schicht in ("F", "S"):
            nr += 1
            for linie, roboter in ((1, "SR-1"), (2, "SR-2")):
                lauf_rows.append([los_linie(nr, linie), d.isoformat(), schicht, linie, roboter,
                                  drahtcharge(d), gasflasche(roboter, d), LOSGROESSE])
            for merkmal, (einheit, maschinen) in MERKMALE.items():
                for maschine in maschinen:
                    mu, sd = mean_sd(merkmal, maschine, d)
                    for teil in range(1, 6):
                        wert = round(random.gauss(mu, sd), digits(merkmal))
                        mess_rows.append([d.isoformat(), schicht, maschine, merkmal, einheit,
                                          los_fuer_messung(maschine, schicht, nr), teil, wert])
    d += timedelta(days=1)

with open(out_mess, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["datum", "schicht", "maschine", "merkmal", "einheit", "los", "teil", "messwert"])
    w.writerows(mess_rows)

with open(out_lauf, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["los", "datum", "schicht", "linie", "schweissroboter", "drahtcharge", "gasflasche", "menge"])
    w.writerows(lauf_rows)

print(len(mess_rows), "Messwerte,", len(lauf_rows), "Laufkarten geschrieben")
