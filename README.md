# 8D Root-Cause Copilot

**KI-Assistent für die Fehleranalyse in der Fertigung – gebaut mit Langdock (Agent + Workflow) und einer eigenen SPC-API (FastAPI auf Azure Container Apps).**

> ⚠️ **Alle Daten sind fiktiv.** Das Unternehmen „Velden Komponenten GmbH“, das Teil „Konsole K-300“, alle Maschinen, Messwerte, FMEA-Zeilen und 8D-Berichte wurden für dieses Projekt erfunden. Es besteht kein Bezug zu realen Firmen oder Daten.

---

## Worum geht es?

Wenn in der Fertigung eine Reklamation eingeht, verbringt ein Qualitätsingenieur oft Stunden damit, FMEA, alte 8D-Berichte, Arbeitsanweisungen und SPC-Daten zusammenzusuchen, bevor die eigentliche Ursachenanalyse beginnt.

Der **8D Root-Cause Copilot** übernimmt diese Vorarbeit:

1. Er ordnet die Fehlermeldung einer **FMEA-Zeile** zu und bewertet die **Dringlichkeit** nach einem festen Leitfaden.
2. Er verfolgt eine genannte **Losnummer** über die Laufkarte zurück (Maschine, Schicht, Drahtcharge, Gasflasche).
3. Er ruft über einen Workflow eine **eigene SPC-API** auf und bekommt echte Kennzahlen: Regelkarte, Regelverletzungen, Trend, **Cpk/Ppk**, Werte außerhalb der Toleranz.
4. Er durchsucht **frühere 8D-Berichte** und prüft gezielt, ob eine Maßnahme nur an einer Maschine umgesetzt wurde (**Lessons Learned**).
5. Er stellt **Ursachenhypothesen nach Ishikawa (6M)** auf und trennt Fehlerursache und Schlupfursache.
6. Er erstellt einen **8D-Entwurf (D1–D4)** und Vorschläge für D5–D7 – ausdrücklich als Entwurf zur Prüfung durch einen Menschen.

---

## Demo

**Hauptszenario:** Ein Kunde meldet zu dünne Kehlnähte an 12 von 500 Konsolen, gefertigt auf Schweißroboter SR-2.

Der Copilot findet ohne Hinweis die eigentliche Systemursache:

- Die SPC-Daten zeigen an **SR-2** seit Ende Oktober einen fallenden Trend des a-Maßes, 33 Regelverletzungen und **Ppk 0,55**.
- Im Bericht **8D-2026-002** wurde derselbe Fehler an **SR-1** durch ein festes Wechselintervall der Kontaktdüse behoben – **aber nur an SR-1**.
- Die Arbeitsanweisung schreibt für SR-2 weiterhin „Wechsel nach Bedarf“ vor.
- Die Vergleichsabfrage zeigt: **SR-1 ist stabil (Cpk 2,32)**, SR-2 nicht.

→ Ergebnis: *Die Lessons Learned aus 8D-2026-002 wurden nicht auf SR-2 übertragen.* Der Copilot markiert die Hypothese trotzdem als „zu prüfen“, weil die Düse an SR-2 noch nicht vermessen wurde.

| Datei | Inhalt |
|---|---|
| [`docs/Beispiel_T01_Bindefehler_SR-2.md`](docs/Beispiel_T01_Bindefehler_SR-2.md) | Vollständige Ausgabe des Hauptszenarios inkl. Vergleich SR-1/SR-2 |
| [`docs/Beispiel_T09_Englisch.md`](docs/Beispiel_T09_Englisch.md) | Englische Kundenreklamation, vollständige Antwort auf Englisch |
| `docs/screenshots/` | Screenshots aus Langdock |
| 🎬 Video | *folgt* |

**Die Regelkarten aus der API zeigen das Muster auf einen Blick:**

![Regelkarte SR-2](docs/regelkarte_A_MASS_SR-2.png)
![Regelkarte SR-1](docs/regelkarte_A_MASS_SR-1.png)

![Eingabe und kritische Einstufung](docs/screenshots/01_T01_eingabe_kritisch.jpg)

---

## Architektur

