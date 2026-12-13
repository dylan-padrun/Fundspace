# 44 – Arbeitspaket Fundspace UX-Redesign und Frontend-Migration

**Stand** 13. Dezember 2026 · **Ausgangsstand** v0.9.22-rc.2 gemäss Branding, einschliesslich der vorliegenden Änderungen an OpenAI und KI-Einzelseite  
**Status** Phase A ist abgenommen. Phase B: Variante B als Einstieg und Variante A für neue Recherchen gewählt. Phase C wurde freigegeben; der Wechsel zu React/FastAPI ist ausdrücklich beauftragt. Phase D läuft; praktische Browser- und Windows-Abnahme sowie Produktivfreigabe sind offen.

[Vorhandener UX-Review mit vier Beispielansichten](frontend/44_Fundspace_UX_Entwurf.html) · [Projektregeln](../AGENTS.md) · [MVP-Anforderungen](04_MVP_Requirements.md) · [Git-Workflow](11_Git_Workflow.md)

**Fortschritt:** [Phase A ist abgenommen](frontend/44A_Funktionsinventar_und_Nutzerwege.md). [Phase B: Variante B als Einstieg, A für neue Recherchen](frontend/44B_Designvergleich.md). Phase C ist freigegeben und Phase D in Umsetzung. Für das Redesign ersetzt der bestätigte Hinweis zu sensiblen PDF-Inhalten die frühere Vorgabe einer prüfbaren Textvorschau. Der bewusste Start samt Angaben zu Übermittlung und Kosten bleibt massgebend.

**Plattformentscheid, 13. Dezember 2026:** Der Nutzer hat Windows als einzig unterstütztes Betriebssystem festgelegt. macOS-/Linux-Produktstarts und deren Launcher werden entfernt; die Linux-Entwicklungsumgebung darf weiterhin Tests ausführen. Datenpfad und Credential Manager bleiben Windows-kompatibel.

## Einstieg für das übernehmende Modell

1. Lies dieses Paket, die Projektregeln und die unten genannten Quellen im aktuellen Arbeitsstand. Prüfe lesend, welche Änderungen seit dem Review hinzugekommen sind. Behandle den HTML-Entwurf als Hypothese mit fiktiven Daten.
2. Lege als erste Antwort einen kurzen Ist-Abgleich, offene fachliche Entscheidungen und einen konkreten Arbeits- und Prüfplan für Phase A vor. Falls die Freigabe für diese Phase bereits ausdrücklich vorliegt, arbeite innerhalb ihres Umfangs weiter. Andernfalls hole sie vor Änderungen ein.
3. Liefere nach jeder Phase die vereinbarten Artefakte, tatsächlich ausgeführte Prüfungen, offene Risiken und die nächste Entscheidung. Keine automatische Folgephase. Halte den Feature Freeze und die Freigaben für Installationen, reale Abfragen, Releases und Git ein.
4. Halte die Anwendung während der Konzeptarbeit unverändert. Verwende ausschliesslich synthetische Beispiele. Keine privaten Arbeitsstände, PDFs, Schlüssel, lokalen Datenbanken oder alten Git-Bundles als Anschauungsmaterial.

**Erstes Ziel:** Eine Person kann eine Recherche anlegen, später sicher wiederfinden und die richtige Excel-Liste erhalten. Für eine Bewertung kann sie dieselbe Recherche mit dem richtigen Verein weiterverwenden und sofort erkennen, welche Organisationen noch eine Abklärung erfordern.

## Quellen und Geltung

- Lies docs/01–07 für Ziel, Prozesse, Akzeptanzkriterien, Daten, Architektur und Abhängigkeiten sowie docs/08–10 für Design, Interaktion und Usability. Beachte die späteren Regeln in AGENTS.md, README.md und docs/24–26, 29–30, 31–38, 41–43. Berücksichtige docs/22 und 28 für Schnittstellenschutz und Abnahme.
- Prüfe die tatsächlichen Dateien unter src/fundspace/ und tests/ sowie die Windows-Installations- und Startskripte. Frühere Cross-Platform-Dokumente bleiben historische Prüfberichte; sie begründen keine aktuelle Laufzeitunterstützung. Ältere Angaben zu Sidebar, KI-Wizard, JSONL und vier Bewertungskategorien sind überholt. Widersprüche dokumentieren und fachlich klären.
- Kläre vor einer Änderung des OpenAI-Ablaufs die Formulierung «separat freigegebener Textauszug» in FR-009 gegenüber dem ausgelesenen PDF-Text in [Dokument 43](43_OpenAI_API.md) und der aktuellen Vorschau. Keine stillschweigende Erweiterung der Übermittlung.
- Im übergebenen Arbeitsverzeichnis war kein Git-Repository erkennbar. Beim Start erneut prüfen. Fehlende Historie melden, kein Repository eigenmächtig initialisieren. Die mitgelieferte Windows-Umgebung war unter Linux nicht lauffähig. Der Vorbericht ist eine statische Analyse ohne Browserabnahme oder Lastmessung.

