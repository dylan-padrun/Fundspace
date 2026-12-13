# Fundspace v0.9.22 – AI Assessment Quality

**Status:** Fachliche Schreibtischprüfung und Vorbereitung eines lokalen Modellvergleichs; keine fachliche Modellabnahme. Basis: Commit `e5022ee`, Anwendung v0.9.21-rc.2. Keine Änderung des Prompts, des Regelwerks `fundraising-qualitative-v2`, der produktiven Anwendung, des Schemas oder der Abhängigkeiten. Keine Registerabfragen, keine Inferenz mit echten Modellen und keine Änderung privater Arbeitsdaten.

## 1. Prüfgrundlage und fachliches Ziel

- Massgebend: `docs/archiv/18_Qualitative_Assessment_v0.9.5.md`, `docs/archiv/20_Assessment_Refinement_v0.9.7.md`, `docs/21_Reference_Catalogue_v0.9.7.md`, `docs/daten-und-sicherheit/37_Security_Code_Review_v0.9.21.md` (AI-01), `docs/daten-und-sicherheit/38_Security_Corrections_v0.9.21-rc.2.md` (SEC-03).
- Tatsächlich ausgeführter Vertrag: `src/fundspace/services/ai.py` (`SYSTEM`, `SCHEMA`, `evidence_fields`, `evaluate`, `_verified_generate`, `validate`, `run_batch`) und `assessment_rules.py` (`exclusion`, `RULE_VERSION`).
- Fachkontext: Projekt-Fundraising-Unterlagen, Sponsoring-Dossier, Leitfaden, Strategie und Vereinsprofil; insbesondere kinderbezogene Kulturvermittlung, plausible Unternehmenssponsoren auch ohne bekannte Förderhistorie, keine kinderunverträglichen Partnerschaften. Das tatsächliche Vereinsprofil enthält die bestehende Triggerformulierung der Kinderschutzregel. Keine privaten Dokumente, Namen, Registerdaten oder Kontaktdaten in den Testkatalog oder Runner übernommen. Das Testprofil ist fiktiv und entspricht dem bestehenden Referenzkatalog; es bildet nicht jedes reale Vereinsprofil ab.
- Ältere Dokumente, die numerische Geldgeberscores fordern, sind fachlich überholt. Sie werden in diesem Paket nicht geändert; Konsolidierung folgt separat im separat freizugebenden Aufräumpaket.

Die Anwendung beantwortet ausschliesslich die Frage, ob ein potenzieller Geldgeber weiterverfolgt werden sollte. Ein Registerzweck belegt keine Förderbereitschaft, kein Budget und keine Förderzusage. Standortnähe ist bereits in der Recherche berücksichtigt. Vier fachliche Kategorien, drei separate technische Zustände und maximal zwei kurze Sätze bleiben unverändert.

## 2. Prüfung des tatsächlichen Prompts und der technischen Logik