```mermaid
flowchart LR
    U[Qualitätsingenieur] -->|Fehlermeldung| A[Langdock Agent<br/>8D Root-Cause Copilot]
    K[(Wissen<br/>FMEA, 8D-Berichte,<br/>Arbeitsanweisungen, Leitfaden)] --> A
    A -->|Aktion nach Bestätigung| F2
    A -->|Aktion nach Bestätigung| F
    subgraph W2[Workflow Los-Rückverfolgung]
        F2[Form Trigger<br/>los] --> H2[HTTP Request<br/>POST /los] --> O2[Output]
    end
    subgraph W[Workflow SPC-Abfrage]
        F[Form Trigger<br/>merkmal, maschine, von, bis] --> H[HTTP Request<br/>POST /spc] --> O[Output]
    end
    H2 -->|HTTPS + X-API-Key| API[SPC-API<br/>FastAPI auf Azure Container Apps]
    H -->|HTTPS + X-API-Key| API
    API --> D[(Messdaten 2.360 Werte<br/>Laufkarten 236 Lose)]
    O2 -->|Laufkarte| A
    O -->|Kennzahlen| A
    A -->|8D-Entwurf D1-D4| U
```

| Baustein | Technik | Aufgabe |
|---|---|---|
| Agent | Langdock Agent mit Wissensdateien | Einordnung, Lessons Learned, 6M, 8D-Entwurf |
| Workflows | 2 Langdock-Workflows (Form → HTTP Request → Output) | Brücke zwischen Agent und eigener API: SPC-Abfrage und Los-Rückverfolgung |
| SPC-API | Python, FastAPI, matplotlib, Docker, Azure Container Apps | X̄/R-Karte, Eingriffsregeln, Cpk/Ppk, Trend, Regelkarte als Bild, Los-Rückverfolgung |
| Daten | CSV / Markdown, per Skript erzeugt | Fiktive FMEA, 7 8D-Berichte, 2 Arbeitsanweisungen, Messdaten, Laufkarten |

---

## Die SPC-API

| Endpunkt | Zweck |
|---|---|
| `POST /spc` | SPC-Auswertung für ein Merkmal an einer Maschine in einem Zeitraum |
| `GET /spc/chart` | dieselbe Auswertung als Regelkarte (PNG), Regelverletzungen rot markiert |
| `POST /los` | Los-Rückverfolgung: Laufkarte und SPC-Stichprobe des Loses |
| `GET /health`, `GET /merkmale` | Status, Merkmale und Spezifikationen |

Beispiel `POST /spc`:

```json
{ "merkmal": "A_MASS", "maschine": "SR-2", "von": "2026-10-26", "bis": "2026-11-23" }
```

Was die API berechnet:

- **X̄/R-Karte** mit Untergruppen n = 5 (eine Untergruppe je Schicht). Eingriffsgrenzen aus einem stabilen Referenzzeitraum (erste 40 Untergruppen).
- **Eingriffsregeln:** R1 Punkt außerhalb der Eingriffsgrenzen (X̄ und R), R2 sieben Punkte in Folge auf einer Seite der Mittellinie, R3 sechs Punkte in Folge stetig steigend oder fallend.
- **Cpk** aus der Streuung innerhalb der Untergruppen (R̄/d₂) und **Ppk** aus der Gesamtstreuung. Ist der Prozess nicht stabil, bewertet die API nach Ppk, weil Cpk dann allein nicht aussagekräftig ist.
- **Trend** (Steigung und Mittelwert erste/zweite Hälfte) und **Werte außerhalb der Toleranz**.

Merkmale: `A_MASS` (Kehlnahtdicke, SR-1/SR-2), `DREHMOMENT` (MS-1), `BOHRUNG_D` (BZ-1).

**Fertigungsmodell für die Rückverfolgung:** Je Schicht laufen zwei Schweißlinien mit eigenem Los – Linie 1 (SR-1) `L36nnn`, Linie 2 (SR-2) `L26nnn`, mit derselben laufenden Nummer. Die Drahtcharge ist für beide Linien gleich, die Gasflasche je Roboter. Beispiel `POST /los` mit `{"los": "L26206"}` liefert: 19.11.2026, Spätschicht, SR-2, Stichprobe a-Maß **niO** (2,66 mm). Das parallele Los `L36206` von SR-1 mit derselben Drahtcharge ist **iO** – ein Material-Einfluss ist damit unwahrscheinlich.

Absicherung: Jeder Aufruf außer `/health` braucht den Header `X-API-Key`. In Langdock liegt der Schlüssel in einer Umgebungsvariable des Workflows, nicht im Klartext.

