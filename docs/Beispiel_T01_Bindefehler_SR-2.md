# Beispiel-Lauf T01 – Bindefehler an SR-2 (Hauptszenario)

> Originalausgabe des Langdock-Agenten, 28.11.2026. Fiktive Daten. Alle Kennzahlen stammen aus der SPC-API und wurden gegen die API-Logik nachgeprüft.

## Eingabe

```
Kundenreklamation vom 2026-11-23. Bei der Wareneingangsprüfung beim Kunden wurden an 12 von 500 Konsolen K-300 zu dünne Kehlnähte gefunden, teilweise Bindefehler am Nahtanfang. Lose L26199 bis L26208. Laut Laufkarte alle von Schweißroboter SR-2. Kunde droht mit Lieferstopp.
```

## Antwort 1 – Analyse und 8D-Entwurf

⚠️ KRITISCH – Sofortmaßnahmen innerhalb 24 h

Die Reklamation ist als **kritisch** einzustufen: Die Fehlerart hat B = 9 (sicherheitsrelevant), es handelt sich um eine Kundenreklamation mit Lieferstopp, und die Fehlerart ist ein Wiederholfehler von 8D-2026-002 (SR-1, März 2026). Der wichtigste Befund: Die Kontaktdüsen-Maßnahme aus 8D-2026-002 gilt nur für SR-1, an SR-2 ist sie nicht umgesetzt.

## Einordnung
- **Fehlerart:** a-Maß zu gering / Bindefehler, FMEA-Zeilen F-01, F-02, F-03 (jeweils B = 9). F-18 (Schlupf) beschreibt nur die Entdeckung und erhöht die Dringlichkeit nicht.
- **Dringlichkeit: kritisch.** Begründung: B = 9 laut FMEA (Leitfaden: sicherheitsrelevant), Kundenreklamation mit Lieferstopp, Wiederholfehler zu 8D-2026-002 (gleiche Fehlerart, innerhalb von 12 Monaten).
- **Wichtig zur Datenlage:** Die Maschinenzuordnung SR-2 stammt aus der Laufkarte und ist noch nicht unabhängig geprüft.

## SPC-Befund
SR-2, Merkmal a-Maß, Zeitraum 26.10. bis 20.11.2026 (die Abfrage war bis 23.11. angefragt, die Daten enden aber am 20.11.):

- **Stabilität:** nicht stabil. 33 Regelverletzungen (R1 bis R3), die erste am 29.10.2026 in der Frühschicht (Los L26175). Der Mittelwert liegt seit Anfang November unterhalb der unteren Eingriffsgrenze (3,047 mm).
- **Trend:** Mittelwert 3,056 mm in der ersten Hälfte, 2,830 mm in der zweiten Hälfte. Die Mitte der Toleranz liegt bei 3,15 mm, der Mittelwert der zweiten Hälfte liegt nur 0,13 mm über der Untergrenze 2,70 mm.
- **Fähigkeit:** Cpk 1,10 (nach Leitfaden „bedingt fähig“), Ppk 0,55 (nicht fähig). Der große Abstand zwischen Cpk und Ppk zeigt eine Verschiebung des Prozesses über die Zeit, nicht nur eine zu große Streuung. Die Abfrage bewertet den Prozess nach Ppk als nicht fähig.
- **Werte unter Toleranz:** 6 Einzelwerte zwischen 2,63 und 2,66 mm, alle in den Losen L26205 bis L26207 (19. und 20.11.).
- **Lücke zur Reklamation:** Der Kunde meldet 12 Teile in den Losen L26199 bis L26208. Die SPC zeigt Einzelwerte unter Toleranz nur für drei dieser Lose, und Daten ab 21.11. fehlen. Das spricht für Stichprobenlücken (5 Teile pro Schicht) oder ein abweichendes Messverfahren beim Kunden; das ist zu prüfen.
- **Vergleichsmaschine SR-1:** noch nicht abgefragt. Die SPC-Abfrage kann in dieser Anfrage nur einmal ausgeführt werden.

## Ähnliche 8D-Berichte / Lessons Learned

