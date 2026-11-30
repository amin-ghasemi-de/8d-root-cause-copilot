"""SPC-API fuer den 8D Root-Cause Copilot (Langdock).

Endpunkte:
  GET  /health      – Statuspruefung
  GET  /merkmale    – Merkmale, Spezifikationen und Maschinen
  POST /spc         – SPC- und Cpk-Auswertung (JSON-Body)
  GET  /spc         – dieselbe Auswertung per Query-Parameter
  GET  /spc/chart   – Regelkarte (X-quer-Karte) als PNG
  POST /spc/chart-link – signierter, zeitlich begrenzter Link zur Regelkarte (fuer Chat und E-Mail)
  GET  /chart.png   – Regelkarte ueber signierten Link, ohne API-Key
  POST /los         – Los-Rueckverfolgung: Laufkarte + SPC-Stichprobe des Loses (JSON-Body)
  GET  /los/{los}   – dieselbe Rueckverfolgung per Pfad

Optionaler Schutz: Ist die Umgebungsvariable SPC_API_KEY gesetzt,
muss jeder Aufruf (ausser /health und /chart.png) den Header X-API-Key mitschicken.
/chart.png prueft stattdessen die HMAC-Signatur und die Ablaufzeit des Links.
Optional: PUBLIC_BASE_URL setzt die oeffentliche Basisadresse fuer die Links.
"""
from __future__ import annotations

import os
from pathlib import Path

from datetime import datetime, timezone

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

import chart
import freigabe
import laufkarte
import spc

BASIS = Path(__file__).resolve().parent.parent / "data/messdaten"
DATA_PATH = Path(os.getenv("DATA_PATH", BASIS / "messdaten_k300.csv"))
LAUFKARTEN_PATH = Path(os.getenv("LAUFKARTEN_PATH", BASIS / "laufkarten_k300.csv"))
API_KEY = os.getenv("SPC_API_KEY")
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")

app = FastAPI(
    title="8D Copilot – SPC-API (fiktive Daten)",
    version="1.2.0",
    description="SPC-, Prozessfaehigkeits- und Rueckverfolgungsauswertung fuer die fiktive Konsole K-300.",
)
ZEILEN = spc.lade_messdaten(DATA_PATH)
LAUFKARTEN = laufkarte.lade_laufkarten(LAUFKARTEN_PATH)


def pruefe_key(x_api_key: str | None = Header(default=None)) -> None:
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Ungueltiger oder fehlender X-API-Key")


def _leer_zu_none(wert: str | None) -> str | None:
    """Langdock schickt leere Formularfelder als "" – das soll wie 'nicht gesetzt' wirken."""
    return wert.strip() or None if wert is not None else None


class SpcAnfrage(BaseModel):
    merkmal: str = Field(..., examples=["A_MASS"], description="A_MASS, DREHMOMENT oder BOHRUNG_D")
    maschine: str = Field(..., examples=["SR-2"], description="z. B. SR-1, SR-2, MS-1, BZ-1")
    von: str | None = Field(None, examples=["2026-10-01"], description="Startdatum JJJJ-MM-TT (optional)")
    bis: str | None = Field(None, examples=["2026-11-20"], description="Enddatum JJJJ-MM-TT (optional)")


class ChartLinkAnfrage(SpcAnfrage):
    gueltig_stunden: int = Field(freigabe.STANDARD_STUNDEN, ge=1, le=freigabe.MAX_STUNDEN,
                                 description="Gueltigkeit des Links in Stunden (1–168)")


class LosAnfrage(BaseModel):
    los: str = Field(..., examples=["L26206"], description="Losnummer, z. B. L26206 (Linie 2) oder L36206 (Linie 1)")


def _auswerten(merkmal: str, maschine: str, von: str | None, bis: str | None) -> dict:
    try:
        return spc.analysiere(ZEILEN, merkmal.strip().upper(), maschine.strip().upper(),
                              _leer_zu_none(von), _leer_zu_none(bis))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e


def _los(los: str) -> dict:
    try:
        return laufkarte.rueckverfolgung(los, LAUFKARTEN, ZEILEN)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e.args[0])) from e


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "messwerte": len(ZEILEN), "laufkarten": len(LAUFKARTEN)}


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