## Phase A – Funktionsinventar und User Journeys

**Ergebnis:** Eine Funktionsmatrix, eine Navigationsskizze und je Nutzerweg ein Ablauf mit Ausgangslage, Ziel, Schritten, Abbrüchen, Wiederaufnahme, Datenwirkung und überprüfbarem Erfolg. Verknüpfe jede Funktion mit Quellmodul, geltender Anforderung, Testfall und Entscheidung «erhalten», «ändern» oder «offen». Weise neue Funktionen getrennt aus.

| ID | Aufgabe | Erwarteter Ablauf und wichtige Sonderfälle |
|---|---|---|
| J1 | Erste Liste erstellen | Ohne Kataloge Zefix erklären und bewusst einrichten. Bei Fehlern korrigierbare Eingaben erhalten, Passwort schützen. Ohne PDF, KI oder KI-Schlüssel bis zur Excel-Datei gelangen. |
| J2 | Region eingrenzen | Gemeinden mit Kanton → Rechtsformen ohne Vorauswahl → manuelle Trefferzahl mit Abrufabstand → Umfang → Bestätigung. Bei null Treffern, Fehler, erneuter Zählung oder geänderten Kriterien Folgefreigabe verwerfen. Navigation löst keinen Abruf aus. |
| J3 | Arbeit unterbrechen | Wartezeit, Pause angefordert, pausiert, unterbrochen, Limit und Abschluss unterscheiden. Gesicherte Teilstände exportieren. Nach Neustart nur manuell fortsetzen. Bei Speicherfehlern keine falsche Erfolgsmeldung. |
| J4 | Recherche wiederfinden | Nach Gemeinde, Datum und Status suchen. Gleichnamige Listen unterscheiden. Organisation suchen und mit Name sowie Quelle manuell ergänzen. Änderungen während eines Imports sperren. |
| J5 | Liste für einen Verein bewerten | Von Recherche B nach früherer Bewertung von A ausdrücklich B übernehmen. Fehlendes Profil anlegen, unlesbares PDF ersetzen und zu B zurückkehren. Profilversion, Modell, Anbieter, Umfang und Datenstand vor Start prüfen. |
| J6 | Ergebnisse nachbearbeiten | Bestehende Ergebnisse ohne erneuten Lauf öffnen. Fachliche Abklärung mit Prüfhandlung von technischen Fehlern trennen. Unbewertete, veraltete oder fehlgeschlagene Fälle gezielt bearbeiten. |
| J7 | Richtige Datei erhalten | Registerliste ohne Bewertung und vollständige Liste mit Profilbewertung unterscheiden. Teilstand sichtbar. Suche und Ansichtsfilter verändern den Exportumfang nicht. |
| J8 | Konfiguration verwalten | Hinterlegten Zugang, letzte Prüfung und aktive Auswahl trennen. Auswirkungen einer Katalogaktualisierung, eines PDF- oder Modellwechsels vorab erklären. Lokales Ollama und optionale externe Verarbeitung klar unterscheiden. |

**Zu prüfende Befunde aus dem Code**