| 8D | Maschine | Inhalt | Relevanz |
|---|---|---|---|
| **8D-2026-002** | SR-1 | Bindefehler, a-Maß 2,5–2,65 mm. Ursache: verschlissene Kontaktdüse. Maßnahme: Wechsel alle 8 h | **Hoch / Wiederholfehler.** Übertragung auf SR-2 als offener Punkt in D7 vermerkt, **nicht umgesetzt**. Der fallende SPC-Trend wurde in der monatlichen Auswertung nicht rechtzeitig erkannt. |
| **8D-2026-004** | SR-2 | Spritzer, Spannung 26 V statt 22–24 V nach Programmänderung | Hoch. Parameter-Verriegelung ist umgesetzt; Wirksamkeit an SR-2 ist nicht belegt. |
| 8D-2025-014 | SR-1 | Porosität, Gasdurchfluss 8 statt 12–15 l/min | Gering. Gasdurchfluss-Prüfung je Schicht (AA-SW-01 Abschnitt 2) prüfen. |
| 8D-2026-006, -007, -009, -011 | MS-1, SR-1, BZ-1 | Schrauben, Verzug, Bohrung, fehlende Schraube | Nicht übertragbar |

**Konkrete Abweichung:** AA-SW-01 (Rev. E) legt für SR-1 einen Düsenwechsel alle 8 h fest, für SR-2 „nach Bedarf“. Die FMEA-Maßnahme F-01 („Festes Wechselintervall auf alle Schweißroboter ausrollen“) ist ebenfalls noch offen.

## Ursachenhypothesen (6M)

**Fehlerursache**

| 6M | Hypothese | Beleg (Quelle) | Status |
|---|---|---|---|
| Maschine | Kontaktdüse SR-2 verschlissen, Lichtbogen instabil, zu wenig Einbrand | 8D-2026-002 (bestätigt an SR-1), AA-SW-01 Abschnitt 3, FMEA F-01 (A = 5) | **zu prüfen** (Muster plausibel, an SR-2 nicht gemessen) |
| Maschine | Drahtvorschub schwankt | FMEA F-02 (A = 3), keine SR-2-Daten | zu prüfen |
| Maschine | Brennerposition nach Kollision verstellt | FMEA F-03 (A = 2), kein Kollisionsprotokoll vorliegend | zu prüfen |
| Methode | Schweißparameter außerhalb AA-SW-01 nach Programmänderung | 8D-2026-004 (SR-2, 26 V) | zu prüfen (Wirksamkeit der Verriegelung an SR-2 nicht belegt) |
| Methode | Kein festes Düsenwechselintervall an SR-2 | AA-SW-01 Abschnitt 3 | zu prüfen (Lücke belegt, Wirkung nicht) |
| Material | Draht- oder Gaschargen-Einfluss | Keine Chargendaten zu den Losen | zu prüfen (geringe Priorität) |
| Mensch | Schichtabhängiger Fehler | SPC: Einzelwerte in Früh- und Spätschicht | unwahrscheinlich als alleinige Ursache |
| Messung | Messverfahren oder Lehre beim Kunden/intern weicht ab | Kunde 12 Teile, SPC nur 3 Lose mit Einzelwerten | zu prüfen (Messsystemanalyse) |
| Mitwelt | – | Keine Hinweise | nicht bewertet |

**Schlupfursache** (warum wurde es nicht entdeckt?)

| 6M | Hypothese | Beleg (Quelle) | Status |
|---|---|---|---|
| Methode | a-Maß-Auswertung nur monatlich, Trend seit 29.10. nicht erkannt | AA-SW-01 Abschnitt 5, FMEA F-18 (E = 7, RPZ 224), gleicher Schlupf in 8D-2026-002 | zu prüfen (Ist-Auswertung prüfen) |
| Methode | Reaktionsplan kennt nur Toleranzverletzungen, nicht Eingriffsgrenzen | AA-SW-01 Abschnitt 5 | **bestätigt** (Dokumentinhalt) |
| Messung | Stichprobe 5 Teile/Schicht erkennt Abweichungen nicht zuverlässig | AA-SW-01 Abschnitt 4, SPC-Befund | zu prüfen |
| Methode | Lessons Learned aus 8D-2026-002 nicht auf SPC-Frequenz übertragen | 8D-2026-002 D7 | **bestätigt** (Berichtsinhalt) |

