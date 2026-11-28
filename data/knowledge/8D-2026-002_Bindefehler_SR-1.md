# 8D-Bericht 8D-2026-002 – Bindefehler / a-Maß zu gering an SR-1

> Fiktive Daten – Velden Komponenten GmbH (erfundenes Unternehmen) – nur für Demo-Zwecke

| Feld | Inhalt |
|---|---|
| Teil | Konsole K-300 |
| Maschine | Schweißroboter SR-1 |
| Eröffnet | 2026-03-09 |
| Abgeschlossen | 2026-04-17 |
| Auslöser | Interne Reklamation Endprüfung |
| Betroffene Menge | 9 von 640 Teilen (Los L26031) |

## D1 – Team
Qualität (Teamleitung), Instandhaltung, Fertigung Schweißen, Fertigungsplanung.

## D2 – Problembeschreibung
Bei der Endprüfung wurden an 9 Konsolen Kehlnähte mit a-Maß 2,5–2,65 mm gefunden (Toleranz 2,7–3,6 mm). Teilweise Bindefehler am Nahtanfang. Nur SR-1, Frühschicht und Spätschicht betroffen.

## D3 – Sofortmaßnahmen
- Sperrung Los L26031, 100 %-Prüfung a-Maß, 9 Teile verschrottet.
- Kontaktdüse an SR-1 sofort gewechselt.

## D4 – Ursachenanalyse
Ishikawa (6M):
- **Maschine:** Kontaktdüse stark verschlissen (Bohrung oval) → Lichtbogen instabil → zu wenig Einbrand. **Bestätigt.**
- Material: Draht G3Si1 Charge geprüft – in Ordnung.
- Methode: Kein festes Wechselintervall für Kontaktdüsen, Wechsel „nach Bedarf“. **Systemursache.**
- Mensch, Messung, Mitwelt: keine Auffälligkeiten.

SPC-Rückblick: a-Maß an SR-1 zeigte über 10 Tage einen fallenden Trend, der in der monatlichen SPC-Auswertung nicht rechtzeitig erkannt wurde.

## D5 – Abstellmaßnahmen (geplant)
- Festes Wechselintervall Kontaktdüse alle 8 h an SR-1.
- Wechsel in Arbeitsanweisung AA-SW-01 aufnehmen.

## D6 – Umsetzung und Wirksamkeit
Umgesetzt 2026-03-20 an **SR-1**. Cpk a-Maß SR-1 danach 2,1 (vorher 0,9).

## D7 – Vorbeugung
- FMEA F-01 aktualisiert.
- Offener Punkt: Übertragung auf SR-2 (gleiche Brennertechnik) – **nicht umgesetzt**, da SR-2 zu diesem Zeitpunkt ohne Auffälligkeit war.

## D8 – Abschluss
Team gewürdigt, 8D geschlossen am 2026-04-17.
