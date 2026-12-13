# Fundspace · Phase A zur Abnahme

**Entscheidungsgrundlage zu [Arbeitspaket 44](../44_UX_Redesign_Frontend_Migration.md)** · Projektstand laut Anwendung 0.9.22-rc.2 · fachlich abgenommen. Der Nutzerentscheid zum OpenAI-Hinweis und die drei Entwürfe stehen im [Designvergleich](44B_Designvergleich.md).

**Spätere Plattformentscheidung:** Ab 13. Dezember 2026 ist Windows das einzige unterstützte Produktbetriebssystem. Die in dieser historischen Bestandsaufnahme genannten Unix-Launcher beschreiben den damaligen Quellstand; sie sind in Phase D entfernt.

## Empfehlung

Wer aus einer geöffneten Recherche zur Bewertung wechselt, soll vor jeder weiteren Aktion dieselbe Recherche wiedererkennen. Das ist besonders wichtig, wenn zwei Listen aus derselben Gemeinde stammen oder eine frühere KI-Sitzung eine andere Auswahl enthält. Die erste Priorität gilt daher der Identität der Liste, der eindeutigen Startfreigabe und dem erkennbaren Inhalt der Excel-Datei. Alle drei Verbesserungen lassen sich unabhängig vom künftigen Frontend beurteilen.

| Rang | Entscheidungsvorschlag | Beobachtbarer Nutzen |
|---|---|---|
| 1 | Recherche im Detail eindeutig kennzeichnen und ausdrücklich an die KI-Seite übergeben. Teilstand, Profil und Anbieter vor Start sichtbar halten. | Nach Arbeit an Liste A kann die Person Liste B öffnen und den vorgesehenen Auftrag korrekt benennen. |
| 1 | Gesicherten Teilstand, ausstehende Pause und beide Exportarten erkennbar machen. | Wer die Arbeit unterbricht, kann die richtige Datei mit der erwarteten Zeilenzahl sichern. |
| 2 | Bei bestehendem Bestand den Einstieg über «Meine Recherchen» untersuchen. Bei gespeicherten Bewertungen Ergebnisse weiter oben zeigen. | Eine wiederkehrende Person erreicht ihren Arbeitsstand ohne erneute Zählung oder Bewertung. |
| 3 | Lokale Ergebnisfilter, zusätzliche Auswahlhilfen und eine Organisationsdetailansicht im Entwurf erproben. | Eine konkrete Prüfhandlung ist auch in einer langen Liste auffindbar. Nutzen und Aufwand sind offen. |

## Ist-Abgleich und Geltung

Der aktuelle Quellstand bestätigt die vier Hauptlaschen, fünf Rechercheschritte, aktive SQLite-Speicherung, KI-Einzelseite und optionale OpenAI-Verarbeitung des [Vorberichts](44_Fundspace_UX_Entwurf.html). Der erste Einstieg richtet sich nach Sitzungszustand. Beim erfolgreichen Downloadstart wechselt Fundspace **bereits** in das richtige Auftragsdetail. Der kritische Übergang liegt danach. Eine chronologische Änderungsliste seit dem Review lässt sich ohne Git-Historie nicht ableiten.

Massgeblich sind die [Projektregeln](../../AGENTS.md) und die aktuellen Ergänzungen zu den [MVP-Anforderungen](../04_MVP_Requirements.md). AK-003 beschreibt eine überholte Vorauswahl. Heute beginnt die Auswahl leer und verlangt mindestens eine Rechtsform. Angaben zu Scores, JSON-Arbeitsdateien, Sidebar und KI-Wizard sind historisch. Die README-Überschrift nennt 0.9.20-rc.2, ihr Abschnitt zum Entwicklungsstand und die Wortmarken-Konfiguration nennen 0.9.22-rc.2. Ein fachlicher Widerspruch zum übertragenen Profiltext ist unter «Entscheidungen» aufgeführt.

## Funktionsmatrix

Die erste Spalte beschreibt die gegenwärtige Funktion. «Ändern» bezeichnet eine Empfehlung. Nummerierte Dokumente beziehen sich auf docs/. Module liegen unter src/fundspace/. Die genannten Testnamen bezeichnen vorhandene Fälle im Verzeichnis tests/. Die Prüfung ihrer Existenz und die tatsächlich ausgeführten Versuche sind am Ende dokumentiert.