- ui/ui_sidebar.py startet bei «Neue Recherche». Vergleiche dies mit «Meine Recherchen» bei vorhandenem Bestand. Beschädigte Daten dürfen keinen vermeintlichen Erststart auslösen.
- ui/ui_results.py setzt selected_job. ui/ui_assessment.py bevorzugt einen bestehenden Entwurf. Definiere getrennte Regeln für die allgemeine KI-Lasche und den expliziten Wechsel aus einer Recherche. Ein alter Startauftrag darf nie auf eine andere Auswahl übertragen werden.
- ui/ui_export.py verwendet zweimal «Excel herunterladen» und organisationen.xlsx. Prüfe eindeutige Aktions- und Dateinamen ohne private Profilnamen. Behalte je Ergebnisbereich einen direkten Download.
- ui/ui_results.py aktualisiert auch abgeschlossene Details regelmässig. Prüfe wiederholten Zeilenaufbau, Snapshot-Berechnung und vollständige Zustandsabfragen für Auswahllabels. Ermittle Messwerte vor einer Optimierung.
- Prüfe die Abhängigkeiten von Streamlit-Session-State, Widgets, Fragmenten, Worker-Sperren und CSS-Selektoren in app.py, ui/, design/ und den Tests. Unterscheide Darstellungsprobleme von fehlender Fachlogik.

**Entscheid A:** Nutzerwege, Prioritäten und Funktionsumfang bestätigen. Für Phase B insbesondere klären, welche Abweichungen vom bisherigen Navigationssystem als Entwurf untersucht werden dürfen.

## Phase B – Drei vergleichbare interaktive Designentwürfe

Erstelle drei eigenständige, lokal nutzbare Prototypen mit identischen fiktiven Datensätzen und denselben Kernaufgaben. Die vier Ansichten aus dem Vorbericht sind Ausgangsmaterial. Die Varianten müssen sich in Navigation, Anordnung und Arbeitsweise unterscheiden.

| Variante | Entwurfsidee | Zu prüfende Frage |
|---|---|---|
| A · Geführte Recherche | Vier klassische Hauptlaschen, vertikaler Fünfschritt-Assistent, kontextbezogene Folgeaktionen | Finden Erstnutzer ohne Erklärung zur ersten Excel-Datei? |
| B · Meine Arbeit | Gespeicherte Recherchen als Einstieg, hervorgehobene offene Arbeit, kompakte nächste Schritte | Finden Wiederkehrende den richtigen Teilstand schneller und sicherer? |
| C · Organisationsliste | Breite Tabelle mit Filtern und seitlicher Organisationsansicht, sichtbarem Recherche- und Profilkontext | Lassen sich mehrere Prüfhandlungen vergleichen, ohne die Position in der Liste zu verlieren? |

Zeige je Variante Einrichtung, Übersicht, neue Recherche, Fortschritt, Pause, Ergebnisliste, manuelle Ergänzung, Vereinsprofil, KI-Seite und Einstellungen. Simuliere leer, lädt, Erfolg, Fehler, unvollständig und veraltet an den relevanten Stellen. Keine echten Dienste. Kennzeichne Entwürfe und simulierte Aktionen. Beschreibe Rückwege und Tastaturbedienung.

**Gestaltungsrahmen**

- Wortmarke fundspace., Manrope und Inter mit lokalen Ersatzschriften, Navy, Primärblau, helle Arbeitsfläche, viel Weissraum und sparsame Statusfarben. Keine extern geladenen Ressourcen. Die aktuellen Grössen und Abstände als Ausgangspunkt dokumentieren.
- Zeige pro Zustand die wichtigste Aktion. Treffer, verarbeitete Registereinträge, gespeicherte Organisationen und Förderpotenzial sprachlich trennen. Bei 346 Treffern, Limit 120, 80 verarbeiteten Einträgen und 72 gespeicherten Organisationen müssen alle vier Werte erklärbar bleiben.
- Auf der KI-Einzelseite bei vorhandenen Ergebnissen Übersicht und Export zuerst, sonst Vorbereitung zuerst testen. Bei Rückkehr keinen Lauf starten. Lokale und externe Verarbeitung unmittelbar an der Startaktion kennzeichnen.
- Als Optionen testen: lokale Rechtsformsuche, Statusfilter, sortierbare Tabellen, feste Kopfzeilen, Spaltenbreiten, Detailpanel und dezente Übergänge. Drag-and-drop nur bei belegtem Nutzen und mit Tastaturalternative. Diese Ideen sind keine verbindlichen Produktfunktionen.
- Dokumentiere Farben, Typografie, Abstände, Komponenten, Fokus, Umbruch, Texte und Fehlerzustände der bevorzugten Variante. Keine zusätzlichen Dauerhinweise ohne Abgleich mit der freigegebenen Hinweisliste.

