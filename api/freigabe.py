"""Signierte, zeitlich begrenzte Links fuer die Regelkarte.

Problem: Ein Bild in Chat oder E-Mail kann keinen X-API-Key-Header mitschicken.
Loesung: Die API erzeugt (mit Key) einen Link, der genau eine Abfrage erlaubt
und nach Ablauf ungueltig wird. Die Signatur ist ein HMAC-SHA256 ueber alle
Parameter plus Ablaufzeit. Wer auch nur ein Zeichen aendert (Maschine, Zeitraum,
Ablaufzeit), bekommt 403. Der Server speichert nichts; er rechnet die Signatur
beim Aufruf einfach neu nach.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time
from urllib.parse import urlencode

# Geheimnis fuer die Signatur: eigener Wert, sonst der API-Key, sonst (nur lokal)
# ein Zufallswert pro Prozessstart.
_GEHEIMNIS = (os.getenv("SIGNATUR_GEHEIMNIS") or os.getenv("SPC_API_KEY") or secrets.token_hex(32)).encode()

STANDARD_STUNDEN = 24
MAX_STUNDEN = 168  # 7 Tage


def _nachricht(merkmal: str, maschine: str, von: str | None, bis: str | None, exp: int) -> bytes:
    return f"{merkmal}|{maschine}|{von or ''}|{bis or ''}|{exp}".encode()


def signatur(merkmal: str, maschine: str, von: str | None, bis: str | None, exp: int) -> str:
    return hmac.new(_GEHEIMNIS, _nachricht(merkmal, maschine, von, bis, exp), hashlib.sha256).hexdigest()


def erzeuge_query(merkmal: str, maschine: str, von: str | None, bis: str | None,
                  stunden: int = STANDARD_STUNDEN, jetzt: float | None = None) -> tuple[str, int]:
    """Gibt (Query-String, Ablaufzeit als Unix-Sekunden) zurueck."""
    stunden = max(1, min(int(stunden), MAX_STUNDEN))
    exp = int((jetzt if jetzt is not None else time.time()) + stunden * 3600)
    parameter = {"merkmal": merkmal, "maschine": maschine}
    if von:
        parameter["von"] = von
    if bis:
        parameter["bis"] = bis
    parameter["exp"] = str(exp)
    parameter["sig"] = signatur(merkmal, maschine, von, bis, exp)
    return urlencode(parameter), exp


def ist_gueltig(merkmal: str, maschine: str, von: str | None, bis: str | None,
                exp: int, sig: str, jetzt: float | None = None) -> bool:
    if exp < (jetzt if jetzt is not None else time.time()):
        return False
    erwartet = signatur(merkmal, maschine, von, bis, exp)
    return hmac.compare_digest(erwartet, sig or "")
