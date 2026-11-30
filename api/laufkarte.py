"""Los-Rueckverfolgung: Laufkarte eines Loses plus die SPC-Stichprobe aus genau diesem Los."""
from __future__ import annotations

import csv
from pathlib import Path

from spc import SPEZIFIKATION


def lade_laufkarten(pfad: str | Path) -> dict[str, dict]:
    with open(pfad, encoding="utf-8") as f:
        return {z["los"]: z for z in csv.DictReader(f)}


def rueckverfolgung(los: str, laufkarten: dict[str, dict], messdaten: list[dict]) -> dict:
    los = los.strip().upper()
    karte = laufkarten.get(los)
    if karte is None:
        raise KeyError(f"Los '{los}' nicht gefunden. Lose haben das Format L36nnn (Linie 1, SR-1) "
                       f"oder L26nnn (Linie 2, SR-2).")

    stichproben: dict[tuple[str, str], list[float]] = {}
    for z in messdaten:
        if z["los"] == los:
            stichproben.setdefault((z["merkmal"], z["maschine"]), []).append(float(z["messwert"]))

    messungen = []
    for (merkmal, maschine), werte in sorted(stichproben.items()):
        _, einheit, ugw, ogw, _ = SPEZIFIKATION[merkmal]
        ausserhalb = [w for w in werte if w < ugw or w > ogw]
        messungen.append({
            "merkmal": merkmal, "maschine": maschine, "einheit": einheit,
            "UGW": ugw, "OGW": ogw, "werte": werte,
            "min": min(werte), "max": max(werte),
            "ausserhalb_toleranz": ausserhalb,
            "status": "niO" if ausserhalb else "iO",
        })

    return {
        "los": los,
        "datum": karte["datum"],
        "schicht": karte["schicht"],
        "linie": int(karte["linie"]),
        "schweissroboter": karte["schweissroboter"],
        "drahtcharge": karte["drahtcharge"],
        "gasflasche": karte["gasflasche"],
        "menge": int(karte["menge"]),
        "spc_stichprobe": messungen,
        "hinweis": ("Fiktive Demo-Daten. Die SPC-Stichprobe umfasst 5 Teile je Merkmal und Schicht; "
                    "nicht jedes Los enthaelt Stichproben aller Merkmale."),
    }