| Funktion | Quellmodul | Geltende Grundlage | Vorhandener Testfall oder ergänzende Sollprobe | Entscheid für den Entwurf |
|---|---|---|---|---|
| Plattformstart, Migration, Datenbankprüfung | Starten.bat, Starten.command, start.sh, storage/migration.py, app.py | 32–36, NFR-002 | test_logical_payload_corruption_detected_on_start | erhalten · beschädigten Bestand als Fehler zeigen |
| Zefix einrichten und amtliche Listen laden | ui/ui_settings.py, services/sources.py | FR-002/003, NFR-004 | test_catalog_validation, J1 Fehlerkorrektur | ändern · korrigierbare Eingaben erhalten |
| Hauptlaschen, Unterlaschen, Fussstatus und Sitzungsstart | ui/ui_sidebar.py, app.py | 24, 30 | test_top_navigation_and_selection, test_sidebar_check_time | ändern · Einstieg nach Bestand untersuchen |
| Gemeinden mit amtlicher ID und Kanton wählen | ui/ui_wizard.py | FR-002, AK-001/002 | test_wizard_back_and_confirmation, J2 | erhalten |
| Rechtsform-Chips, Sammelauswahl, Zurücknavigation | ui/form_selection.py, ui/ui_wizard.py | FR-003 gemäss 25 | test_chips_default_toggle_restore_and_no_network | erhalten |
| LINDAS-Zählung und Freigabe der Folgeschritte | services/sources.py, ui/ui_wizard.py | FR-004, BR-009, 25 | test_recount_clears_previous_confirmation | erhalten |
| Geschwindigkeit und Limit je Auftrag, manuell bestätigen | services/request_control.py, ui/ui_wizard.py | 22, 29, FR-005 | test_confirmation_shows_job_interval, test_confirmation_requires_current_scope | erhalten |
| Regional importieren, identifizieren, deduplizieren und öffentliche Daten wiederverwenden | services/importer.py, storage/register_cache.py | FR-004/006/012, AK-004, NFR-003 | test_duplicate_and_moved_record, test_cross_job_cache_and_no_notes | erhalten |
| Wartefristen, serverseitige Pause, transaktionaler Fortschritt, manueller Neustart | services/request_control.py, ui/ui_worker.py, storage/core.py, ui/ui_results.py | FR-005, AK-006, 22, 29, 32 | test_import_pause_during_wait_no_cursor_advance, test_worker_reports_storage_failure_even_when_recovery_fails | ändern · Pause angefordert bis zur Bestätigung anzeigen |
| Gespeicherte Aufträge suchen, nach Status filtern, öffnen und zurückkehren | ui/ui_results.py, ui/research_view.py | FR-005/012, 30 | test_search_open_and_back, J4 | ändern · gleich bezeichnete Aufträge unterscheidbar machen |
| Organisation suchen und manuell mit Quelle ergänzen | ui/ui_manual.py, ui/ui_export.py, storage/core.py | FR-007/008, AK-014 | J4, SQLite-Versuch unten | ändern · Pflichtfelder und Speichererfolg kenntlich machen |
| Profil anlegen, PDF-Text ansehen, ersetzen, Bearbeitung abbrechen | ui/ui_profiles.py, storage/core.py | FR-001, AK-008/016, 36 | test_replace, test_concurrent_edit | erhalten · Rückweg zum Auftrag ergänzen, siehe neue Funktionen |
| Recherche und Profil wählen, Umfang festlegen, explizit starten | ui/ui_assessment.py, ui/assessment_view.py | FR-009, FR-012, Regel zur KI-Einzelseite | test_analysis_page_manual_start_and_repeat, J5 Wechsel A → B | ändern · gezielte Übergabe vor früherem Entwurf priorisieren |
| Ollama ausführen, lokales Profil und Organisationsdaten prüfen | services/ai.py, services/assessment_validation.py | FR-009, 26, 41 | test_first_real_batch_keeps_receipt_and_invalidates_on_external_switch | erhalten |
| OpenAI-Vorschau, Kostenhinweis, Begrenzung und Start | ui/ui_assessment.py, services/openai_api.py | FR-009 und 43 | test_openai_uses_pdf_text_and_requires_manual_start, test_rate_limit_stops_without_retry_or_payload_in_error | offen · Textumfang fachlich bestätigen |
| Sechs Ergebniszustände, Prüfhandlung, Versionen und Historie | ui/assessment_view.py, storage/core.py | FR-007/010 gemäss 41, BR-005, NFR-005 | test_old_four_categories_not_relabelled_and_reassessment_preserves_history, test_storage_rejects_new_review_without_question | ändern · vorhandene Ergebnisse früher erreichbar machen |
| Register- und Profilexport aus konsistentem Stand, Suche im sichtbaren Ergebnis | ui/ui_export.py, services/excel_export.py | FR-011, AK-011–013, 41 | test_export_hidden_metadata_visible_partial, test_export_failure_never_returns_previous_bytes | ändern · eindeutige Downloadtexte und Dateinamen |
| Zugang prüfen, Katalog aktualisieren, Schlüssel und Anbieter verwalten, lokales Modell wählen | ui/ui_settings.py, platform_support.py | NFR-004, 26, 34, 43 | test_openai_key_status_and_session_check_are_separate, test_local_model_settings | ändern · Folgen der Aktualisierung vor der Aktion zeigen |
| Tastatur, Umbruch, Kontrast und sichtbarer Schrittstatus | design/wizard_layout.py, design/visual_system.py, design/sizing.py | 08–10 gemäss 25, 30 | test_stepper_blocks_unreached_confirmation plus praktische Browserprüfung | erhalten · Nutzbarkeit praktisch prüfen |