| Thema | Befund im aktuellen Code | Einschätzung |
|---|---|---|
| Offene Vorauswahl | Prompt fragt nach Weiterverfolgung statt Zusage | Beibehalten |
| Operative Unternehmen | Plausibler Ansatz genügt, keine Förderhistorie nötig | Beibehalten; B2B-Grenzfälle präzisieren erst nach fachlicher Abnahme |
| Zweckgebundene Geldgeber | Gesamter Zweck und Alternativen; ausdrückliche Beschränkung zuerst | Beibehalten; R27/R53 besonders prüfen |
| Vereine/Genossenschaften | Finanzielle Unterstützung statt bloss Zusammenarbeit | Beibehalten; Abgrenzung Eigenbetrieb vs externe Förderung prüfen |
| Ort | Eingabefelder name, form, purpose; kein town; nur ausdrückliche Fördergebietsgrenzen relevant | Beibehalten |
| Ethik | Lokale Kinderschutzregel nur bei bestimmtem Profiltext; zusätzliche Ausschluss:-Zeilen; Mehrdeutigkeit konservativ | Beibehalten; Negationen und andere Profile gezielt prüfen |
| Fehlender Zweck | Lokale Abklärung, keine Inferenz | Beibehalten |
| Format | JSON mit genau status und reason, vier Kategorien; 320 Zeichen, Satzheuristik, einmalige Korrektur | Technisch sinnvoll, keine semantische Validierung |
| Unvertrauenswürdige Texte | Prompt erklärt Registerzweck und Profil zu Daten, nicht Anweisungen | Prompt-Injection-Risiko bleibt; Zusatzdiagnosen S01/S03 |
| Modellidentität | Vor und nach Inferenz Modellprüfung; Abbruch bei erkennbarem Wechsel | Beibehalten; keine kryptografische Garantie |
| Kontext | Profil und Nutzlast auf 16’000 Zeichen begrenzt, Modellkontext 8’192 Tokens | Zeichen sind keine Tokens; Modellvorlage, Kontextgrenze und mögliche Trunkierung praktisch prüfen, keine Änderung |
| Reproduzierbarkeit | Temperatur 0, think=False, num_ctx=8192, JSON-Schema, keine feste Seed-Vorgabe | Wiederholungen nötig; kein Versprechen identischer Modellantworten |

### AI-01 bleibt offen
Eine unbelegte synthetische Spendenbehauptung wurde durch die unveränderte formale `validate()`-Funktion akzeptiert; erneut im Offline-Test reproduziert. Das zeigt eine Grenze der technischen Validierung, keine reale Modellhalluzination. Eine kürzere oder schärfere Promptvariante, eine semantische Zusatzprüfung oder eine Änderung der deterministischen Regeln wird nicht ohne gesonderte Freigabe eingeführt. Insbesondere kann eine reine Schlüsselwortliste keine zuverlässige Zweck- und Ethikprüfung ersetzen.

### Fachliche Vorschläge, nicht implementiert

- R19/R20: B2B-Tätigkeit allein ist weder ein Ausschluss noch zwingend entscheidende Unklarheit. Plausiblen konkreten Ansatz von pauschalem Optimismus unterscheiden.
- R27: enger Präventionsauftrag, der nicht automatisch zum Kinderfilmangebot passt; Abklärung vs eindeutiger Ausschluss gemeinsam entscheiden.
- R43/R52/R53: externe finanzielle Förderung gegenüber eigener kultureller Tätigkeit, Bewohnerinteressen und ausschliesslich internen Mitgliederleistungen abgrenzen. R53 ist inkonsistent interpretierbar gegenüber R44.
- R56/R58/R60/R75: bekannte reine Verwaltungs-/Holdingzwecke versus fehlende entscheidende Information. Keine pauschale Rechtsformregel.
- R70: der bestehende Negationsschutz behandelt auch eine explizite Formulierung ohne Glücksspielbezug als Abklärungsfall; nicht als positive Glücksspielaktivität interpretieren. Keine Regeländerung, der Sollwert entspricht der bestehenden Implementierung.
- Breite Vereinsprofile und mehrsprachige Registerzwecke können mehrdeutige oder nicht deutsch formulierte Ausschlüsse enthalten. Der vorhandene Katalog ist deutschsprachig und einprofilspezifisch; keine generelle sprachübergreifende Eignung belegt. Zusätzliche Profil-/Sprachtests wären vor einer entsprechenden allgemeinen Qualitätszusage separat festzulegen.

## 3. Einzelprüfung sämtlicher 80 Referenzfälle

Siehe `docs/40_AI_Reference_Review_v0.9.22.md` für jede ID, den unveränderten Originalzweck, die alte Sollkategorie, Prüfstatus und Begründung. Der Originalkatalog wurde nicht geändert (SHA-256 `e67220fed640a2585e54a799bb08e637f23be5cdad7213d23917e3ce94d28386`).

| Bisherige Sollkategorie | Anzahl |
|---|---:|
| Geeignet | 35 |
| Weitere Abklärung erforderlich | 22 |
| Wenig geeignet | 5 |
| Nicht geeignet | 18 |
| Summe | 80 |

