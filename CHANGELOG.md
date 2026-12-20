# Fundspace – Änderungsverlauf

[Handbuch](docs/README.md) · [Meilensteine](docs/Historie.md) · [Entwicklungsregeln](AGENTS.md)

## Unveröffentlicht

- Die Bewertungsübersicht zeigt bei unbewerteten Recherchen eine kurze Meldung und bei vorhandenen Ergebnissen drei Zeilen mit Balken. Veraltete und fehlgeschlagene Bewertungen erscheinen nur bei Bedarf.

- Das Fundspace-Logo öffnet die Startansicht «Meine Recherchen», auch aus dem Archiv. Wortmarke und blauer Punkt bleiben zusammen.

### Verständlichere Texte in Fundspace

- Vereinsprofile erklären, was ins Bewertungs-PDF gehört. Uploadfehler nennen den Grund und die nächste Handlung.
- Die KI-Bewertung nennt den Grund, wenn ein Lauf noch nicht starten kann. Sie erklärt die Bewertungsstufen, den OpenAI-Umfang und den Excel-Export.
- Recherche, Karte, Einrichtung und Einstellungen verwenden klarere Begriffe. Ergebnisansichten unterscheiden Laden, leere Listen und Fehler. Fehlermeldungen beziehen sich auf die jeweilige Aktion.
- TypeScript, Frontend-Build und fünf React-Tests bestanden. Chromium prüfte sechs Ansichten mit simulierten Daten bei sieben Fensterbreiten sowie die Lade-, Fehler-, Leer- und Ergebniszustände der KI-Bewertung. Python-Syntax geprüft; pytest war nicht verfügbar.

### Ein Bewertungs-PDF je Vereinsprofil

- Vereinsprofile verwenden ein kurzes PDF für die KI-Bewertung. Ein Hinweis erklärt, was hineingehört. Ist das PDF zu lang, bittet Fundspace beim Upload um eine kürzere Fassung.
- Bei Profilen mit mehreren PDFs kann eines ausgewählt oder ein neues hochgeladen werden. Frühere Versionen und Dateien bleiben gespeichert.

### Sichtbare Rechercheaktionen · 19.12.2026

- Die verfügbaren Aktionen stehen rechts neben den Rechercheangaben in gleich breiten Schaltflächen. Pause oder Fortsetzung, Excel, KI-Bewertung, manuelle Ergänzung und Archivieren sind unmittelbar erreichbar. Bei schmalen Fenstern ordnen sie sich unter den Rechercheangaben an.

### Sichtbare Navigation beim Scrollen · 19.12.2026

- Die Kopfzeile mit Logo, Bereichsnavigation und Seitenverlauf bleibt beim Scrollen am oberen Fensterrand sichtbar. Ihr Hintergrund deckt den vorbeiziehenden Inhalt ab.

### Aktionen in der Recherche · 19.12.2026

- «Recherche als Excel exportieren» steht bei der Organisationssuche. Die Abrufsteuerung und KI-Bewertung bleiben oben, seltenere Aktionen unter «Weitere Aktionen».
- «Teilstand» wird in der Rechercheübersicht und Detailansicht nicht mehr als Statuswort gezeigt. Konkrete Hinweise zum Abrufumfang und die Kennzeichnung im Excel-Export bleiben erhalten.

### Logoanimation · 19.12.2026

- Die drei Logoebenen erscheinen im Abstand von ungefähr einer Sekunde und verschwinden danach einzeln in derselben Reihenfolge. Der Ablauf wiederholt sich. Die Einstellung für reduzierte Bewegung zeigt das Logo statisch.

### Kompakte Rechercheliste und direkte Ergebnisansicht · 19.12.2026