**Neue Funktionen zur Entscheidung:** Direkter Übergang «Diese Recherche bewerten» mit Rückweg aus Profilanlage oder Einstellungen, lokale Kategorie- und Statusfilter für Organisationen sowie ein Detailbereich für Prüfhandlungen. Auch eine Textsuche innerhalb der Rechtsformen wäre neu. Der Statusfilter in «Meine Recherchen», die Organisationsnamensuche und die vier Auswahlmöglichkeiten für einen Bewertungslauf existieren bereits.

## Navigationsskizze

Die Pfeile beschreiben Ansichten und Aktionen. Der direkte Übergang aus dem Auftragsdetail und die Rückkehr aus der Profilanlage sind Vorschläge. Die Navigation allein erteilt keine Startfreigabe.

~~~text
Fundspace öffnen → lokalen Bestand prüfen
  ├─ Lesefehler → Fehlermeldung und Sicherungshinweis
  ├─ Erstnutzung → Neue Recherche → bei fehlenden Katalogen Einrichtung
  │                → Gemeinden → Rechtsformen → Trefferzahl → Umfang → Bestätigung
  │                → «Download starten» → Auftragsdetail
  └─ Bestehende Aufträge → Meine Recherchen ⇄ Auftragsdetail
                                  ├─ Fortschritt / manuelle Fortsetzung
                                  ├─ Organisation ergänzen / Registerliste herunterladen
                                  └─ «Diese Recherche bewerten» → KI-Seite mit dieser Liste
Hauptlasche KI-Bewertungen → KI-Seite mit bisheriger Auswahl
  ├─ Vereinsprofil fehlt → Profil anlegen → zurück zur gewählten Liste
  ├─ Anbieter einrichten → Einstellungen → zurück zur Vorbereitung
  ├─ Vorhandene Ergebnisse → prüfen / Excel mit Bewertungen herunterladen
  └─ Neuen Lauf vorbereiten → Vorschau → ausdrücklich starten → Ergebnisse
Vereinsprofile und Einstellungen bleiben auch direkt über die Hauptlaschen erreichbar.
~~~

**Regel für den Kontextwechsel.** «Öffnen» setzt heute selected_job und research_detail. Die KI-Seite bevorzugt draft.get('job', …), auch wenn der Eintrag eine leere Auswahl enthält. Die allgemeine KI-Lasche darf den bisherigen Entwurf wiederherstellen. Der vorgeschlagene Direktlink übernimmt die konkrete Auftrags-ID einmalig vor dem Aufbau der Auswahlfelder. Bei einem Wechsel frühere Startfreigaben verwerfen, den Umfang «Nur unbewertete Organisationen» zeigen und das Profil sichtbar zur Prüfung vorlegen. Ist die ID ungültig, zur Übersicht zurückführen. Laufende Aufträge und gespeicherte Ergebnisse behalten ihren eigenen Kontext.

## Acht Nutzerwege mit Abnahmefällen