@app.get("/spc/chart", dependencies=[Depends(pruefe_key)], response_class=Response,
         responses={200: {"content": {"image/png": {}}}})
def spc_chart(
    merkmal: str = Query(..., examples=["A_MASS"]),
    maschine: str = Query(..., examples=["SR-2"]),
    von: str | None = None,
    bis: str | None = None,
) -> Response:
    try:
        png = chart.regelkarte_png(ZEILEN, merkmal.strip().upper(), maschine.strip().upper(),
                                   _leer_zu_none(von), _leer_zu_none(bis))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    return Response(content=png, media_type="image/png")


def _png(merkmal: str, maschine: str, von: str | None, bis: str | None) -> bytes:
    try:
        return chart.regelkarte_png(ZEILEN, merkmal, maschine, von, bis)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e


def _basis_url(request: Request) -> str:
    if PUBLIC_BASE_URL:
        return PUBLIC_BASE_URL
    basis = str(request.base_url).rstrip("/")
    # Hinter dem Azure-Proxy kommt die Anfrage intern als http an.
    if request.headers.get("x-forwarded-proto") == "https" and basis.startswith("http://"):
        basis = "https://" + basis[len("http://"):]
    return basis


@app.post("/spc/chart-link", dependencies=[Depends(pruefe_key)])
def spc_chart_link(anfrage: ChartLinkAnfrage, request: Request) -> dict:
    merkmal = anfrage.merkmal.strip().upper()
    maschine = anfrage.maschine.strip().upper()
    von, bis = _leer_zu_none(anfrage.von), _leer_zu_none(anfrage.bis)
    ergebnis = _auswerten(merkmal, maschine, von, bis)  # prueft Merkmal/Maschine, liefert Kurzbefund

    query, exp = freigabe.erzeuge_query(merkmal, maschine, von, bis, anfrage.gueltig_stunden)
    bild_url = f"{_basis_url(request)}/chart.png?{query}"
    gueltig_bis = datetime.fromtimestamp(exp, tz=timezone.utc).isoformat(timespec="seconds")
    zeitraum = f"{von or 'Anfang'} bis {bis or 'Ende'}"
    titel = f"Regelkarte {merkmal} {maschine} ({zeitraum}, fiktive Daten)"
    kz = ergebnis["kennzahlen"]
    return {
        "bild_url": bild_url,
        "gueltig_bis": gueltig_bis,
        "markdown": f"![{titel}]({bild_url})",
        "html": (f"<p>{titel}</p><p><img src=\"{bild_url}\" alt=\"{titel}\" width=\"800\"></p>"
                 f"<p>Stabilitaet: {ergebnis['stabilitaet']}<br>Cpk {kz['Cpk']}, Ppk {kz['Ppk']}</p>"
                 f"<p><a href=\"{bild_url}\">Regelkarte oeffnen</a> (gueltig bis {gueltig_bis} UTC)</p>"),
        "kurzbefund": {"stabilitaet": ergebnis["stabilitaet"], "Cpk": kz["Cpk"], "Ppk": kz["Ppk"]},
    }


@app.get("/chart.png", response_class=Response, responses={200: {"content": {"image/png": {}}}})
def chart_signiert(
    merkmal: str,
    maschine: str,
    exp: int,
    sig: str,
    von: str | None = None,
    bis: str | None = None,
) -> Response:
    von, bis = _leer_zu_none(von), _leer_zu_none(bis)
    if not freigabe.ist_gueltig(merkmal, maschine, von, bis, exp, sig):
        raise HTTPException(status_code=403, detail="Link ungueltig oder abgelaufen")
    png = _png(merkmal, maschine, von, bis)
    return Response(content=png, media_type="image/png",
                    headers={"Cache-Control": "private, max-age=3600"})


@app.post("/los", dependencies=[Depends(pruefe_key)])
def los_post(anfrage: LosAnfrage) -> dict:
    return _los(anfrage.los)


@app.get("/los/{los}", dependencies=[Depends(pruefe_key)])
def los_get(los: str) -> dict:
    return _los(los)