- Eine Tabellenzeile öffnet direkt die Organisationen. Die Suche findet auch Gemeinden und Rechtsformen, die in der Übersicht nur zusammengefasst erscheinen. Seitenverlauf, Sortierung, Archiv und Seitennummer bleiben beim Zurückgehen erhalten.
- Suchkriterien und Abrufdetails lassen sich aufklappen. Die Hauptaktion richtet sich nach dem Abrufstatus. Unter «Weitere Aktionen» stehen unter anderem manuelle Ergänzungen und Archivieren zur Verfügung.
- Die Recherche zeigt vier Ergebnisfelder und kürzt lange Zwecktexte nur in der Ansicht. KI-Bewertungen und Excel behalten ihre sechs Spalten.
- Offline bestanden sind TypeScript, Vite, fünf React-Tests mit synthetischen Daten, zusätzliche Karten- und Verlaufsprüfungen sowie ein direkter Test der Python-Funktionen mit temporärer SQLite-Datenbank und Excel-Export. Vite meldet die Grösse des separaten Kartenmoduls. Die React-Tests laufen im Frontend mit `node --test research.test.mjs`.
- In der Linux-Umgebung fehlen pytest, Playwright und ein Browser. Die vollständige Python-Suite, der FastAPI-HTTP-Test, visuelle Browser-, Tastatur-, Zoom- und Windows-Prüfungen stehen aus. Keine Live-Register- oder Modellabfragen.

### Rechercheliste und Archiv · 19.12.2026

- Das Recherchejournal ist die Standardansicht. Es gruppiert laufende und pausierte Recherchen sowie den Monatsverlauf und zeigt die ausgewählte Recherche in einer Vorschau. Sortierung, Karte und 25 Recherchen pro Seite bleiben verfügbar.
- Bei HTTP 405 erklärt die Archivaktion, dass die laufende Serverversion die Funktion nicht unterstützt. Die Auslieferung umfasst den passenden Archivendpunkt und Frontend-Build.
- Erledigte Recherchen und manuelle Listen können archiviert und wiederhergestellt werden. Der Archivstatus wird in SQLite gespeichert.
- Regulär beendete Abrufe heissen «Erledigt». Beim Erreichen des gewählten Umfangs erklärt ein Hinweis den Teilstand.
- TypeScript, Vite-Build und ein direkter SQLite-Test für Archivierung und Wiederherstellung bestanden. Die pytest-Suite konnte ohne installiertes pytest nicht ausgeführt werden. Browser- und Windows-Abnahme offen.

### Navigation, Bedienelemente und Fenstergrössen · 19.12.2026

- Die Kopfzeile bietet einen lokalen Verlauf mit Zurück und Vor. Er führt zu früheren Ansichten, Gemeinden auf der Karte und Ergebnissen. Die Ergebnislisten haben eine eigene Seitennavigation. Gültige, zuvor erreichte Assistentenschritte sind erneut direkt anwählbar.
- Suche und Statusfilter sind gruppiert. Die Aktionsreihen folgen der Tastaturreihenfolge. Breite Fenster nutzen mehr Platz. Bis 1’120 CSS-Pixel Breite erscheinen die sechs Ergebnisfelder als beschriftete Blöcke.
- TypeScript, Vite und lokale React-Prüfungen für Navigation, Assistent, Karte und Ergebnisse bestanden. Vite meldet weiterhin die Grösse des separat geladenen Kartenmoduls. Rechnerisch geprüft wurden unter anderem weisse Schrift auf Aktionsblau (5,86:1) und Fokus auf Aktionsblau (3,79:1).
- Browser-, Tastatur-, Zoom- und Windows-Prüfung offen. Browser und pytest fehlen in dieser Linux-Umgebung. Keine Live-Register- oder Modellabfragen.

### Lokale Recherchekarte und Logo · 19.12.2026