### J1 · «Ich brauche meine erste Liste für die Vereinsarbeit.»

**Start und Ziel.** Frische Installation, gültiger lokaler Speicher, weder Kataloge noch Vereinsprofil. Ziel ist eine verwendbare Registerliste. Das plattformspezifische Startskript prüft zuerst die Datenbank. Fundspace erklärt, wofür es den Zefix-Zugang braucht. Die Person lädt die amtlichen Listen bewusst, durchläuft J2 und lädt die Datei in J7 herunter.

**Abbruch und Rückweg.** Ein Fehler beim Zugang oder im Schlüsselbund bleibt bei der Einrichtung. Das bestehende Formular verwendet clear_on_submit. Für den Entwurf den Benutzernamen bei korrigierbaren Fehlern erhalten, das Passwort neu eingeben lassen. Beschädigte gespeicherte Daten führen zum Sicherungshinweis.

**Datenwirkung und Erfolg.** Erst der Einrichtungsbutton löst den Katalogabruf aus. Zugangsdaten gehören in den vorgesehenen Schlüsselbund, die Auswahllisten in den lokalen Bestand. Sollprobe mit simuliertem Register und fehlendem KI-Anbieter: eine Datei mit sechs Nutzspalten und «Nicht bewertet» erhalten.

### J2 · «Welche Organisationen sind unter meinen Kriterien erfasst?»

**Start und Ziel.** Amtliche Kataloge liegen vor. Die Person wählt eine oder mehrere Gemeinden mit Kanton und mindestens eine Rechtsform. Sie prüft den Abrufabstand, zählt, setzt das Limit und bestätigt den Download. Jeder Schritt beantwortet genau eine fachliche Frage.

**Abbruch und Rückweg.** Bei null Treffern zurück zur Auswahl. Nach einer erneuten, fehlgeschlagenen Zählung oder geänderten Kriterien sind Umfang und Bestätigung gesperrt. Unveränderte Kriterien erlauben Rücknavigation innerhalb der Sitzung. Ein ungestarteter Entwurf ist kein dauerhaft gespeicherter Auftrag.

**Datenwirkung und Erfolg.** Erst die manuelle Zählung fragt LINDAS ab. Beim Downloadstart werden Kriterien, Limit und Abrufabstand gespeichert. Sollprobe mit 346 Treffern und Limit 120: Die Person kann vor dem Start erklären, warum später 80 verarbeitete Einträge und 72 gespeicherte Organisationen gleichzeitig richtig sein können. Sitz und Registerabdeckung allein sagen nichts über eine Förderbereitschaft aus.

### J3 · «Ich muss unterbrechen und brauche den bisherigen Stand.»

**Start und Ziel.** Während des Imports das Auftragsdetail öffnen, gesicherte Anzahl ablesen, «Pausieren» auslösen. Im Entwurf unmittelbar «Pause angefordert» anzeigen. Eine laufende Anfrage kann noch abschliessen. Nach Bestätigung durch den Worker «Pausiert» anzeigen und den Teilstand anbieten.

**Abbruch und Rückweg.** Browser schliessen kann den Server weiterlaufen lassen. Nach Serverende erscheint ein zuvor laufender Auftrag als unterbrochen. Manuell fortsetzen, sobald Auftrag und Konfiguration dies erlauben. Bei einem alten Auftrag ohne Limit neue Recherche vorbereiten. Bei Speicherfehlern den zuletzt verifizierbaren Stand ausweisen. HTTP 429/503 und gespeicherte Wartefristen respektieren.

**Datenwirkung und Erfolg.** Eine Fortsetzung verarbeitet nur den zulässigen weiteren Auftrag. Bereits gesicherte Datensätze bleiben verfügbar. Sollprobe: während einer Wartezeit pausieren, neu öffnen, Teilstand exportieren. Bis zur manuellen Fortsetzung erfolgen null weitere Registeranfragen. «Downloadlimit erreicht» bleibt vom vollständigen Ausschöpfen der verfügbaren Quelle unterscheidbar.

### J4 · «Welche meiner beiden Listen ist die richtige?»

**Start und Ziel.** In «Meine Recherchen» nach Gemeinde oder Datum suchen und bei Bedarf den Status eingrenzen. Die Liste anhand ihrer Kriterien und ihres Erstellungszeitpunkts erkennen, öffnen, nach einer Organisation suchen. Fehlende Organisation über Name, Quelle und optionale Angaben ergänzen.

