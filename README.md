# 8D Root-Cause Copilot – Microsoft Copilot Studio

**KI-Agent für die Fehleranalyse in der Fertigung, gebaut in Microsoft Copilot Studio. Er beantwortet Fragen aus Qualitätsdokumenten, ruft über drei Agent-Workflows eine eigene SPC-API auf, zeigt Regelkarten im Chat und versendet sie über Outlook – erst nach Bestätigung durch den Nutzer.**

> ⚠️ **Alle Daten sind fiktiv.** Teil „Konsole K-300“, Maschinen, Messwerte, FMEA und 8D-Berichte wurden für dieses Projekt erfunden. Gebaut in einer eigenen Microsoft-365-Testumgebung mit Copilot-Studio-Testlizenz. Der Agent ist nicht veröffentlicht (Status *Draft*); alle Tests liefen im Testbereich *Preview*.

🎬 **Demo-Video (2 min, ohne Ton, mit Untertiteln):** https://youtu.be/6PzpjZTw95Y

---

## Überblick

| Baustein in Copilot Studio | Aufgabe |
|---|---|
| **Instructions** | Rolle, Regeln und 8D-Vorgehen des Agenten |
| **Knowledge** – 11 Dateien | FMEA, 8D-Berichte, Arbeitsanweisungen, Leitfaden 8D/Ishikawa |
| **Workflow `SPC-Analyse`** | Cpk, Ppk, Stabilität und Trend einer Maschine abrufen |
| **Workflow `Los-Rückverfolgung`** | Zu einer Losnummer Maschine, Schicht und Drahtcharge finden |
| **Workflow `Regelkarte`** | Regelkarte als Bild-Link erzeugen |
| **Office 365 Outlook – `Send an email (V2)`** | Regelkarte per E-Mail senden |

Die drei Workflows rufen per HTTP eine eigene SPC-API auf (Python/FastAPI auf Azure Container Apps, Ordner [`api/`](api/)).

![Agent in Copilot Studio](screenshots/01_agent_in_copilot_studio.png)

---

## 1. Wissen aus Dokumenten

Unter *Knowledge* sind 11 Dateien hinterlegt. Websuche und Microsoft-365-Daten sind deaktiviert – der Agent antwortet nur aus diesen Dokumenten und nennt immer die Quelle.

![Knowledge mit 11 Dateien](screenshots/02_wissen_11_dateien.png)

**Frage:** *Welche FMEA-Zeilen betreffen ein zu geringes a-Maß beim Schweißen?*

![Antwort FMEA](screenshots/03_wissensfrage_fmea.png)

**Frage:** *Wie oft wird die Kontaktdüse an SR-2 laut Arbeitsanweisung gewechselt?* – Der Agent findet „nach Bedarf“ und erkennt, dass das feste 8-h-Intervall nur für SR-1 gilt.

![Antwort Arbeitsanweisung](screenshots/04_wissensfrage_arbeitsanweisung.png)

---

## 2. Agent-Workflows

Alle drei Workflows haben denselben Aufbau:

```
When an agent calls the flow  →  HTTP (POST an die SPC-API)  →  Respond to the agent
```

**Workflow `SPC-Analyse`**

![Workflow SPC-Analyse](screenshots/05_workflow_spc_analyse.png)

Testlauf für das a-Maß an SR-2: Cpk 1,54, Ppk 0,72, nicht stabil, 33 Regelverletzungen.

![Testlauf SPC-Analyse](screenshots/06_workflow_testlauf_spc.png)

**Workflow `Los-Rückverfolgung`** – Los L26206 kommt von SR-2, Spätschicht am 19.11., Drahtcharge DC-G3Si1-2614.

![Workflow Los-Rückverfolgung](screenshots/07_workflow_los_rueckverfolgung.png)

**Workflow `Regelkarte`** – liefert einen signierten, 24 h gültigen Link zum Bild der Regelkarte.

![Workflow Regelkarte](screenshots/08_workflow_regelkarte.png)

Jedes Tool hat eine eigene *Description for AI*. Daran entscheidet der Agent, wann er welches Tool aufruft.