- Die dritte Ansicht unter «Meine Recherchen» ordnet gespeicherte BFS-Nummern den Gemeindegebieten zu. Sie gruppiert nahe Orte und zeigt gemeinsame Recherchen, Mehrfachbelegungen, Abdeckung und fehlende Zuordnungen. Die lokale API liefert dafür pro Gemeinde Kennung, Name und Kanton.
- Vereinfachte Vektordaten ©swisstopo aus swissBOUNDARIES3D 01/2026 und swissTLMRegio 2026. Die Karte wird beim ersten Aufruf separat geladen. Die Logoanimation beginnt alle zehn Sekunden erneut und respektiert reduzierte Bewegung.
- Offline unter Linux geprüft mit TypeScript, Vite, React-Rendering, synthetischen Zuordnungen und temporärer SQLite-Datenbank. Alle 2’110 Markierungen liegen im jeweiligen vereinfachten Gemeindegebiet. Vite meldet die Grösse des separaten Kartenmoduls (rund 819 kB). Pytest fehlt. Browser-, Tastatur- und Windows-Prüfung ausstehend. Keine Register- oder Modellabfragen.

### Entwurf J «Mappen» · 19.12.2026

- Dunkle Oberfläche mit oberer Navigation, einmaliger Logoanimation und Systemangaben am Seitenende in allen Bereichen. Die Mappen sind nach Status gruppiert. Die Listenansicht übernimmt Suche und Filter.
- Der Assistent zeigt Gemeinden und Rechtsformen in einer Spalte mit eigener Auswahlübersicht. Er unterstützt einen begrenzten oder vollständigen Umfang und direkte Korrekturen vor dem Start.
- Die Rechercheübersicht der lokalen API liefert die gespeicherte Trefferzahl für die Fortschrittsanzeige. Ältere Recherchen ohne Trefferzahl zeigen einen Strich.
- Offline unter Linux geprüft mit TypeScript, Vite, React-Rendering und simulierten Zähl- und Startaktionen sowie einer isolierten SQLite-Prüfung der Übersicht mit und ohne Trefferzahl. Pytest fehlt in der Linux-Umgebung. Browserprüfung einschliesslich Tastatur, Zoom und Animation sowie Windows-Abnahme stehen aus. Keine Live-Register- oder Modellaufrufe.

### Recherchegalerie und Liste · 14.12.2026

- **Auswahl für morgen · 15.12.2026** – Die Nutzerin wählt Entwurf **C «Fokus»** aus dem Vergleich in `designvarianten/Fundspace-Vergleich.html`. Das ist eine Entwurfspräferenz, noch keine Freigabe zur Implementierung. Morgen den Entwurf C gemeinsam konkretisieren und offene Punkte vor Änderungen klären. C zeigt links eine Rechercheliste, rechts den ausgewählten Recherchefortschritt und darunter Organisationen mit direktem Export und Bewertungszugang. Vorschauen: `designvarianten/C.png`.
- Die Galerie ist die neue Startansicht. Die kompakte Liste übernimmt Suche und Statusfilter beim Wechsel. Jede Recherche erhält aus ihrer Kennung ein lokal erzeugtes geometrisches Muster. Die 36 Kombinationen aus Farbe und Form können sich wiederholen. Die Navigation steht links, bei schmalen Fenstern oben. Die fünf Schritte im Assistenten stehen über dem Arbeitsbereich.
- Muster reagieren auf Maus und Tastatur. Unterstützte Browser animieren den Wechsel zwischen Galerie und Liste. Bei reduzierter Bewegung entfallen die Animationen. Ein Text zeigt den Status auch während laufender Abrufe und Bewertungen.
- 305 Python-Tests bestanden mit einer Starlette-Warnung zum httpx-Testclient. TypeScript und Vite-Build bestanden. Chromium prüfte beide Ansichten bei 320 CSS-Pixeln, die Einstellung für reduzierte Bewegung, Tastaturbedienung, Entwurf, Ladefehler, Pause und Fortsetzung, Modellwechsel, simulierte OpenAI-Bewertung und Excel-Download. Ein weiterer Offline-Lauf mit synthetischen Daten prüfte alle fünf Schritte, Filter, lange Namen sowie leere Listen bei elf Fenstergrössen von 320 bis 3840 CSS-Pixeln.
- Prüfung unter Linux mit simulierten Diensten. Für 200 % Zoom wurden entsprechende CSS-Fenstergrössen verwendet. Die praktische Windows-Abnahme mit echtem Browserzoom sowie Live-Register- und Modellprüfungen bleiben offen.