**Abbruch und Rückweg.** Bei leerer Trefferliste Filter ändern. «Zurück zur Übersicht» erhält die Auswahlfilter. Bei laufendem Import die Ergänzung sperren. Im Fehlerfall vor erneutem Speichern den tatsächlichen Stand prüfen. Zwei gleichnamige Treffer mit gleichem Minutenzeitpunkt können heute gleich aussehen. Im Entwurf Rechtsform und Umfang sowie bei Bedarf einen eindeutigen Zusatz prüfen.

**Datenwirkung und Erfolg.** Eine Ergänzung erzeugt einen eigenen Datensatz mit manueller Herkunft. Sollprobe: zwei Listen aus derselben Gemeinde in derselben Minute, nur eine davon mit Vereinsfilter. Eine synthetische Förderstelle genau der beabsichtigten Liste hinzufügen und nach Rückkehr anhand der Quelle wiedererkennen.

### J5 · «Bewerte die geöffnete Liste für meinen Verein.»

**Start und Ziel.** Auf der KI-Seite wurde zuletzt Liste A verwendet. Aus B «Diese Recherche bewerten» wählen. B, das konkrete Vereinsprofil, dessen Version und der Anbieter sind vor Start prüfbar. Standard beim neuen Kontext ist «Nur unbewertete Organisationen». Bei OpenAI erscheinen mögliche Anfragen, Kosten, Vorschau und der Hinweis auf sensible Daten und mögliche Trainingsnutzung direkt vor der Startaktion.

**Abbruch und Rückweg.** Bei fehlendem Profil im Profilformular ein textlesbares PDF hinterlegen und zu B zurückkehren. Bei unlesbarem PDF Korrektur anbieten. Abbrechen kehrt ohne Start zurück. Während eines Imports warten oder ihn bewusst pausieren. Wechsel von Modell, Profilversion, Inhalt, Datenrevision oder Kandidaten macht eine alte Startfreigabe ungültig.

**Datenwirkung und Erfolg.** Lesen und Auswählen lösen keine Bewertung aus. Ein bestätigter Lauf speichert profilbezogene Ergebnisse. OpenAI erhält höchstens zehn Anfragen pro Lauf, lokal entscheidbare Fälle können diese Zahl weiter senken. Sollprobe: A vorbereiten, B öffnen, zurückkehren, Start doppelt anklicken und neu rendern. Ausschliesslich die bestätigte Auswahl von B darf einmal verarbeitet werden. Alte oder fehlende IDs dürfen keine Ersatzliste starten.

### J6 · «Was muss ich bei diesem Kandidaten prüfen?»

**Start und Ziel.** Zu bereits bewerteter Recherche und Profil zurückkehren. Die fachlichen Kategorien «Geeignet», «Weitere Abklärung erforderlich» und «Nicht geeignet» sowie die Bearbeitungszustände «Nicht bewertet», «Bewertung veraltet» und «Bewertung fehlgeschlagen» erkennen. Bei Abklärungsbedarf die Prüfhandlung lesen. Beispiel: In den Förderrichtlinien nachsehen, ob externe Vereine Gesuche einreichen dürfen.

**Abbruch und Rückweg.** Einzelfehler getrennt anzeigen. Bei einem Systemfehler den Lauf stoppen und gespeicherte Ergebnisse zugänglich halten. Wer erneut bewertet, wählt ausdrücklich alle, unbewertete, veraltete oder fehlgeschlagene Fälle. Nach einem PDF-Wechsel bleibt die frühere Bewertung historisch erhalten.

**Datenwirkung und Erfolg.** Ein vorgeschlagener Ansichtsfilter verändert nur die Anzeige. Er ist vom Umfang des nächsten Laufs unabhängig. Sollprobe: einen abzuklärenden und einen fehlgeschlagenen Fall vorgeben. Die Person findet für den ersten die Prüfhandlung und wählt nur den zweiten für eine Wiederholung. Das reine Nachlesen verursacht null Inferenzanfragen.

### J7 · «Welche Excel-Datei gebe ich weiter?»

**Start und Ziel.** Im Recherchebereich die «Registerliste herunterladen». Auf der KI-Seite «Excel mit Bewertungen herunterladen». Vor dem Klick Umfang, Teilstand und gegebenenfalls Profil erkennen. Je Ergebnisbereich bleibt eine Downloadaktion. Zwei Dateinamen mit unterscheidbarer Exportart und Zeitangabe erproben.