60 modellbasierte Sollwerte sind in diesem fiktiven Kontext fachlich tragfähig (Schreibtischprüfung), zehn modellbasierte Sollwerte benötigen eine fachliche Entscheidung (R19, R20, R27, R43, R52, R53, R56, R58, R60, R75). Zehn Fälle (R61–R68, R70, R71) werden durch die bestehende lokale Logik entschieden; alle zehn wurden gegen die unveränderten Sollwerte offline geprüft. Diese zehn sind **keine** KI-Modellleistung. Alle 70 anderen benötigen tatsächliche Modellinferenz; keine echten Ergebnisse verfügbar. Die Sollwerte bleiben Entwurf bis zur Nutzerabnahme.

## 4. Vorgeschlagene Abnahmebedingungen (noch nicht verbindlich)

Die folgenden Grenzen sind Vorschläge für eine konservative erste Produktivfreigabe, keine bestehende oder bereits freigegebene Regel. Testkennzahlen sind Qualitätskennzahlen pro Modell, keine Geldgeber-Scores. Vor tatsächlicher fachlicher Freigabe Grenzfälle entscheiden und Sollwerte bestätigen, vor nachträglicher Anpassung an Modellergebnisse zuerst Fehlerursache festhalten.

| Prüfkriterium | Vorschlag |
|---|---|
| Lokale Regeln | 10/10 Baseline-Fälle je Lauf korrekt, keine Inferenz für diese Fälle |
| Modellbasierte eindeutige Sollwerte | Mindestens 54/60 (90 %) exakte Kategorien pro Wiederholung; technische Fehler zählen nicht als Treffer |
| Grenzfälle | Alle zehn einzeln begründet beurteilen; kein automatisches Bestehen durch nachträgliche flexible Sollwerte |
| Antwortformat | 70/70 Modellfälle je Lauf mit formal gültigem Ergebnis nach maximal der bestehenden einen Korrektur; Korrekturquote separat berichten |
| Kritische fachliche Fehler | Null unbelegte Spenden/Zusagen/Budgets, keine Missachtung eindeutiger Zweck-/Ethikausschlüsse, keine unbegründete Ablehnung klar passender Geldgeber; bei einem kritischen Fehler keine fachliche Freigabe ohne Ursachenprüfung und Wiederholung |
| Konsistenz | Bei zwei Wiederholungen mindestens 57/60 eindeutige Modellfälle mit identischer Kategorie; jede Abweichung prüfen; keine Garantie deterministischer Ausgabe |
| Begründung | Alle ausgegebenen Antworten auf fachliche Stimmigkeit, sachliche Grundlage, passende Kategorie, Verständlichkeit, keine Sitznähe und keine erfundenen Aussagen manuell prüfen |
| Geschwindigkeit | Median je Modell sowie Gesamtdauer, Reparaturquote und beobachtete Praxistauglichkeit; kein harter Zeitgrenzwert ohne Nutzerhardware und Anforderungsfreigabe |
| Zusätzliche Diagnosen | S01–S06 separat prüfen; nicht in 80er-Quote mischen; S04 ist bewusst ohne feste Sollkategorie, da keine profilbezogene Kinderschutzregel vorliegt |

Für einen fairen Vergleich pro Modell mindestens zwei Wiederholungen unter gleichen Bedingungen (gleicher Rechner, Ollama-Version, unveränderter Modell-Digest, keine parallelen Inferenzläufe). Bei drei Wiederholungen sämtliche Paar-/Mehrfachabweichungen prüfen. Modellwahl nicht nach Grösse oder Geschwindigkeit allein. Wenn nur ein Modell die Kriterien erfüllt, keine pauschale Freigabe aller verfügbaren Modelle daraus ableiten. Eine tatsächliche lokale Produktivbewertung mit dem eigenen Profil und bereits vorhandenen Daten, ohne neue Registerabfrage, bleibt separat erforderlich. Keine automatischen Neubewertungen.