**Vergleich:** Prototypen mit denselben Aufgaben J1–J8 bewerten. Mit drei bis fünf Personen aus der Vereinsarbeit testen, sofern separat organisiert und freigegeben. Reihenfolge variieren. Erfolg ohne Hilfe, Zeit, Rücksprünge, falsche Liste, falsches Profil und unbeabsichtigte Starts festhalten. Fehlende Teilnehmertests offen ausweisen. Keine erfundenen Messwerte.

**Entscheid B:** Varianten mit Vor- und Nachteilen, Vorschau und begründeter Empfehlung vorlegen. Designrichtung und Umfang des technischen Nachweises vom Nutzer auswählen lassen.

## Phase C – Technischer Machbarkeitsnachweis und Architekturentscheid

**Leitfrage:** Welche Lösung erfüllt die bestätigten Nutzerwege mit vertretbarem Betriebs-, Sicherheits- und Wartungsaufwand? Vergleiche eine optimierte Streamlit-Version und React mit FastAPI anhand derselben Aufgaben. Ordne NiceGUI und PySide6 als Alternativen ein. Tauri bleibt eine spätere Option für ein eigenes Desktop-Fenster.

**Bevorzugter Kandidat zur Prüfung**

- React, TypeScript und Vite für die Oberfläche. Tailwind CSS, shadcn/ui, Lucide und TanStack Table jeweils nach Bedarf, Lizenz, Barrierefreiheit und Wartbarkeit bewerten. Keine pauschale Installationsfreigabe.
- Python/FastAPI als lokale Schnittstelle zu vorhandenen Services und SQLite. Prüfe, ob ausgelieferte statische Dateien ohne Node.js auf dem Zielgerät funktionieren. Windows-Start über `Installieren.bat` und `Starten.bat` erhalten.
- Wiederverwendung von services/, storage/, PDF-Verarbeitung, Export, Credential-Backends, Registerschutz und Bewertungsregeln durch Abhängigkeitsanalyse und Tests belegen. Trenne langlebige Auftragsdaten, flüchtige UI-Auswahl und explizite Startfreigaben. Keine Datenbankänderung voraussetzen.
- Dokumentiere Schnittstellen für Kataloge, Suche, Zählung, Start, Status, Pause, Fortsetzung, Profile, Bewertungsfreigabe, Ergebnis und Export. Beschreibe Eingaben, Fehler, Versionsprüfung und Schutz vor Doppelstarts. Nur beobachtende Statusabfragen dürfen automatisch laufen.

**Lokaler Schutz:** Nur Loopback, möglichst gleicher Ursprung für Oberfläche und API, zulässige Hosts und Origins begrenzen, zustandsändernde Aufrufe gegen fremde Webseiten absichern. Keine Secrets in Browser-Speicher, Antworten, Logs oder Exporten. Schlüsselbund auf dem Server verwenden. Fremdtexte als Text rendern. Prozessende, zweite Instanz, Portkonflikt, Browser-Refresh und mehrere Tabs prüfen. Keine parallelen Schreiber mit der bestehenden Anwendung.

**Versuchsaufbau nach Freigabe:** Isolierte Testdatenbank, simulierte Quellen und gesperrte echte HTTP-Übertragungen zu externen Diensten. Einen durchgängigen Weg von Gemeinden bis Excel einschliesslich Pause und Wiederaufnahme umsetzen. Übergabe A → B und Anzeige gespeicherter KI-Ergebnisse prüfen. Mit 100, 1’000 und 10’000 synthetischen Organisationen Startzeit, Listenöffnung, Filterreaktion, Speicherbedarf, Datenzugriffe im Leerlauf und Exportdauer vergleichen. Testgerät und Wiederholungen protokollieren.

**Entscheid C:** Architekturentscheid mit Messwerten, Risiken, Installationsaufwand, Abhängigkeiten, Rückfallplan und Aufwand je Teilpaket vorlegen. Migration nur empfehlen, wenn belegte Vorteile die Mehrkosten rechtfertigen. Bei unzureichendem Nachweis Streamlit weiterführen und gezielte Verbesserungen priorisieren.

## Phase D – Schrittweise Umsetzung nach Technologieentscheid