**Abbruch und Rückweg.** Bei fehlgeschlagener Erzeugung die Datei zum fehlerhaften Stand zurückhalten. Erneut aus dem aktuellen konsistenten Stand vorbereiten. Bei aktiver Namenssuche erklärt die Oberfläche, dass der Download die gesamte gespeicherte Liste enthält.

**Datenwirkung und Erfolg.** Der Export ist eine lokale Kopie. Die sechs Spalten sind Organisation, Rechtsform / Typ, Ort, Zweck / Tätigkeit, Bewertung und Begründung. Bei «Weitere Abklärung erforderlich» steht die Prüfhandlung in der Begründung. Sollprobe: bei zwei sichtbaren Suchtreffern aus 72 gespeicherten Organisationen enthalten beide Dateien 72 Datenzeilen, den korrekten Herkunfts- und Teilstandshinweis und jeweils den passenden Bewertungsbezug.

### J8 · «Was ist eingerichtet und was wird beim nächsten Klick übertragen?»

**Start und Ziel.** In den Einstellungen den hinterlegten Registerzugang von der letzten Verbindungsprüfung unterscheiden. Verbindung prüfen oder Katalog bewusst erneuern. Für KI den tatsächlich gewählten Anbieter und das Modell sehen. Bei Ollama lokale Modelle prüfen und Auswahl speichern. Bei OpenAI Schlüssel speichern oder entfernen und den Modellzugriff separat prüfen.

**Abbruch und Rückweg.** Beim Aktualisieren der Kataloge vorher auf das Zurücksetzen der Wizard-Auswahl hinweisen. Schlüsselbundfehler und fehlendes Modell sollen zur betroffenen Einstellung führen. Nach Korrektur die vorbereitete Auswahl erneut validieren. Die letzte erfolgreiche Prüfung ist an ihren Zeitpunkt und Zweck gebunden.

**Datenwirkung und Erfolg.** Katalogpflege verwendet Registerzugriffe. Die lokale Modellliste kann bereits beim ersten Rendern der Ollama-Einstellungen abgefragt werden. Der explizite OpenAI-Zugriffstest prüft Modellmetadaten. Die Übermittlung des Profiltexts und der Organisationsfelder gehört zum ausdrücklich bestätigten Bewertungslauf. Sollprobe: Anbieter wechseln, Angaben prüfen, «Zurück» wählen. Die Person kann Empfänger, Daten und möglichen Kostenbeginn benennen. Es startet keine Bewertung.

## Technische Grenzen der heutigen Oberfläche

| Stelle | Beobachtung | Konsequenz für die nächste Entscheidung |
|---|---|---|
| session_state in ui_sidebar, ui_wizard und ui_assessment | Allgemeine Navigation, Auswahlentwurf und Startauftrag haben unterschiedliche Lebensdauern. Die Startprüfung kontrolliert die angezeigte Auswahl. | Expliziten Übergang und freie Hauptnavigation in getrennten Abnahmefällen prüfen. |
| cache_resource in ui_worker und MODEL_LOCK in den KI-Diensten | Ein Worker gehört zum Serverprozess. Ein Browserfenster kann verschwinden, während der Download läuft. SQLite speichert den Arbeitsstand. | Pausenwunsch, laufenden Vorgang und dauerhaft bestätigten Zustand getrennt darstellen. |
| Fragment overview in ui_results und Cache in ui_export | Die Detailansicht aktualisiert sich alle zwei Sekunden, auch nach Abschluss. rows wird vor der Cacheprüfung aufgebaut. Der Schlüssel serialisiert den Stand. Auswahllabels über job_label laden zusätzlich core.state. | In Phase C Datenzugriffe und Reaktionszeiten bei geöffnetem ruhendem Detail messen. Für Listenbeschriftungen die vorhandenen SQLite-Zusammenfassungen untersuchen. |
| design/wizard_layout und Streamlit-Widgets | Umbruch und Schrittgestaltung hängen teilweise von verschachtelten data-testid-Selektoren ab. | Fokusreihenfolge, Umbruch und Kontext beim Browser-Rendern prüfen. Ein Wechsel zu React bleibt eine spätere Architekturentscheidung. |

## Prüfprotokoll für Phase A