## 8D-Entwurf D1–D4

**D1 – Team (Vorschlag):** Qualität (Teamleitung), Instandhaltung (Düse, Drahtvorschub), Fertigung Schweißen (Schichtleitung F/S SR-2), Fertigungsplanung (Programme und Parameter), Messtechnik, Kundenbetreuung/Vertrieb.

**D2 – Problembeschreibung**
- **Was:** Kehlnahtdicke zu gering (teils unter 2,70 mm), teilweise Bindefehler am Nahtanfang (Fehlerart F-01).
- **Wo:** Schweißroboter SR-2, Kundenwareneingangsprüfung beim Kunden.
- **Wann:** Reklamation 23.11.2026; SPC-Auffälligkeit ab 29.10.2026.
- **Wie viel:** 12 von 500 Konsolen (2,4 %), Lose L26199 bis L26208.

**D3 – Sofortmaßnahmen (Vorschlag, Entscheidung durch die Werkleitung)**
1. SR-2 stoppen oder Freigabe nur nach 100 %-Prüfung des a-Maßes und Sichtprüfung des Nahtanfangs.
2. Sperrung aller SR-2-Teile seit Los L26175 (erste Regelverletzung), mindestens L26199 bis L26208.
3. Kontaktdüse an SR-2 sofort wechseln und Wechselintervall auf 8 h festlegen (wie an SR-1).
4. Parameter im SR-2-Programm gegen AA-SW-01 (22–24 V) prüfen.
5. Kunde: 100 %-Sortierung der beim Kunden und im Lager befindlichen Restmengen, Abstimmung zum Lieferstopp.
6. Werkleitung und Kundenbetreuung informieren.

**D4 – Wahrscheinlichste Ursache und Prüfschritte**
- **Wahrscheinlichste Fehlerursache (zu prüfen):** verschlissene Kontaktdüse an SR-2 mit instabilem Lichtbogen, analog zu 8D-2026-002.
- **Begründung:** Bindefehler am Nahtanfang passt zum Muster an SR-1, der SPC-Trend fällt, und an SR-2 gibt es kein festes Düsenwechselintervall.
- **Prüfschritte zur Bestätigung:**
  1. Düse von SR-2 ausbauen, Bohrung vermessen (oval?), mit der Düse von SR-1 vergleichen.
  2. Schliffprobe an Teilen mit Bindefehler (Einbrand) und a-Maß-Messung mit der Kehlnahtlehre vergleichen.
  3. Roboterprotokolle zu Strom, Spannung und Drahtvorschub seit Oktober auswerten.
  4. Kollisions- und Programmänderungsprotokoll SR-2 prüfen (F-03, 8D-2026-004).
  5. Messsystemanalyse Kehlnahtlehre, Abgleich mit dem Kundenmessverfahren.
  6. Vergleichsabfrage SR-1 (a-Maß) durchführen.

## Vorschlag D5–D7 (Vorschlag – vom Team zu bewerten)
- **D5 (Abstellmaßnahmen):** Festes Düsenwechselintervall von 8 h für SR-1 und SR-2 in AA-SW-01 festschreiben (FMEA F-01 ausrollen). Reaktionsplan AA-SW-01 um Eingriffsgrenzen und Regelverletzungen ergänzen. SPC-Auswertung täglich statt monatlich (FMEA F-18, Empfehlung).
- **D6 (Umsetzung und Wirksamkeit):** Cpk und Ppk SR-2 nach vier Wochen messen, Ziel Ppk ≥ 1,33 und keine Regelverletzungen über 20 Schichten. Prüfen, ob die Parameter-Verriegelung aus 8D-2026-004 an SR-2 wirkt.
- **D7 (Vorbeugung):** Lessons Learned aus 8D-2026-002 maschinenübergreifend abarbeiten. FMEA F-01, F-02, F-03 und F-18 aktualisieren, Drahtvorschub-Überwachung (F-02) und automatische Brennervermessung (F-03) prüfen.

