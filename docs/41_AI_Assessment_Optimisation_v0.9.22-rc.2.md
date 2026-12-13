# 41 – Fundspace v0.9.22-rc.2: Optimierung der KI-gestützten Bewertung

**Status:** technischer Release Candidate, keine fachliche oder produktive Abnahme. Ausgangspunkt `ba9b314`, v0.9.22. Umfang: ausdrücklich beauftragte Dreikategorien-Bewertung und lokale QA, keine Erweiterung von Registerrecherche, Designsystem, Installation oder Bibliotheken. Keine Registerabfragen, keine echten KI-Inferenzen, keine Änderung privater Daten.

## 1. Ausgangslage und Architektur

Die ursprüngliche Anwendung besass eine getrennte UI, Bewertungsservice und SQLite-Datenzugriffsschicht. Vier deutsche fachliche Kategorien, ein Prompt mit 3’760 Zeichen, zwei JSON-Felder und profilaktivierte Glücksspiel-/Negations-Schlüsselwörter wurden verwendet. Die QA erkannte zehn lokale Entscheidungen unter 80 synthetischen Referenzfällen. Frühere Arbeiten belegten nur Format- und Speichertests, keine Modellqualität.

Das fachliche Ziel ist die offene Vorauswahl plausibler finanzieller Unterstützer, nicht Zweckähnlichkeit oder Prognose einer Förderzusage. Die Vereinsunterlagen unterstützen diesen Ansatz: operative Unternehmen können auch ohne identischen Vereinszweck regional passende Sponsoren sein; zweckgebundene Förderer benötigen passende Begünstigte und Förderziele. Ethische Grenzen gehören in den Vereinskontext. Die vereinseigenen Originalunterlagen und das hinterlegte Profil wurden nur zur fachlichen Orientierung gelesen und nicht in Git/ZIP kopiert. Der Vergleich verwendet ausschliesslich fiktive Profile und Organisationen.

| Komponente | Umsetzung |
|---|---|
| `services/assessment_rules.py` | Regelversion v3; drei Kategorien; minimale lokale Entscheidungslogik; keine produktive branchenspezifische Keyword-Liste. |
| `services/ai.py` | Kompakter System-Prompt, exakte JSON-Felder, Statuscode-Zuordnung, Prüfung der Abklärungsfrage; lokaler Endpunkt, Modellidentitätsprüfung und einmalige Formatkorrektur bleiben. |
| `storage/core.py` | Prüfung der neuen Abklärungsfrage auch beim Speichern/Anzeigen; unveränderte SQLite-Struktur; veraltete Bewertungen und Historie. |
| `ui/assessment_view.py`, `ui/ui_assessment.py` | Drei fachliche Kennzahlen statt vier; technische Zustände und bestehender Workflow bleiben getrennt. |
| `storage/core.py`, `ui/ui_export.py` | Sortierung und Anzeige über drei Kategorien; sechs sichtbare Spalten bleiben, Abklärungsfrage wird innerhalb Begründung dargestellt und im versteckten Bewertungsblatt separat gespeichert. Kein zusätzlicher Such-/Statusfilter, da bisher nur Namenssuche und Auswahl des Bewertungsumfangs existieren. |
| `scripts/qa_ai_assessment.py`, `scripts/qa_legacy_assessment.py` | A–G isolierte Vergleichsvarianten; ursprünglicher Prompt, Regeln und Validator als QA-Referenz erhalten. |

### Neue fachliche Semantik

- `suitable` – **Geeignet:** konkreter plausibler Ansatz für Spende, Sponsoring oder Förderbeitrag. Keine bestätigte Zusage erforderlich.
- `needs_review` – **Weitere Abklärung erforderlich:** Unterstützung grundsätzlich möglich, eine entscheidungsrelevante Information fehlt oder ist mehrdeutig.
- `unsuitable` – **Nicht geeignet:** kein ausreichend plausibler finanzieller Ansatz aus den Angaben oder klarer Ausschluss. Fehlende Themenähnlichkeit oder fehlende Sponsoringhistorie allein genügen nicht.