### Erster Oberflächenentwurf · 14.12.2026 · abgelöst

- Eine gemeinsame Navigation führt zu allen vier Bereichen. Die Startseite zeigt eine lokal eingebundene Alpenillustration, die Aktion für eine neue Recherche und die gespeicherten Recherchen mit Suchfeld und Statusfilter. Schmale Fenster zeigen die Einträge untereinander.
- Der Assistent zeigt erreichte Schritte und die aktuelle Auswahl. Angefangene Auswahlen lassen sich im selben Tab fortsetzen oder zurücksetzen. Mit der Tastatur können lange Listen übersprungen werden. Die Detailseite, KI-Bewertungen, Vereinsprofile und Einstellungen verwenden gemeinsame Formularelemente, Symbole und Statusfarben mit Text.
- Unter Linux bestanden 305 Python-Tests mit einer Starlette-Warnung zum httpx-Testclient, die TypeScript-Prüfung und der Vite-Build. Der erweiterte Chromium-Test bestand mit synthetischen Daten für schmale Einträge, Tastatur, Entwurf, Ladefehler, Pause und Fortsetzung, Modellwechsel, simulierte OpenAI-Bewertung und Excel-Download.
- Ein zusätzlicher Browserlauf prüfte alle fünf Schritte, die erneute Zählsperre nach Auswahländerung, leere und gefüllte Listen sowie lange Ortsnamen in elf Fenstergrössen von 320 bis 3840 CSS-Pixeln. Die Seitenbreite blieb innerhalb des Fensters. Für 200 % wurden die entsprechenden CSS-Fenstergrössen simuliert. Die praktische Windows-Abnahme mit echtem Browserzoom sowie Live-Register- und Modellprüfungen sind für diese Fassung offen.

### Frontend-Struktur

- Der React-Einstieg bindet die Anwendung ein. API-Transport und Excel-Download, Anwendungszustand und Ladeeffekte, Navigation, Seitenansichten sowie gemeinsame UI-Komponenten liegen in eigenen Modulen. Der ausgelieferte Vite-Build wurde neu erstellt.
- Offline geprüft mit temporären Abhängigkeiten unter `/tmp`. 305 Python-Tests bestanden, mit einer Starlette-Warnung zum Testclient mit httpx. TypeScript einschliesslich Prüfung ungenutzter Deklarationen und der Vite-Build bestanden. Der bestehende Chromium-Test bestand mit synthetischen Daten für unabhängige Ladefehler, Pause und Fortsetzung, Modellwechsel, OpenAI-Bestätigung, Excel-Download, Tastaturfokus und Reflow bis 320 CSS-Pixel. Ein zusätzlicher Chromium-Lauf mit gesperrten externen Browseranfragen prüfte Full HD, QHD und 4K sowie die zu 200 % Zoom entsprechenden CSS-Viewports ohne horizontale Seitenüberläufe. Windows, Live-Register und echte Modellinferenz wurden für diesen Umbau nicht erneut geprüft.

### Arbeitssitzung · 14.12.2026