## Offene Fragen an das Team
1. Stückzahl je Los L26199 bis L26208 und Zuordnung der 12 reklamierten Teile zu den Losen.
2. Messverfahren des Kunden (Kehlnahtlehre oder Schliff) und Messort. Warum zeigt die SPC nur 3 der 10 Lose mit Einzelwerten unter Toleranz?
3. SPC-Daten ab 21.11.2026 und Schicht der 12 reklamierten Teile.
4. Wechselprotokoll der Kontaktdüse an SR-2 (wann zuletzt, Ist-Zustand der Düse).
5. Programmänderungen und Parameterabweichungen an SR-2 seit Oktober 2026.
6. Gibt es Reaktionen auf die 33 Regelverletzungen seit 29.10.2026, und wer wurde informiert?
7. Vergleichsabfrage SR-1 steht noch aus. Soll sie separat angefordert werden?
8. Lieferstopp: Frist und Umfang laut Kundenvertrag, und wer kommuniziert mit dem Kunden?

## Folgefrage

```
Ja, bitte führe jetzt die Vergleichsabfrage für SR-1 im gleichen Zeitraum durch.
```

## Antwort 2 – Vergleich SR-1 / SR-2

Die Vergleichsabfrage für SR-1 ist abgeschlossen. SR-1 ist im selben Zeitraum (26.10. bis 20.11.2026) vollkommen stabil, SR-2 dagegen nicht.

| Kennzahl | SR-1 | SR-2 |
|---|---|---|
| Stabilität | stabil, 0 Regelverletzungen | nicht stabil, 33 Regelverletzungen |
| Mittelwert (Sollwert 3,15 mm) | 3,149 mm | 2,943 mm |
| Trend (1. zu 2. Hälfte) | 3,153 zu 3,145 mm | 3,056 zu 2,830 mm |
| Cpk / Ppk | 2,32 / 2,30 (fähig) | 1,10 / 0,55 (nicht fähig nach Ppk) |
| Werte unter Toleranz (2,70 mm) | 0 | 6 |

**Was das für die Analyse bedeutet:**

- **Die Übertragungslücke ist bestätigt.** SR-1 arbeitet seit der Maßnahme aus 8D-2026-002 mit festem Düsenwechsel alle 8 h und ist stabil. SR-2 hat dieses Intervall nicht, und dort ist der Prozess instabil. Das stützt die Hypothese der verschlissenen Kontaktdüse an SR-2 deutlich, bestätigt sie aber noch nicht: Die Düse von SR-2 ist nicht vermessen, und Parameter, Drahtvorschub und Kollisionen an SR-2 sind noch nicht geprüft.
- **SR-1 ist als Ursache auszuschließen.** Die SPC-Daten geben für SR-1 keinen Hinweis auf die reklamierten Teile. Eine Sperrung von SR-1 ist nach diesen Daten nicht begründet, eine Stichprobenprüfung als Vergleich bleibt sinnvoll.
- **Die Lücke in der Abdeckung bleibt bestehen.** Die 12 reklamierten Teile sind nicht in den SPC-Daten von SR-2 abgebildet (nur 6 Einzelwerte in 3 Losen), und die Daten enden am 20.11., das Fehlerdatum ist der 23.11. Die Frage nach dem Messverfahren beim Kunden und den Daten ab 21.11. bleibt offen.

**Konsequenzen für den Entwurf:**
- In D4 bleibt die Ursache „zu prüfen“, aber mit deutlich stärkerer Stützung durch den Vergleich mit SR-1.
- Die Maßnahme D5, das feste Düsenwechselintervall von 8 h für SR-2, gewinnt an Gewicht. Sie sollte nach Freigabe durch das Team sofort umgesetzt werden, nicht erst nach der Ursachenbestätigung.
- Der Vorschlag zur Schliffprobe an Teilen mit Bindefehler bleibt der wichtigste Test, um den Zusammenhang zwischen Düse und Bindefehler direkt zu prüfen.