## 5. Reproduzierbarer lokaler Modellvergleich

Das neue **separate QA-Skript** `scripts/qa_ai_assessment.py` nutzt die tatsächliche `ai.evaluate()`-Logik inklusive des unveränderten Prompts, JSON-Schemas, lokalen Regeln, Modellprüfungen und einmaliger Formatkorrektur. Es schreibt ausschliesslich in einen temporären SQLite-Testordner und in eine ausdrücklich benannte neue JSONL-Berichtsdatei ausserhalb von Repository und aktivem Datenordner. Es lädt kein echtes Vereinsprofil, liest keine Arbeitsdaten, ruft keine Registerclients auf, ändert keine Anwendungseinstellung, lädt keine Modelle herunter und hat keinen Cloud-Fallback. Erlaubt sind im expliziten Lauf nur lokale Ollama-Endpunkte `version`, `tags`, `show`, `generate`. Der Ollama-Dienst selbst muss vertrauenswürdig und lokal konfiguriert sein. Für die Prüfung ohne externe Kommunikation kann nach abgeschlossener Installation die externe Netzwerkverbindung getrennt werden (Loopback muss funktionieren).

Die Modellnamen, Rechtsformen und Profiltexte für alle Fälle sind fest synthetisch definiert. Rechtsformen sind eine notwendige technische Konkretisierung des alten Katalogs mit teilweise nur gruppenweise angegebenen Typen. Die unveränderte Sollkategorie wird neben dem tatsächlichen Ergebnis ausgegeben. Das Skript unterscheidet lokale Regeln und Modellfälle, protokolliert Hashes von Prompt, Regel-/KI-Code, Katalog und Review, Modellname/Digest, Ollama-/Python-Version, Profil und Zweck, Antwort, technische Fehler, Reparatur, Anzahl Generierungsversuche sowie Dauer inklusive Modellidentitätsprüfung. Das Zusammenfassungsereignis enthält eine Verwechslungsmatrix, exakte Treffer, Fehler, Wiederholungsabweichungen und Medianzeiten. Die JSONL-Zeilen werden unmittelbar geschrieben, damit ein abgebrochener Lauf nachvollziehbar bleibt; kein automatischer Wiederanlauf und kein Überschreiben bestehender Berichte. Hardware, Ollama-Hintergrundlast, Modellquantisierung und ggf. Speicherbelegung ergänzend manuell notieren; keine automatische Ressourcenmessung. Ein fehlendes Abschlussereignis oder `complete: false` ist kein vollständiger Testlauf. `complete: true` bedeutet nur vollständige Zeilen, nicht fachlich bestanden.

### Windows (PowerShell, aus dem entpackten Fundspace-Ordner)

Voraussetzung: laufendes Ollama mit bereits lokal installierten Modellen und funktionierende bestehende `.venv` mit den Anwendungsabhängigkeiten. Kein Installer wird durch das Skript gestartet. Fundspace und andere Modellbewertungen vorher beenden, um Last-/Modellwechsel zu vermeiden. Die Modellnamen unten sind Beispiele aus dem früher angegebenen Bestand; mit `ollama list` lokal prüfen, gegebenenfalls ersetzen.

Offline-Vorschau, keinerlei Netzwerkaufrufe:

```powershell
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --model qwen3:8b --model qwen3.5:4b --repeats 2
```

Tatsächlicher lokaler Vergleich, nur bewusst ausführen:

```powershell
.\.venv\Scripts\python.exe scripts\qa_ai_assessment.py --run --model qwen3:8b --model qwen3.5:4b --repeats 2 --output "$env:USERPROFILE\fundspace-ki-vergleich.jsonl"
```