![Beschreibung für die KI](screenshots/09_tool_beschreibung_fuer_ki.png)

---

## 3. Tests im Chat

**Frage:** *Ist der Schweißprozess an SR-2 beim a-Maß stabil?* – Der Agent ruft `SPC-Analyse` auf und weist darauf hin, dass der Cpk allein irreführend ist.

![Chat SPC-Analyse](screenshots/10_chat_spc_analyse.png)

**Englische Kundenreklamation:**

```
Customer complaint: weld seam on bracket K-300 looks too thin on several parts, batch L26206, delivered last week. Please send 8D within 10 days.
```

Der Agent hat ohne weitere Hinweise:

- Los L26206 zurückverfolgt → SR-2, nicht in Ordnung,
- das parallele Los L36206 von SR-1 geprüft → in Ordnung, **gleiche Drahtcharge** → Draht als Ursache ausgeschlossen,
- die SPC-Daten von SR-2 abgerufen → nicht stabil seit 29.10.,
- weitere fehlerhafte Lose gefunden und **selbstständig** zurückverfolgt,
- in den Dokumenten erkannt, dass eine frühere Maßnahme **nicht auf SR-2 übertragen** wurde,
- einen vorläufigen 8D-Bericht (D1–D8) geschrieben – Ursache als „not yet proven“, Maßnahmen als „proposed“.

![Tool-Aufrufe](screenshots/11_chat_8d_tool_aufrufe.png)

![8D-Bericht, Ende](screenshots/12_chat_8d_bericht.png)

Vollständige Antwort: [`copilot-studio/beispiel_8d_L26206_englisch.md`](copilot-studio/beispiel_8d_L26206_englisch.md)

---

## 4. Regelkarte im Chat

**Frage:** *Zeig mir die Regelkarte für das a-Maß an SR-2.* – Das Bild erscheint direkt im Chat.

![Regelkarte im Chat](screenshots/13_chat_regelkarte.png)

---

## 5. E-Mail über Outlook

Die Outlook-Aktion `Send an email (V2)` ist als Tool eingebunden und nutzt das Konto des angemeldeten Nutzers.

![Outlook-Tool](screenshots/14_outlook_tool.png)

Vor dem Versand nennt der Agent Empfänger, Betreff und Inhalt und fragt nach:

![Rückfrage vor dem Versand](screenshots/15_chat_email_rueckfrage.png)

Erst nach „Ja“ wird gesendet:

![E-Mail gesendet](screenshots/16_chat_email_gesendet.png)

Die E-Mail in Outlook – mit Regelkarte, Kurzbefund und Link:

![E-Mail in Outlook](screenshots/17_outlook_email_mit_regelkarte.png)

---

## Wichtige Regeln des Agenten

- Zahlen kommen nur aus der API, nie geschätzt.
- Bei einer Losnummer wird die Maschine immer über die Laufkarte bestimmt, nie geraten.
- Cpk wird nie allein bewertet, wenn der Prozess nicht stabil ist.
- E-Mails nur an eine Adresse, die der Nutzer im Chat nennt, und erst nach Bestätigung.

Vollständige Anweisungen: [`copilot-studio/agent_anweisungen.md`](copilot-studio/agent_anweisungen.md)

---

## Projektstruktur

```
copilot-studio/   Anweisungen des Agenten und vollständige Beispielantwort
screenshots/      Screenshots aus Copilot Studio und Outlook
api/              SPC-API (Python, FastAPI): Statistik, Los-Rückverfolgung, Regelkarte, signierte Links
data/             fiktive Wissensdateien, Messdaten und Laufkarten
Dockerfile        Container für Azure Container Apps
```

## Tech-Stack

Microsoft Copilot Studio (Agent, Knowledge, Agent-Workflows, Office 365 Outlook) · Python · FastAPI · Docker · Azure Container Apps

## Autor

**Amin Ghasemi** – M.Sc. System Engineering (Ostfalia), B.Sc. Maschinenbau · [github.com/amin-ghasemi-de](https://github.com/amin-ghasemi-de)