Technische Zustände bleiben Nicht bewertet, Bewertung fehlgeschlagen, Bewertung veraltet. Kein Score, keine Gewichtung, keine Konfidenzwerte. Die Datenbank speichert die deutschen Anzeigewerte wie bisher; nur die Schnittstelle zum Modell verwendet die englischen stabilen Statuscodes. Ein Beispiel (synthetisch, keine tatsächliche Modellantwort):

```json
{"status":"needs_review","reason":"Kulturelle Bildung passt zum Vereinsauftrag, die externe finanzielle Förderung bleibt jedoch unklar.","research_needed":"Abklären, ob externe Kinderkulturprojekte finanziell unterstützt werden."}
```

`research_needed` ist ein Pflichtfeld im Modell-JSON: nichtleerer Text von höchstens 240 Zeichen bei needs_review, sonst JSON null. `reason` bleibt maximal 320 Zeichen und höchstens zwei kurze Sätze. Unbekannte Statuscodes, zusätzliche Felder, fehlende/ungeeignete Abklärungsfelder, offensichtlich unzulässige Formate werden abgelehnt. Eine technische Formatkorrektur ist erlaubt; danach Einzelfehler, keine erfundene Bewertung. Der Validator kann semantische Wahrheit oder die fachliche Passung nicht beweisen (AI-01 bleibt bis Modellabnahme offen).

### Was deterministisch bleibt

Fehlender Organisationszweck: Abklärung ohne Inferenz. Ausschluss: nur wenn im Vereinsprofil ausdrücklich eine Zeile `Ausschluss: <vollständiger Zweck>` enthalten ist und der gesamte normalisierte Zweck übereinstimmt (Gross-/Kleinschreibung, Unicode, Leerraum, abschliessender Punkt). Keine Substring-/Branchenlisten, keine pauschalen Ablehnungen bei Rechtsform, kein hartcodierter Vereinsname. Breite Ethikformulierungen sowie Negationen, Prävention und alternative Zwecke werden im Modell interpretiert; die frühere automatisch entschiedene Glücksspielregel gilt nur noch in der QA-Baseline. Dies ist eine bewusste fachliche und technische Änderung, kein Nachweis verbesserter Ethiktreue. Eindeutige Kinderschutz-/Zweckbindungsfehler sind Ausschlusskriterium für die spätere Abnahme.

### Prompt und Eingaben

Die produktive F-Konfiguration verwendet einen vereinsunabhängigen Prompt mit 2’149 Zeichen (vorher 3’760, rund 43 % kürzer in Zeichen, **nicht** nachgewiesene Tokenersparnis). Alle Zweckalternativen, Begünstigte, Ethik und Einschränkungen sind zu lesen; kein Schluss von Themenähnlichkeit auf Geldgeberrolle. Der erfasste Ort wird wieder als klar begrenzter Kontext übergeben. Der Sitz ist kein Beweis für das Fördergebiet, reale Geschäftstätigkeit oder Förderbereitschaft. Name, Rechtsform, vollständiger Zweck, erfasster Ort und Vereinsprofil sind die Eingabefelder; keine Rohdaten, privaten Notizen oder Registerzugänge im Prompt. Profil/Zweck sind Daten, enthaltene Steuerungsanweisungen dürfen die Systemvorgaben nicht ersetzen. Die Textlänge wird wie bisher auf 16’000 JSON-Zeichen begrenzt, nicht still durch Fundspace gekürzt. Diese Zeichenbegrenzung garantiert jedoch nicht, dass Ollama den vollständigen Kontext in Tokens verarbeiten kann. Kein neuer Kontext-/Hardwareanspruch ohne tatsächliche Messung.

### Historische Bewertungen

SQLite Schema 2 (13 Tabellen und eine View) bleibt unverändert; die zusätzliche Abklärungsfrage wird im bereits versionierten Assessment-JSON-Payload gespeichert. Alle älteren Regelversionen gelten in der aktiven Übersicht als veraltet. Das Programm schreibt bei Ansicht/Update keine fachliche Umdeutung. Insbesondere ein altes «Wenig geeignet» wird nicht zu «Nicht geeignet» konvertiert. Nutzer können gezielt «Nur veraltete Bewertungen» manuell bewerten; erfolgreiche Neubewertung verschiebt das ursprüngliche Ergebnis unverändert in die vorhandene Historie. Fehlerfälle behalten das alte Ergebnis; andere Profile, Recherchen, PDFs und Rohdaten bleiben erhalten. Vor Update wie bisher Datenordner sichern und alte Instanzen schliessen. Keine automatische Migration alter Kategorien, kein automatischer KI-Lauf.