**Umgebung:** Linux, Python 3.11.2, Python-Standardbibliothek mit SQLite. Die folgenden Funktionsproben liefen mit synthetischen Werten und einer temporären Datenbank ausserhalb des Projekts. Die Zuordnung zu Tests in der Matrix benennt bestehende Regressionstests für die spätere Umsetzung.

| Ausgeführte Probe | Soll | Ist |
|---|---|---|
| research_view.effective_status mit drei Eingaben | Laufender Auftrag mit/ohne Worker sowie erreichtes Limit korrekt unterscheiden | «Läuft», «Unterbrochen» und «Downloadlimit erreicht» wie erwartet |
| form_selection.selected_form_ids mit zwei Eingaben | Leere Auswahl zulassen, veraltete ID ausfiltern | Beide Erwartungen erfüllt |
| title_and_date für zwei fiktive Aufträge | Prüfen, ob verschiedene Rechtsformen bei gleicher Gemeinde und Minute sichtbar unterscheidbar sind | Beide Beschriftungen identisch. Unterscheidungslücke bestätigt. |
| Initialauswahl-Ausdruck aus ui_assessment mit selected_job B | Tatsächlichen Vorrang für fehlenden, früheren und leeren Entwurf bestimmen | Ergebnisse B, A und leere Auswahl. Ausdruck isoliert ausgeführt, Widget-Verhalten im Browser offen. |
| Frische SQLite-Testdatenbank, zwei Aufträge, manuelle Ergänzung und zweiter Lesezugriff | Getrennte IDs, erster Auftrag leer, manuelle Herkunft erkennbar, korrekte Summen, sechs Ausgabewerte ohne KI, alter Snapshot konsistent | Alle sechs Vergleiche erfüllt. Nach zweiter Ergänzung zeigt der alte Stand eine Zeile, der neue zwei. Geprüft wurden die Zeilendaten. |
| Referenzen der Matrix und Paketstruktur | Genannte Testfälle vorhanden, alle acht Nutzerwege und lokalen Dokumentverweise auflösbar | Automatisiert geprüft |

**Offene Nachweise.** pytest, Streamlit und openpyxl fehlen im verfügbaren Linux-Python. AppTests, tatsächliche XLSX-Erzeugung, Browser-/Tastaturprüfung, Nutzertests, Plattformabnahme, Registerzugriff, KI-Inferenz und Laufzeitmessung wurden in Phase A nicht ausgeführt. Ein technischer Git-Checkpoint war mangels Repository in /workspace nicht möglich. Der Arbeitsstand dieser Phase besteht aus diesem Bericht.

## Entscheidungen zur Abnahme

1. **Nutzerwege und Prioritäten.** J1–J8 und die beiden Prioritäten auf Rang 1 als Grundlage für die Entwürfe bestätigen. Als Erfolg zählt die richtige Recherche im richtigen Kontext auch bei Teilstand und ähnlichen Listennamen.
2. **Spielraum in Phase B.** Empfehlung: Variante A mit vier klassischen Laschen und Assistent, Variante B mit «Meine Recherchen» als Wiedereinstieg, Variante C mit Liste und Organisationsdetail untersuchen. Reihenfolge und Anordnung dürfen im Entwurf variieren. Fünf Rechercheschritte, eine KI-Seite, manuelle Starts und der Registerexport ohne KI gelten in allen Varianten.
3. **Profiltext bei OpenAI.** Die Ergänzung zu FR-009 nennt einen separat freigegebenen Textauszug. Dokument 43, die aktuellen Projektregeln und die Codevorschau verwenden den aus dem PDF gelesenen Text. Für vergleichbare Entwürfe empfehle ich, den tatsächlich angezeigten vollständigen synthetischen Text sowie die konkreten Organisationsfelder vor dem manuellen Start sichtbar prüfbar zu machen. Fachlich zu bestätigen ist, ob dies zugleich die beabsichtigte Freigabe darstellt oder ein eigener Auszug gefordert wird.
4. **Optionale Funktionen.** Den Direktwechsel aus dem Auftragsdetail mit Rückweg als Teil der Entwürfe bestätigen. Kategorie-Filter, Rechtsformsuche und Detailpanel als überprüfbare Optionen behandeln. Über eine produktive Umsetzung und das Framework entscheidet der spätere Machbarkeitsnachweis.
