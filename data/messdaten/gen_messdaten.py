"""Erzeugt fiktive Messdaten fuer die Konsole K-300 (Velden Komponenten GmbH, fiktiv).

Eingebautes Muster (absichtlich):
- SR-2 / A_MASS: ab 2026-10-26 driftet die Nahtdicke langsam nach unten
  (Ursache in der Story: Kontaktduese verschleisst, kein festes Wechselintervall an SR-2).
- SR-1 / A_MASS: stabil und faehig.
- MS-1 / DREHMOMENT: stabil und faehig.
- BZ-1 / BOHRUNG_D: stabil, aber nur knapp faehig (Cpk ~1.1).
"""
import csv
import random
import sys
from datetime import date, timedelta

random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 36)
out = sys.argv[1]

START = date(2026, 9, 1)
END = date(2026, 11, 20)
DRIFT_START = date(2026, 10, 26)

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


rows = []
d = START
los_nr = 26090
while d <= END:
    if d.weekday() < 5:
        for schicht in ("F", "S"):
            los_nr += 1
            for merkmal, (einheit, maschinen) in MERKMALE.items():
                for maschine in maschinen:
                    mu, sd = mean_sd(merkmal, maschine, d)
                    for teil in range(1, 6):
                        wert = round(random.gauss(mu, sd), digits(merkmal))
                        rows.append([d.isoformat(), schicht, maschine, merkmal, einheit,
                                     f"L{los_nr}", teil, wert])
    d += timedelta(days=1)

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["datum", "schicht", "maschine", "merkmal", "einheit", "los", "teil", "messwert"])
    w.writerows(rows)
print(len(rows), "Zeilen geschrieben")