---

## Evaluation

Zehn Testmeldungen mit vorher festgelegtem Soll-Ergebnis liegen in [`data/testfaelle/Fehlermeldungen_Test.md`](data/testfaelle/Fehlermeldungen_Test.md). Sie sind bewusst **nicht** Teil des Agentenwissens. Alle Kennzahlen in den Antworten wurden gegen die API-Logik nachgerechnet.

| Test | Prüft | Ergebnis |
|---|---|---|
| T01 Bindefehler SR-2 | Kritisch, SPC-Drift, Lessons-Learned-Lücke erkennen | ✅ alle Kennzahlen korrekt, Systemursache gefunden |
| T01 + Vergleich SR-1 | Zweite Abfrage, Ausschluss der stabilen Maschine | ✅ |
| T04 Kratzer | Dringlichkeit „normal“, keine unnötige SPC-Abfrage | ✅ nach Korrektur der Anweisung (siehe unten) |
| T05 Bohrung | Stabil, aber nur „bedingt fähig“ (Cpk 1,14); Wiederholfehler | ✅ |
| T08 „Teil kaputt“ | Nicht raten, nur gezielte Rückfragen | ✅ |
| T09 Englisch | Antwortsprache, Los-Zuordnung | ✅ nach Korrektur der Anweisung und Ergänzung der Los-Rückverfolgung |

**Was die Tests verbessert haben:**

- *Zu strenge Vollständigkeitsprüfung:* Bei fehlender Losnummer brach der Agent ab. → Abbruch nur noch, wenn Teil oder Fehlerbild unklar sind; fehlende Details landen unter „Offene Fragen“.
- *Falsche Hochstufung:* Der Agent nutzte die Schlupf-Zeile F-18 (B = 8), um einen Kratzer (B = 4) auf „hoch“ zu setzen. → Regel: Maßgeblich ist der B-Wert der Fehlerart selbst.
- *Sprache:* Eine englische Meldung wurde auf Deutsch beantwortet. → Sprachregel an den Anfang der Anweisung gestellt.
- *Fehlende Rückverfolgung:* Aus einer Losnummer ließ sich die Maschine nicht bestimmen. → Laufkarten-Daten und Endpunkt `POST /los` ergänzt, zweiter Workflow im Agenten.

---

## Design-Entscheidungen

- **Der Agent schätzt keine Zahlen.** Alle Kennzahlen kommen aus der API; die Anweisung verbietet Schätzungen ausdrücklich.
- **„Bestätigt“ nur mit Beleg.** Hypothesen bleiben „zu prüfen“, bis SPC-Daten oder ein 8D-Bericht sie stützen.
- **Mensch entscheidet.** Jeder Workflow-Aufruf wird im Chat bestätigt, D5–D7 sind als Vorschlag markiert.
- **Eigene API statt Tabelle im Prompt.** Statistik gehört in Code, der testbar ist (`api/test_spc.py`), nicht in ein Sprachmodell.

## Grenzen

- Fiktive Daten mit einem bewusst eingebauten Fehlermuster – kein Nachweis unter realen Bedingungen.
- Messdaten enden am 20.11.2026; der Agent weist darauf hin, wenn der angefragte Zeitraum darüber hinausgeht.
- Langdock-Testversion; der Workflow-Aufruf aus dem Agenten erfordert jeweils eine Bestätigung im Chat.

---

## Nachbauen

### 1. SPC-API lokal

```bash
cd api
pip install -r requirements.txt
uvicorn main:app --reload        # Swagger: http://127.0.0.1:8000/docs
pytest                           # 8 Tests
```

### 2. Deployment auf Azure Container Apps

Mit einem *Azure for Students*-Abo sind Cloud-Builds (ACR Tasks) gesperrt. Deshalb wird das Image lokal gebaut und gepusht:

```bash
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.OperationalInsights
az provider register --namespace Microsoft.ContainerRegistry --wait

az group create --name rg-8d-copilot --location germanywestcentral
az acr create --name <registry> --resource-group rg-8d-copilot --sku Basic --admin-enabled true
az acr login --name <registry>

docker build -t <registry>.azurecr.io/spc-api-8d:v1 .
docker push <registry>.azurecr.io/spc-api-8d:v1

az containerapp env create --name spc-api-8d-env --resource-group rg-8d-copilot --location germanywestcentral
az containerapp create --name spc-api-8d --resource-group rg-8d-copilot \
  --environment spc-api-8d-env \
  --image <registry>.azurecr.io/spc-api-8d:v1 \
  --registry-server <registry>.azurecr.io \
  --registry-username <registry> --registry-password <acr-passwort> \
  --ingress external --target-port 8000 \
  --env-vars SPC_API_KEY=<eigener-geheimer-key>
```