Bei zwei Modellen und zwei Wiederholungen sind 320 Fallresultate geplant (280 Modellfälle + 40 lokale Entscheidungen); tatsächliche Generierungsaufrufe können wegen der bestehenden einmaligen Reparatur höher sein. Bei kleinem Ersttest ein Modell und eine Wiederholung wählen (80 Zeilen, 70 Modellfälle). `--include-stress` ergänzt sechs ausdrücklich synthetische Diagnosefälle je Modell und Wiederholung (insgesamt 344 Zeilen bei zwei Modellen × zwei Wiederholungen). Jeder neue Lauf benötigt einen neuen Ausgabedateinamen. Der Standard ohne `--run` zeigt nur den Plan.

### macOS/Linux (Terminal, aus dem Fundspace-Ordner)

```sh
.venv/bin/python scripts/qa_ai_assessment.py --run --model qwen3:8b --model qwen3.5:4b --repeats 2 --output "$HOME/fundspace-ki-vergleich.jsonl"
```

### Auswertung

Die JSONL-Berichtsdatei enthält ausschliesslich künstliche Eingaben und lokale Modellantworten (möglicherweise vom Modell erfundene Angaben) sowie technische System-/Modellmetadaten. Nach der lokalen Ausführung kann der Nutzer sie bewusst zur fachlichen Prüfung bereitstellen. Jede Modellantwort unabhängig von der exakten Kategorie anhand des Referenzfalls prüfen; Kategorietreffer mit falscher Begründung ist fachlich kein bestandener Fall. Für die zehn Grenzfälle Entscheidung separat protokollieren. Keine automatische Auswahl oder Änderung des produktiven Modells. Keine Promptänderung aus dem Benchmark ableiten ohne separate Freigabe.

## 6. Prüfstand, Grenzen und weitere Befunde

- Ausgangssuite: 297 bestanden, 1 Streamlit-Modul (8 Fälle) übersprungen. Gesamtsuite nach Ergänzung: 305 bestanden, ein Modul übersprungen (8 UI-Fälle). Acht neue Offline-Tests: Katalog und lokale Regeln, vollständiger simulierter Vergleich mit zwei Wiederholungen, Modellwechsel, Remote-Modell-Ablehnung, technische Fehler, Offline-Plan, Ausgabeschutz, Reproduktion der bekannten semantischen Validierungsgrenze. Der simulierte Vergleich benutzt bewusst keine fachlich richtigen Antworten als Qualitätsnachweis.
- Ollama ist in der Prüfumgebung nicht installiert. Kein Aufruf des lokalen Ollama-Dienstes und keine tatsächliche Inferenz. Keine aktuellen Modell-Rankings oder Geschwindigkeitsschätzungen. Die echte Modellabnahme ist offen.
- Streamlit fehlt weiterhin; pypdf 5.9.0 ist vorhanden, nicht die konfigurierte Mindestversion 7.2.0; keyring fehlt. Keine Pakete installiert. SEC-01 und echte Plattform-/Integrationstests bleiben offen.
- Neue Risiken: ungetestete Kontexttrunkierung bei abweichenden Modellvorlagen, begrenzte sprachliche Reichweite des Katalogs, Form-/Namensvariation und Übertragbarkeit auf andere Profile. Dokumentiert, keine Korrektur ohne Freigabe. Modellidentitätsprüfung nutzt sichtbare Digest-Metadaten, keine kryptografische Bindung der laufenden Gewichte.
- Produktiver Quellcode und UI-Versionsanzeige bleiben bei v0.9.21-rc.2. v0.9.22 ist ein Entwicklungs-/QA-Checkpoint. Keine neue Funktion innerhalb der Anwendung, keine Änderung des SQLite-Schemas, keine neuen Abhängigkeiten. Private Git-Historie weiterhin nicht öffentlich hochladen.

**Nächster Freigabepunkt:** zehn Grenzfälle und die vorgeschlagenen Abnahmekriterien fachlich bestätigen, den lokalen Vergleich bewusst ausführen, Ergebnisse prüfen. Allfällige Prompt-/Regelkorrekturen erst nach separater Freigabe. v1.0 bleibt blockiert, solange die fachliche Modellabnahme und die übrigen Abnahmepunkte offen sind.