- **Korrigiert** – API-Ladefehler in der React-Oberfläche blockieren nicht mehr die übrigen unabhängigen Bereiche. Erfolgreiche Antworten bleiben sichtbar; fehlgeschlagene Bereiche werden benannt. Ergebnisliste und Bewertungsübersicht laden ebenfalls unabhängig.
- **Korrigiert** – Bei 200 % Zoom und schmalem Fenster konnten Seitenaktionen die Seite horizontal verbreitern. Karten und Tabellen begrenzen jetzt ihre Mindestbreite; Aktionen dürfen umbrechen.
- **Abgenommen und bereinigt** – Die Nutzerin hat am 14.12.2026 die praktische Abnahme der React-Anwendung und Migration bestätigt. Danach wurden der Streamlit-Einstieg, dessen Oberfläche, Konfiguration, spezifische Tests und Abhängigkeit entfernt. Reine Auswahl-, Status- und Fehlermeldungshelfer liegen nun bei den Services.
- **Geprüft** – Nach dem Entfernen der Streamlit-spezifischen Tests 305 Python-Tests bestanden mit temporärer Umgebung unter `/tmp/fscheck`; Ruff (F, B012, B023), TypeScript und Vite-Build bestanden. Der reproduzierbare Offline-Browserlauf in `scripts/qa_browser_offline_server.py` und `scripts/qa_browser_offline.cjs` bestand für Ladefehler, Pause/Fortsetzung, Modellwechsel, OpenAI-Bestätigung, synthetische Bewertung, bewerteten Excel-Download, Tastaturfokus sowie Reflow bei 100 % (1440, 960, 390 und 320 CSS-Pixel) und 200 % (640 CSS-Pixel). Die exportierte Arbeitsmappe hatte sechs sichtbare Spalten und die synthetische Bewertung «Geeignet». Es traten keine Browserfehler oder horizontalen Seitenüberläufe auf. Debian-Bibliotheken wurden ausschliesslich nach `/tmp/fs-libs` entpackt und Chromium per `LD_LIBRARY_PATH` gestartet; keine Systeminstallation. Keine Register- oder OpenAI-Liveaufrufe.
- **Zusatzprüfung** – 85 gezielte Plattform-, Migrations-, Datenbank-, Projektstruktur-, Start- und Release-Workflowtests bestanden. Auf dem Linux-Host sind weder Wine noch PowerShell, CMD, WSL oder eine Windows-VM verfügbar. Credential-Manager-Verhalten ist automatisiert mit einem simulierten Windows-Backend geprüft; die Nutzerin hat die praktische Windows-Abnahme separat bestätigt.
- **Damals offen** – Die Aufteilung von `main.tsx` wurde im separaten Architekturpaket «Frontend-Struktur» umgesetzt. Keine Live-Registerabfragen oder kostenpflichtigen Aufrufe.

### Übergabe für die nächste Sitzung · 13.12.2026

**Startsatz für morgen**
«Lies AGENTS.md und die Übergabe im CHANGELOG.md. Setze den Clean-Code-Review von Fundspace am letzten Git-Checkpoint fort. Behebe belegte Fehler, teste offline und dokumentiere die Ergebnisse.»

- **Erledigt** – Detailnavigation, Profil- und Rechercheauswahl, veraltete Suchergebnisse, Ollama-Modellprüfung, Bindung des KI-Starts an die Vorschau, parallele Auftragsstarts und einheitliche Teilstandskennzeichnung korrigiert. Zusätzliche Datenbankabfragen je Recherche entfernt. React-Code formatiert und ungenutzten Python-Code bereinigt.
- **Geprüft** – 388 Python-Tests bestanden, eine Warnung zum Starlette-Testclient mit httpx. TypeScript, Vite-Build und Ruff (F, B012, B023) bestanden. Chromium mit temporärer SQLite-Datenbank, synthetischem PDF und simulierten Register- und KI-Diensten erfolgreich für Öffnen, Suche, Excel-Download, Profilanlage, lokale Bewertung, Einstellungen und Rechercheassistent. Linux-Testaufbau unter /tmp/fscheck und /tmp/fs-tools ist temporär.
- **Inzwischen erledigt** – Die Aufteilung von `main.tsx` ist unter «Frontend-Struktur» dokumentiert.
- **Erledigt am 14.12.2026** – Praktische Abnahme bestätigt; Streamlit-Rückweg danach entfernt. Die damaligen offenen Browser- und Migrationsprüfungen sind im aktuellen Sitzungsprotokoll dokumentiert.

### Anwendung

