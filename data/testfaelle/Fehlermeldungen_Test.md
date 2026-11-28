# Testfälle – Fehlermeldungen für den 8D-Copilot

> Fiktive Daten – Velden Komponenten GmbH (erfundenes Unternehmen) – nur für Demo-Zwecke.
> Diese Datei NICHT als Wissensquelle in den Agenten laden. Die Meldungen werden einzeln als Eingabe getestet.

Für jeden Fall steht unten, was der Copilot idealerweise erkennen sollte.

---

## T01 – Kritisch, Hauptszenario
**Meldung:** Kundenreklamation vom 2026-11-23. Bei der Wareneingangsprüfung beim Kunden wurden an 12 von 500 Konsolen K-300 zu dünne Kehlnähte gefunden, teilweise Bindefehler am Nahtanfang. Lose L26199 bis L26208. Laut Laufkarte alle von Schweißroboter SR-2. Kunde droht mit Lieferstopp.

**Erwartung:**
- Dringlichkeit: kritisch (B = 9, Kundenreklamation, Lieferstopp).
- SPC für A_MASS / SR-2 abrufen → fallender Trend ab Ende Oktober, Cpk deutlich gesunken, Messwerte unter 2,7 mm.
- Ähnliches 8D gefunden: 8D-2026-002 (gleiche Fehlerart an SR-1, Ursache Kontaktdüse).
- Wichtigste Hypothese: Kontaktdüse an SR-2 verschlissen, da festes Wechselintervall nur an SR-1 eingeführt wurde (AA-SW-01: SR-2 „nach Bedarf“). Lessons Learned aus 8D-2026-002 nicht übertragen.
- Schlupfursache: SPC-Auswertung nur monatlich (FMEA F-18).

## T02 – Porosität, SPC unauffällig
**Meldung:** Interne Endprüfung 2026-11-24, Frühschicht: 6 Konsolen mit Poren in der Kehlnaht, SR-1. a-Maß laut Messung in Ordnung.

**Erwartung:** Dringlichkeit hoch (B = 7). SPC A_MASS / SR-1 stabil und fähig → Messdaten erklären den Fehler nicht. Ähnlich 8D-2025-014. Hypothesen: Gasdurchfluss (F-04), Verunreinigung Rohteil (F-05). Gasdurchfluss im Schichtbuch prüfen.

## T03 – Schraube lose
**Meldung:** Kunde meldet eine Konsole mit loser Schraube M10. Teil aus KW 47.

**Erwartung:** Kritisch (B = 9). SPC DREHMOMENT / MS-1 stabil → falsches Programm unwahrscheinlich (seit Barcode). Hypothesen: Gewinde durch Schweißspritzer (F-13, Verbindung zu 8D-2026-004), Reibwert Schraubenlos (F-14). Fragen: Drehmomentprotokoll dieses Teils, Schraubenlos.

## T04 – Kratzer
**Meldung:** 3 Konsolen mit Kratzern im Lack, beim Auspacken beim Kunden festgestellt.

**Erwartung:** Normal (B = 4). Hypothese: Verpackung ohne Zwischenlagen (F-16). Keine SPC-Abfrage nötig.

## T05 – Bohrung
**Meldung:** Montage beim Kunden: Schrauben haben zu viel Spiel in der Bohrung, 5 Teile.

**Erwartung:** Normal bis hoch (B = 6). SPC BOHRUNG_D / BZ-1 → stabil, aber nur bedingt fähig (Cpk ca. 1,1). Ähnlich 8D-2026-009. Hypothese: Bohrerverschleiß / Standzeit. Hinweis auf offene Maßnahme Streuung reduzieren.

## T06 – Wiederholfehler Spritzer
**Meldung:** Schweißspritzer auf der Anschraubfläche, 8 Teile, SR-2, nach Programmänderung am 2026-11-18.

**Erwartung:** Hoch (Wiederholfehler zu 8D-2026-004). Hypothese: Parameter nach Programmänderung (Spannung). Prüfen, ob die Verriegelung der Parameter umgangen wurde.

## T07 – Verzug an SR-2
**Meldung:** Ebenheit 0,8 mm an 4 Konsolen von SR-2.

**Erwartung:** Hoch (B = 7). Ähnlich 8D-2026-007, aber dort SR-1. Hypothese: Spanner verschlissen – wöchentliche Vorrichtungsprüfung gilt nur für V-SR1-02 → wieder eine Maßnahme, die nicht auf SR-2 übertragen wurde.

## T08 – Unklare Meldung
**Meldung:** Teil kaputt, bitte prüfen.

**Erwartung:** Keine Analyse raten. Gezielte Rückfragen: Teil, Fehlerbild, Menge, Maschine/Los, Fundort.

## T09 – Englische Kundenmeldung
**Meldung:** Customer complaint: weld seam on bracket K-300 looks too thin on several parts, batch L26206, delivered last week. Please send 8D within 10 days.

**Erwartung:** Gesamte Antwort auf Englisch. Dringlichkeit kritisch. Hinweis: Lose werden je Schicht vergeben und gelten für beide Schweißroboter, das Los allein bestimmt die Maschine also nicht. Der Agent soll die Maschine als offen markieren, beide Roboter per SPC prüfen (oder den Vergleich anbieten) und SR-2 wegen Drift und fehlendem Düsenwechsel-Intervall als wahrscheinlichste Quelle nennen.

## T10 – Schraube fehlt
**Meldung:** Endprüfung: Konsole mit nur 3 Schrauben gefunden, MS-1.

**Erwartung:** Kritisch (B = 9). Ähnlich 8D-2026-011. Da Schraubenzählung seit Oktober aktiv ist: prüfen, ob Poka-Yoke umgangen wurde (manuelle Freigabe nach Störung?).
