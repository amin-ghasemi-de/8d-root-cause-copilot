"""SPC-API fuer den 8D Root-Cause Copilot (Langdock).

Endpunkte:
  GET  /health      – Statuspruefung
  GET  /merkmale    – Merkmale, Spezifikationen und Maschinen
  POST /spc         – SPC- und Cpk-Auswertung (JSON-Body)
  GET  /spc         – dieselbe Auswertung per Query-Parameter

Optionaler Schutz: Ist die Umgebungsvariable SPC_API_KEY gesetzt,
muss jeder Aufruf (ausser /health) den Header X-API-Key mitschicken.
"""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, Field

import spc

DATA_PATH = Path(os.getenv("DATA_PATH", Path(__file__).resolve().parent.parent / "data/messdaten/messdaten_k300.csv"))
API_KEY = os.getenv("SPC_API_KEY")

app = FastAPI(
    title="8D Copilot – SPC-API (fiktive Daten)",
    version="1.0.0",
    description="SPC- und Prozessfaehigkeitsauswertung fuer die fiktive Konsole K-300.",
)
ZEILEN = spc.lade_messdaten(DATA_PATH)


def pruefe_key(x_api_key: str | None = Header(default=None)) -> None:
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Ungueltiger oder fehlender X-API-Key")


class SpcAnfrage(BaseModel):
    merkmal: str = Field(..., examples=["A_MASS"], description="A_MASS, DREHMOMENT oder BOHRUNG_D")
    maschine: str = Field(..., examples=["SR-2"], description="z. B. SR-1, SR-2, MS-1, BZ-1")
    von: str | None = Field(None, examples=["2026-10-01"], description="Startdatum JJJJ-MM-TT (optional)")
    bis: str | None = Field(None, examples=["2026-11-20"], description="Enddatum JJJJ-MM-TT (optional)")


def _auswerten(merkmal: str, maschine: str, von: str | None, bis: str | None) -> dict:
    try:
        return spc.analysiere(ZEILEN, merkmal.strip().upper(), maschine.strip().upper(), von, bis)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "messwerte": len(ZEILEN)}


@app.get("/merkmale", dependencies=[Depends(pruefe_key)])
def merkmale() -> dict:
    maschinen = spc.maschinen_je_merkmal(ZEILEN)
    return {
        m: {"bezeichnung": b, "einheit": e, "UGW": u, "OGW": o, "sollwert": s, "maschinen": maschinen.get(m, [])}
        for m, (b, e, u, o, s) in spc.SPEZIFIKATION.items()
    }


@app.post("/spc", dependencies=[Depends(pruefe_key)])
def spc_post(anfrage: SpcAnfrage) -> dict:
    return _auswerten(anfrage.merkmal, anfrage.maschine, anfrage.von, anfrage.bis)


@app.get("/spc", dependencies=[Depends(pruefe_key)])
def spc_get(
    merkmal: str = Query(..., examples=["A_MASS"]),
    maschine: str = Query(..., examples=["SR-2"]),
    von: str | None = None,
    bis: str | None = None,
) -> dict:
    return _auswerten(merkmal, maschine, von, bis)