- `Starten.bat` startet unter Windows die React-Oberfläche mit FastAPI auf `127.0.0.1:8501`. Nach bestätigter praktischer Abnahme ist der frühere Streamlit-Rückweg entfernt. Die Startskripte und Passwortspeicher für macOS und Linux entfallen. Der Windows-Datenordner und bestehende Zugangsdaten bleiben kompatibel.
- «Meine Recherchen» ist der Einstieg. Gespeicherte Listen lassen sich durchsuchen und nach Status filtern. Die Detailansicht zeigt Fortschritt und Ergebnisse in Seiten zu 50 Einträgen. Nach einem Neustart lässt sich die Recherche manuell fortsetzen.
- Im Assistenten sind Gemeinden und Rechtsformen durchsuchbar. Filtern erhält die Auswahl und löst keinen Registerabruf aus.
- Beim Wechsel zwischen Anlegen und Bearbeiten eines Vereinsprofils setzt sich das Formular zurück. KI-Auswahl, Fortschritt, Ergebnisse und Excel-Export stehen auf einer Seite.
- Neben Ollama ist OpenAI optional verfügbar. Vor dem Start erscheinen Umfang, Datenübermittlung, Kostenhinweis und der Hinweis auf sensible Daten. Der PDF-Text bleibt ausgeblendet. Pro bestätigtem Lauf sind höchstens zehn OpenAI-Anfragen möglich.

### Prüfstand

Der Nutzer hat den Windows-Start bestätigt. Beim Wechsel auf Windows als einzige Laufzeitplattform bestanden 384 Python-Tests. TypeScript-Prüfung und Vite-Build waren im Zuge der Umstellung erfolgreich. Die technischen Stände sind unter `99188a6`, `5dc3c59`, `33ad31a` und `a77b799` verfügbar.

Die praktische Abnahme der Nutzerwege und Migration wurde am 14.12.2026 von der Nutzerin bestätigt. Die dokumentierte Linux-Prüfung deckte Tastatur, Zoom, Recherche, Bewertung und Excel mit simulierten Diensten ab. Echte Register- und Modellprüfungen sind keine Offline-Abnahme und wurden nicht ausgeführt. Der frühere Browserstart auf dem Linux-Testhost scheiterte an der fehlenden Bibliothek `libnspr4.so`; später wurde Chromium mit Bibliotheken unter `/tmp` erfolgreich betrieben.

### Dokumentation

- Das Handbuch und die kurze Historie bilden die Dokumentation der aktuellen Anwendung. Die drei unveränderten KI-Referenzdateien liegen unter `tests/fixtures/assessment/`. Die Pfade im Prüfskript und im zugehörigen Test wurden angepasst.
- Die Entwicklungsregeln sind nach Aufgaben gegliedert. Frühere Zwischenstände und ausführliche Prüfprotokolle bleiben im lokalen Git-Verlauf verfügbar.

## Frühere technische Stände

| Stand | Wesentliche Änderung |
|---|---|
| v0.9.22-rc.2 | Drei qualitative Kategorien und eine konkrete Prüfhandlung bei Abklärungsbedarf. Frühere Bewertungen bleiben erhalten. Fachliche Modellabnahme offen. |
| v0.9.21-rc.2 | Prüfungen der Modellidentität, Profiländerungen und Recherchefortschritte korrigiert. Die Sicherheitsabnahme der Abhängigkeiten (SEC-01) blieb offen. |
| v0.9.20-rc.2 | Datenbankprüfung auf gespeicherte JSON-Inhalte erweitert und Profilversionen gegen Überschreiben geschützt. |
| v0.9.17 bis v0.9.17-rc.2 | SQLite nach geprüfter Sicherung aktiviert. Unveränderte, erfolgreich übernommene Altdateien werden nach Prüfung aus dem aktiven Ordner entfernt. |
| v0.9.8 bis v0.9.15 | Registerzugriffe serialisiert, Abrufabstände je Recherche und lokale Modellauswahl eingeführt. |
| v0.8.0 bis v0.9.7 | Regionale Registerrecherche auf LINDAS ausgerichtet und profilbezogene Bewertungen vom Registerexport getrennt. |
| v0.7.9 | Letzte dokumentierte finale Benutzerabnahme am 28. November 2026. |

## Vollständige frühere Einträge

`git show 216553a:CHANGELOG.md` zeigt alle Einträge vor der Konsolidierung. Die darin genannten nummerierten Unterlagen sind mit ihren damaligen Pfaden im Git-Stand `b8ea804` erhalten.