Der Nutzer hat am 13. Dezember 2026 den Wechsel zu React/FastAPI ausdrücklich freigegeben. Der erste Umsetzungsschritt und seine Grenzen sind in [44D](frontend/44D_Beginn_Frontend_Migration.md) dokumentiert.

1. Freigegebenes Designsystem und Navigation aufbauen. Bestehende Version als funktionsfähigen Rückweg erhalten. Bei Verbleib auf Streamlit die gleichen Nutzerwege dort verbessern.
2. Recherchekontext, Pausenstatus und Exportbezeichnungen zuerst korrigieren. Anschliessend Einstieg, Einrichtung, Assistent, Fortschritt, Suche und manuelle Ergänzungen übernehmen.
3. Profile, Einstellungen, Anbieterwahl und KI-Einzelseite mit Historie, Prüfhandlungen und Export abdecken. Optionale Erweiterungen nur im bestätigten Umfang übernehmen.
4. Funktionsmatrix mit Nachweisen vervollständigen. Windows-Installation und -Start, Update mit Sicherung und Rückkehr zur bisherigen Version an Testkopien durchführen. Linux darf als Testhost dienen, ist aber keine unterstützte Laufzeitplattform. Niemals zwei Versionen gleichzeitig auf denselben aktiven Bestand schreiben lassen.
5. Erst nach bestätigter Funktionsgleichheit und ausdrücklicher Abnahme über die Ablösung von Streamlit entscheiden. Keine automatische Entfernung des alten Frontends, keine vorweggenommene Versionsnummer oder Produktivfreigabe.

## Verbindliche Prüf- und Abnahmeliste für die Umsetzung

| Prüfung | Erwarteter Nachweis |
|---|---|
| Navigation und Auswahl | Zurück, direkte Schritte, Refresh und Doppelklick verursachen keine externen Starts. Veraltete Bestätigungen sind gesperrt. Wechsel A → B, gelöschte Auswahl und Profilwechsel geprüft. |
| Register und Persistenz | Alle Registeraufrufe über request_control.send. Manuelle Zählung, Wartezeit, Retry-After, 429/503, Unterbruch, Speicherfehler und Neustart simuliert. Persistenz vor Fortschritt, keine automatische Fortsetzung. |
| Bewertungen | Drei fachliche Kategorien und drei technische Zustände getrennt. Bei Abklärung konkrete Prüfhandlung. Keine Scores, Umdeutung alter Ergebnisse oder automatische Neubewertung. Regel-, Modell-, Daten- und Profilversion geprüft. |
| Anbieter | Ollama als lokale Voreinstellung. Bei OpenAI Vorschau, Kosten, Trainingshinweis und höchstens zehn Anfragen pro bestätigtem Lauf. Keine automatische Wiederholung kostenpflichtiger Anfragen, kein Anbieterwechsel im Hintergrund. |
| Excel | Je Bereich ein Download. Sechs sichtbare Nutzspalten, vollständiger konsistenter Stand, Herkunft, Teilstand, Formelschutz, korrekter Profilbezug und Prüfhandlung. Bei Fehler keine veraltete Datei anbieten. |
| Bedienbarkeit | Schmale Fenster, Full HD, QHD, 4K und 100/200 % Zoom. Tastatur, Fokus, lange Namen, leere Listen, Fehler und Umbruch im echten Browser. Kontrast Text mindestens 4,5:1, Fokus und Eingaberahmen mindestens 3:1. |
| Plattform | Windows-Installation, lokaler Start, Beenden, Wiederöffnen, Credential Manager und Update separat protokollieren. macOS-/Linux-Launcher und -Credential-Backends sind nicht Teil des Produktumfangs. Keine externen Schriften oder Laufzeit-CDNs. |
| Praxistest | Richtige Recherche und richtiges Profil vor jedem Start, keine unbeabsichtigten externen Starts. Fehler und nicht ausgeführte Fälle einzeln ausweisen. |

**Übergabeformat je Phase:** Ergebnisdateien und Einstiegspunkt, Änderungsumfang, Prüfumgebung, Soll/Ist je Test, offene Punkte, empfohlene Entscheidung und nächste Freigabe. Technische Checkpoints gemäss docs/11, sofern ein Repository vorliegt. Ein Konzept oder Prototyp ist keine Release-Abnahme.