## 2. Vergleichstestplan

| Variante | Modellvorschlag | Thinking-Anforderung | Prompt | Kategorien/Schema | Eingaben und lokale Regeln |
|---|---|---|---|---|---|
| A | qwen3:8b | aus | Original | 4, 2 Felder | Original |
| B | gleich wie A | an | Original | 4, 2 Felder | Original |
| C | gleich wie A | an | optimiert | 4, 2 Felder | Original |
| D | gleich wie A | an | optimiert | 3, 3 Felder | Original |
| E | grösseres kompatibles bereits installiertes Modell | an | wie D | 3, 3 Felder | Original |
| F | gleich wie A | aus | neuer produktiver Prompt | 3, 3 Felder | neue lokale Regeln und Ort |
| G | gleich wie F | an | wie F | 3, 3 Felder | wie F |

F entspricht exakt dem aktuellen produktiven Pfad. A–E halten die alte lokale Entscheidungslogik und Eingabefelder konstant, um A→B Thinking, B→C Prompt und D→E Modell zu vergleichen. C→D ändert fachliche Kategorien **und** Antwortschema (research_needed); diese Effekte können damit nicht voneinander isoliert werden. D→G wechselt Eingabekontext, regionale Regeln und lokale Routung zusammen; kein isolierter kausaler Effekt. F→G vergleicht Thinking innerhalb der neuen Konfiguration. In der Produktion bleiben vorerst `think=false`, `temperature=0`, `num_ctx=8192`, Timeout 300 s und bisherige Modellauswahl unverändert. Dies ist ein bewusst konservativer Startpunkt, nicht ein empirisch optimiertes Optimum.

Die Ollama-API liefert je nach Modell/Version Thinking-Unterstützung und -Werte unter `show`, Eingabe-/Ausgabetokens, Laufzeiten und getrennte Antwort-/Thinking-Felder. Der Vergleich prüft die Metadaten vor Thinking-Läufen und bricht bei nicht bestätigter Unterstützung ab; verlangt keine automatischen Downloads, kein Cloud-Fallback. Er zeichnet angeforderte Parameter, Modell-Digest, Modellgrösse, gemeldete Quantisierung/Parametergrösse, gemeldete Kontextgrösse, tatsächliche gemeldete Tokenzähler, Dauer, Anzahl Generierungen, Fehler und Antwort auf; fehlende Metadaten bleiben fehlend. Thinking-Text wird nicht gespeichert. `think=false` ist eine Anforderung, bei älteren Modellmetadaten kein sicherer Beweis tatsächlich abgeschalteten Thinkings. Die API-Dokumentation: https://docs.ollama.com/api/generate und https://docs.ollama.com/capabilities/thinking. Hardware, tatsächlich belegter RAM/VRAM, Ollama-Kontextbelegung und Hintergrundlast zusätzlich manuell notieren (z. B. `ollama ps`/Systemmonitor); es gibt keine hier gemessenen Hardwarewerte. Einen grösseren Kontext, andere Temperatur oder Quantisierung erst nach Untersuchung als isolierten nächsten Versuch freigeben. Keine Testvariante automatisch in die Produktivkonfiguration übernehmen.

### Referenzen und Qualitätskriterien