Neue Version ausrollen (z. B. nach Datenänderung):

```bash
docker build -t <registry>.azurecr.io/spc-api-8d:v2 .
docker push <registry>.azurecr.io/spc-api-8d:v2
az containerapp update --name spc-api-8d --resource-group rg-8d-copilot --image <registry>.azurecr.io/spc-api-8d:v2
```

> Hinweis: `az containerapp up` scheitert in diesem Setup, weil es eine System-Managed-Identity anlegt, die in „Express“-Umgebungen nicht unterstützt wird. `az containerapp create` mit Registry-Zugangsdaten funktioniert.

### 3. Langdock

**Workflow `SPC-Abfrage`**

| Knoten | Einstellung |
|---|---|
| Form Trigger | Felder `merkmal` (Select: A_MASS, DREHMOMENT, BOHRUNG_D), `maschine` (Select: SR-1, SR-2, MS-1, BZ-1), `von`, `bis` (Text, JJJJ-MM-TT) – alle Pflicht, jeweils mit Beschreibung |
| HTTP Request | `POST https://<app>.azurecontainerapps.io/spc`, Header `Content-Type: application/json` und `X-API-Key: {{$env.SPC_API_KEY}}` |
| Output | gibt `{{hTTPRequest.output}}` zurück |

Body des HTTP Request:

```json
{
  "merkmal": "{{sPCAbfrage.output.merkmal}}",
  "maschine": "{{sPCAbfrage.output.maschine}}",
  "von": "{{sPCAbfrage.output.von}}",
  "bis": "{{sPCAbfrage.output.bis}}"
}
```

> Der Variablenname eines Knotens wird aus seinem Anzeigenamen abgeleitet (hier „SPC-Abfrage“ → `sPCAbfrage`). Bei einem anderen Namen ändert sich die Referenz.

**Workflow `Los-Rückverfolgung`**

| Knoten | Einstellung |
|---|---|
| Form Trigger | Feld `los` (Text, Pflicht, Beschreibung „Losnummer, z. B. L26206“) |
| HTTP Request | `POST https://<app>.azurecontainerapps.io/los`, gleiche Header, Body `{"los": "{{<trigger-slug>.output.los}}"}` |
| Output | gibt die Antwort des HTTP Request zurück |

**Agent `8D Root-Cause Copilot`**

- Anweisungen aus [`langdock/agent_anweisungen.md`](langdock/agent_anweisungen.md)
- Wissen: alle Dateien aus `data/knowledge/`
- Unter *Workflows* die Workflows `SPC-Abfrage` und `Los-Rückverfolgung` hinzufügen (müssen deployt und aktiv sein)

---

## Projektstruktur

```
api/                  FastAPI-Service: main.py, spc.py (Statistik), laufkarte.py (Rückverfolgung), chart.py (Regelkarte), test_spc.py
data/knowledge/       Agentenwissen: FMEA, 7 8D-Berichte, 2 Arbeitsanweisungen, Leitfaden
data/messdaten/       Messdaten und Laufkarten (CSV), Generator-Skript gen_messdaten.py
data/testfaelle/      10 Testmeldungen mit Soll-Ergebnis (nicht ins Agentenwissen laden)
langdock/             Agent-Anweisungen
docs/                 Beispielausgaben, Regelkarten und Screenshots
Dockerfile
```

Daten neu erzeugen: `python data/messdaten/gen_messdaten.py data/messdaten/messdaten_k300.csv data/messdaten/laufkarten_k300.csv`

## Tech-Stack

Langdock (Agent, Workflows, Wissensdateien) · Python · FastAPI · Pydantic · matplotlib · Docker · Azure Container Apps · Azure Container Registry · pytest

## Autor

**Amin Ghasemi** – M.Sc. System Engineering (Ostfalia), B.Sc. Maschinenbau · [github.com/amin-ghasemi-de](https://github.com/amin-ghasemi-de)
