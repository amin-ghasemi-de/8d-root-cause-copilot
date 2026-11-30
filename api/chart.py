"""Regelkarte (X-quer-Karte) als PNG."""
from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import spc  # noqa: E402


def regelkarte_png(zeilen: list[dict], merkmal: str, maschine: str,
                   von: str | None = None, bis: str | None = None) -> bytes:
    ergebnis = spc.analysiere(zeilen, merkmal, maschine, von, bis, max_eintraege=None)  # alle Verletzungen
    alle = spc.untergruppen(zeilen, merkmal, maschine)
    auswahl = [u for u in alle if (von is None or u.datum >= von) and (bis is None or u.datum <= bis)]
    karte = ergebnis["regelkarte"]
    spez = ergebnis["spezifikation"]
    verletzt = {(v["datum"], v["schicht"]) for v in ergebnis["regelverletzungen"]}

    x = list(range(len(auswahl)))
    y = [u.mittel for u in auswahl]
    rot = [i for i, u in enumerate(auswahl) if (u.datum, u.schicht) in verletzt]

    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=120)
    ax.plot(x, y, marker="o", markersize=3.5, linewidth=1.2, color="#1f5f8b", label="Mittelwert je Schicht")
    if rot:
        ax.scatter(rot, [y[i] for i in rot], color="#c62828", s=28, zorder=3, label="Regelverletzung")
    ax.axhline(karte["mittellinie"], color="#555555", linewidth=1, label="Mittellinie")
    ax.axhline(karte["OEG"], color="#e08a00", linestyle="--", linewidth=1, label="Eingriffsgrenzen")
    ax.axhline(karte["UEG"], color="#e08a00", linestyle="--", linewidth=1)
    ax.axhline(spez["UGW"], color="#c62828", linestyle=":", linewidth=1.2, label="Toleranzgrenzen")
    ax.axhline(spez["OGW"], color="#c62828", linestyle=":", linewidth=1.2)

    schritt = max(1, len(auswahl) // 10)
    ax.set_xticks(x[::schritt])
    ax.set_xticklabels([f"{u.datum[5:]} {u.schicht}" for u in auswahl[::schritt]], rotation=45, ha="right", fontsize=8)
    kz = ergebnis["kennzahlen"]
    ax.set_title(f"X-quer-Karte {ergebnis['bezeichnung']} – {maschine}   "
                 f"(Cpk {kz['Cpk']:.2f}, Ppk {kz['Ppk']:.2f}, fiktive Daten)", fontsize=10)
    ax.set_ylabel(f"{merkmal} [{ergebnis['einheit']}]")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7, loc="lower left", ncol=3)
    fig.tight_layout()

    puffer = io.BytesIO()
    fig.savefig(puffer, format="png")
    plt.close(fig)
    return puffer.getvalue()