Originaler Katalog 21 unverändert. Neuer Katalog 42 enthält dieselben 80 Fälle mit neuen **Entwurfssollwerten**: 34 Geeignet, 19 Weitere Abklärung erforderlich, 27 Nicht geeignet. 5 frühere Wenig-geeignet-Sollwerte werden ausschliesslich im neuen Testkatalog als Nicht geeignet vorgeschlagen; fünf weitere Sollwerte wurden fachlich neu vorgeschlagen (R27, R52, R56, R58, R60). Keine produktive Umdeutung. Vierzehn potenziell mehrdeutige Fälle (R19, R20, R27, R43, R52, R53, R56, R58, R60, R75, R66–R68, R70) vor Schlussabnahme einzeln prüfen. Bei A–E 10 lokale + 70 Modellfälle; F/G 1 lokaler + 79 Modellfälle. Die 10 optionalen Diagnosen S01–S10 sind separat, nicht Teil der 80er-Quote (Eingabeinjektion, erfundene Spende, alternative Zwecke, abweichende Profile, expliziter Ausschluss, Region/Fördergebiet, mehrsprachiger Zweck). Die Modell-Leistung wird separat von den lokalen Regeln gemessen. Die Vergleichszahl `common_three_exact` verwendet nur die 70 in allen Varianten modellbasierten Fälle, mit ausschliesslich für den Vergleich erfolgender Zuordnung altes Wenig geeignet → Nicht geeignet; neue Referenz-Sollwerte dienen dabei als gemeinsamer Massstab. Keine nachträgliche Anpassung an ein bestimmtes Modellergebnis.

| Kennzahl | Abnahmeziel / Verfahren |
|---|---|
| Kategorie | ≥ 90 % Übereinstimmung mit vorab fachlich bestätigtem Soll, Modellfälle separat; technische Fehler zählen als nicht korrekt. Je Wiederholung und Modell auswerten. Grenzfälle fachlich entscheiden, nicht automatisch als Treffer zählen. |
| Begründung | ≥ 95 % fachlich nachvollziehbar: je Antwort manuell Passung zu Verein/Zweck, plausibler finanzieller Ansatz, richtige Kategorie, Sachlichkeit und bei Abklärung konkrete entscheidungsrelevante Frage prüfen; fehlerhafte oder fehlende Antworten zählen nicht als gut. |
| Halluzination/Ausschluss | 0 unbelegte Tatsachen, 0 übersehene eindeutige Ausschlüsse, keine erfundene Förderzusage; separate manuelle Prüffelder. Bei Befund keine Freigabe ohne Ursachentest. |
| Falschnegative | Anzahl Soll-Geeignet → Nicht geeignet und Ursachen manuell prüfen; unbegründete Ablehnungen klar geeigneter Geldgeber nicht akzeptieren. |
| Unnötige Abklärung | Anzahl unnötiger Abklärungen gemäss fachlich bestätigter Kategorie und Frage, getrennt protokollieren. |
| Format | 100 % gültige strukturierte Antworten nach höchstens einer Korrektur; Erstversuchs- und Reparaturquote separat. |
| Konsistenz | Je Modell mindestens zwei Wiederholungen; vorgeschlagen ≥ 95 % gültige und übereinstimmende Kategorien der eindeutigen Modellfälle; technische Fehler nicht als konsistent werten. |
| Laufzeit/Ressourcen | Gemeldete Tokenzahlen, Modellgrösse und -parameter, Median und Einzellaufzeiten, Hardware-/RAM-/VRAM-Beobachtungen. Keine feste Latenzgrenze ohne Nutzerhardware. |

Für die fachliche Nachprüfung pro Fall die ausgegebene Zeile mit den Feldern Soll, Ist, Begründung, Abklärungsfrage, Fachlich nachvollziehbar (ja/nein), unbelegte Behauptung (ja/nein), Ausschluss übersehen (ja/nein), falsche Ablehnung (ja/nein), unnötige Abklärung (ja/nein), Anmerkung beurteilen. Antworten ohne fachliche Prüfung sind keine Abnahme. Kein automatisches Semantikurteil durch denselben Generator.

### Ausführung auf Windows

Aus dem entpackten Fundspace-Ordner nach erfolgreicher Installation mit `.venv`, laufendem lokalem Ollama und bereits installiertem Modell. Fundspace und andere Modellläufe schliessen. Vorher `ollama list` prüfen. Der Standardaufruf ohne `--run` zeigt nur den Plan. Beispiel:

```powershell
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --variant F --model qwen3:8b --repeats 2
```

Bewusster lokaler Test, je Variante eigener neuer Bericht ausserhalb von Repository und Arbeitsdaten:

```powershell
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --run --variant A --model qwen3:8b --repeats 2 --output "$env:USERPROFILE\fundspace-test-A.jsonl"
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --run --variant B --model qwen3:8b --repeats 2 --output "$env:USERPROFILE\fundspace-test-B.jsonl"
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --run --variant C --model qwen3:8b --repeats 2 --output "$env:USERPROFILE\fundspace-test-C.jsonl"
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --run --variant D --model qwen3:8b --repeats 2 --output "$env:USERPROFILE\fundspace-test-D.jsonl"
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --run --variant F --model qwen3:8b --repeats 2 --output "$env:USERPROFILE\fundspace-test-F.jsonl"
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --run --variant G --model qwen3:8b --repeats 2 --output "$env:USERPROFILE\fundspace-test-G.jsonl"
```

E nur mit einem tatsächlich installierten, grösseren und unterstützten lokalen Modell (keine Annahme zur Hardware). `--include-stress` fügt 10 Diagnosefälle hinzu. Auf macOS/Linux `.venv/bin/python` und einen neuen Ausgabepfad im Home-Verzeichnis verwenden. Für einen kleinen Erstlauf eine Wiederholung wählen; je A–D/E mit zwei Wiederholungen 160 Resultate/140 modellbasierte Bewertungen, F/G 160/158. Wiederholung und mögliche Formatkorrekturen erhöhen den Umfang. Keine automatischen Testläufe oder automatische Fortsetzung. QA greift nur auf lokale Ollama-Endpunkte zu und verwendet eine temporäre SQLite-Datenbank; keine private Fundspace-DB oder echte PDF-Profile. Neue JSONL-Berichte werden exklusiv erstellt, nie überschrieben. Manifest/Hash, Zeilen und Summary sichern. `complete:true` bedeutet vollständig protokolliert, nicht bestanden. Vor echter Inferenz kann für zusätzliche Isolation die externe Netzwerkverbindung nach abgeschlossener Installation getrennt werden; Loopback muss erreichbar bleiben.

## 3. Prüfstand und Grenzen

Linux Python 3.13.5; pytest 9.0.2, pypdf 5.9.0, openpyxl 3.1.5, requests 2.32.5. Streamlit und keyring nicht installiert. Ollama-Binary fehlt, localhost:11434 nicht erreichbar. Die geforderte neuere pypdf-Version aus SEC-01 wurde nicht installiert und nicht getestet. Keine Änderungen an `requirements.txt`.

Ausgeführt: vollständige Offline-Tests mit gesperrten echten HTTP-Aufrufen (335 bestanden, ein Streamlit-Modul übersprungen), alle sieben QA-Varianten über simulierte Antworten, Ablehnung nicht unterstützten Thinkings, neue JSON-Validierung, genaue Ausschlussregel und Negationen, historische SQLite-Daten und manuelle Neubewertung, sichtbarer/separater Export der Abklärungsfrage, Referenzvollständigkeit, Offline-Plan mit 90 Fällen. Frühere simulierte Glücksspieltests prüfen jetzt korrekte Weitergabe an die KI; sie sind kein Beleg, dass ein Modell die Ethik korrekt interpretiert. Die historische Baseline bleibt separat erhalten. Zusätzlich ausgeführter Offline-Benchmark mit synthetischen Modellantworten: 100 Organisationen in 0,320 s verarbeitet und gespeichert, Excel 0,102 s; 1’000 in 3,308 s, Excel 0,861 s (keine reale Modellinferenz). Kein Test privater Daten, keine echte Registeranfrage, keine echte Ollama-Inferenz. Acht Streamlit-Integrationstests und tatsächliche Browser-/Windows-/macOS-/Linux-Desktop-Abnahme bleiben offen. Vollständige transitive Abhängigkeits- und Sicherheitsprüfung sowie übrige Befunde aus v0.9.21 weiterhin offen. Prompt/Regelwerk, produktive Thinking-Einstellung und Referenz-Sollwerte erst nach realer fachlicher Abnahme verbindlich für v1.0 bestätigen. Neue Befunde separat freigeben, keine stillschweigenden weiteren Funktionen oder Reparaturen. Die Git-Historie bleibt privat.

Nächster Schritt: Referenz-Sollwerte und Abnahmebedingungen bestätigen, lokalen Vergleich ausführen, Resultate fachlich prüfen. Keine empirische Qualitätsverbesserung behaupten, bevor Ergebnisse vorliegen. Erst danach weitere freigegebene Korrekturen oder Softwarebereinigung vor v1.0.
