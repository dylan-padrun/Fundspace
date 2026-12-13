# UI/UX Design System – Fundspace 0.7.9

Ziel: verständliche lokale Recherche ohne technische Vorkenntnisse.

- Navigation #16243A, Primäraktion #2563EB, Hintergrund #16243A, Karten #FFFFFF, Text #182230, Sekundärtext #64748B.
- Erfolg #15803D, Warnung #B45309, Fehler #B91C1C; Status immer auch in Textform.
- Abstände am 8-px-Raster orientieren; Kartenradius 12 px; Bedienelemente möglichst mindestens 44 px hoch.
- Eine Hauptaktion pro Aufgabe, Zurück links und Weiter rechts; sichtbarer Tastaturfokus.
- WCAG 2.2 AA als Ziel, nicht als geprüfte Konformität.
- Native Streamlit-Elemente bevorzugen, CSS sparsam einsetzen; Browserdarstellung prüfen.

## Markenidentität und Typografie
- Produktname Fundspace; Wortmarke fundspace. (blauer Punkt #60A5FA), Untertitel Intelligente Geldgebersuche.
- Manrope ExtraBold 32 px für die Wortmarke; Inter 28 px Bold Seitentitel, 24 px Semibold Wizard, 20 px Semibold Abschnitt, 16 px Regular Text, 14 px Medium Buttons, 14 px Regular Tabellen, 14 px Hilfetext.
- Lokalen Schriftcache bevorzugen; bei fehlendem Manrope oder Inter auf Systemschriften zurückfallen. Keine externen Schriftabrufe zur Laufzeit. Tabellen- und Browserdarstellung noch praktisch prüfen.

## Schriften ab v0.6.1
Installieren.bat bezieht Inter und Manrope samt OFL-1.1-Lizenzhinweisen einmalig aus dem offiziellen Google-Fonts-Repository (github.com/google/fonts). Lokaler Cache: font-cache/ im Projekt-Hauptordner; nicht im Git oder Release enthalten. Kein externer Schriftabruf während der Nutzung. Bei fehlendem Cache greift die Anwendung auf lokal installierte Schriften bzw. Segoe UI/Arial zurück. Der Bezug benötigt Internet während der Installation; die Quelle verwendet den aktuellen main-Stand und ist nicht versionsgepinnt. Browser- und Windows-Test ausstehend.

## Layout und verständliche Kommunikation ab v0.7.1
- Inhaltsbereich maximal 960 px inklusive Seitenabständen; 24 px seitlicher Innenabstand. Abstandsskala 4/8/16/24/32/48 px: eng zusammengehörig / Label und Feld / Formularelemente / Inhaltsgruppen / Abschnitte / Seitenbereiche. Native Streamlit-Abstände bleiben dort bestehen, wo eine sichere Anpassung nicht möglich ist.
- Verbundener Stepper mit nummerierten Kreisen, Status in Textform und aktuellem Schritt (aria-current). Erreichte Schritte über native Schaltflächen erreichbar; Zurück/Weiter ausserhalb der Inhaltskarten.
- Karten nur für fachlich zusammengehörige Inhalte, Erklärungen vor Entscheidungen. Suchkriterien in Umfang und Bestätigung sichtbar.
- Technische Vorkenntnisse nicht voraussetzen, Anwender als kompetent behandeln. Fachbegriffe beim ersten Auftreten erklären, Datenquelle und Zweck der Aktion nennen, Grenzen und mögliche Abweichungen offenlegen. Keine Zusage einer vollständigen Registerabdeckung.
- LINDAS zählt unterschiedliche Registerkennungen; Zefix liefert Details erst nach Bestätigung. Verarbeitete Einträge sind nicht zwingend gespeicherte Organisationen. Förderbewertung ist separat und freiwillig.

## Reduzierte Farbpalette ab v0.7.2
Navy #16243A, Blau #2563EB, Hilfe #F4F6FA, Weiss #FFFFFF; neutrale Schiefergrautöne #475569 für gesperrte Kopfzeilen und #64748B für Sekundärtext auf Weiss. Keine dekorativen Zusatzfarben. Bestehende Logo- und Statusfarben bleiben funktional. Kartenkopfzeilen mit weisser Schrift und 12 px Radius; Hilfe hellgrau mit 4 px blauem Akzent. Zentrale CSS-Klassen und HTML-Helper in src/fundspace/design/visual_system.py. Native Widgets bleiben erhalten.

## Application Shell v0.7.5 (historisch; ersetzt durch v0.7.6)
- Ebene 1: #E2E8F0 (Anwendungshintergrund). Ebene 2: #16243A (Navy-Arbeitsfläche mit 16 px Radius und dezentem Schatten). Ebene 3: #FFFFFF (Inhaltskarten mit 12 px Radius). #F4F6FA bleibt für Hilfeflächen. Kein weiterer dekorativer Farbton.
- Navy-Rahmen enthält Seitentitel, Stepper, Inhaltskarten und Navigation. Titel weiss, sekundäre Texte #CBD5E1. In weissen Karten Text #182230 und Hinweise #475569; Blau #2563EB für Aktionen und aktive Kopfzeilen, nicht für normalen Text auf #E2E8F0.
- Desktop: 32 px Innenabstand von Arbeitsfläche und Kartenkörpern; 32 px zwischen unabhängigen Abschnitten, 24 px zwischen Inhaltsgruppen, 8 px in engen Feldgruppen. Bei schmalen Fenstern bis 700 px auf 16 px Padding, 16 px Gruppierung, 24 px Abschnittsabstand reduzieren. Maximale Seitenbreite 960 px beibehalten.
- Typografie: Fliesstext 16 px, Zeilenhöhe 1,6; Überschriften der Karten 20 px semibold, ergänzende Hinweise 14 px. Kopfzeile bündig zur weissen Karte, kein redundanter aktiver Untertitel bei einzelnen Aufgaben.
- `visual_system.py` verwaltet die Komponenten und CSS zentral. Native Container mit eindeutigen Schlüsseln umschliessen echte Streamlit-Widgets. `section()` trennt Kopfzeile und Körper; alle Seiten verwenden `workspace()`. Ein Teil der Widget-spezifischen Abstände und internen DOM-Selektoren bleibt Streamlit-abhängig.
- Navigation innerhalb des Navy-Rahmens separat mit Trennlinie, Zurück links und Weiter rechts; Fokus und deaktivierte Zustände müssen sichtbar sein. Hilfetext und Eingaben sind separate Gruppen. Browser-Test bei Desktopbreite, schmalem Fenster und Zoom erforderlich.

## Full Navy & Fluid Layout ab v0.7.6 (massgebend)
- Navy #16243A durchgehend auf Sidebar, App-Hintergrund, Header und Arbeitsfläche; kein zusätzlicher äusserer Arbeitsrahmen. Weiss #FFFFFF für Inhalte, Blau #2563EB für Aktionen, #CBD5E1 für Sekundärtexte auf Navy. #475569 für Trennlinien, #334155 für Hover/gesperrte Navigation, #F4F6FA für Hilfe. Statusfarben nur funktional.
- `visual_system.CSS` ist führend; native helle Theme-Konfiguration bleibt für Widgets und Popover erhalten. Keine globale 960-px-Begrenzung. Hauptbereich über die verfügbare Breite mit 24–48 px Seitenabständen (16 px bei schmalem Fenster). 32 px Kartenpadding, 24 px Gruppenabstand, 32 px Abschnittsabstand. Titel/Stepper auf Navy. Tabellen weiterhin volle Containerbreite.
- `split()` in `visual_system.py`: native Spalten in einem gekennzeichneten Container, bei Arbeitsbreite bis 860 px stapeln. Die damalige Spaltengestaltung des Wizards wird ab v0.7.9 durch die vertikale Führung ersetzt (siehe unten). Durchsuchbare Rechtsformauswahl unverändert; keine langen Checkbox-Raster. Text nicht künstlich strecken.
- `ui_sidebar.py`: Logo/Untertitel, getrennte Gruppen Recherche und Verwaltung mit gleich ausgerichteten Icons, aktive Schaltfläche blau, sichtbare Hover- und Fokuszustände, Systemstatus/Version als unterer Bereich. Sidebar ca. 260 px auf grossen Fenstern; native Kollapsfunktion erhalten. Hinterlegter Zefix-Zugang ist keine geprüfte Verbindung. Bei kleiner Höhe Status erreichbar durch Scrollen.
- Native Navigation und Formulare erhalten. Weiter rechtsbündig, Zurück links. Browserprüfung der CSS-Selektoren, Sidebar-Position, Popover, Formularumbruch und Tabellen bei 1920×1080, 2560×1440 und 3840×2160 sowie schmalen Fenstern und Zoom. Keine Behauptung einer geprüften Auflösung ohne tatsächlichen Browser-Test.

## Proportionen ab v0.7.7 (massgebend)
- Grössentokens zentral in `design/sizing.py`; Seitentitel 32 px, Wortmarke 32 px, Kartenkopfzeile 20 px, Navigation, Feldlabel und Fliesstext 16 px, Hinweise 14 px, Hilfeinhalt 16 px, Metadaten 12 px. Zeilenhöhe 1,6.
- Sidebar 280 px (Desktop), Padding 24 px, Icons 20 px, native Aktionen/Eingaben mindestens 48 px. Systemstatus/Version durch flexibles Containerlayout unten, bei geringer Höhe scrollbar. Position im Browser prüfen.
- Formulare linksbündig max. 1440 CSS-px, Stepper max. 880 CSS-px mit 36-px-Kreisen, Gemeindeauswahl max. 720 CSS-px. Ergebnisansicht über gesamte verfügbare Breite. Keine feste globale Seitenbreite. Breite der tatsächlichen Browseransicht und nicht physische Auflösung als Grundlage; keine CSS-Zoom-Skalierung.
- 32 px Kartenpadding und Gruppen-/Abschnittsabstand auf Desktop, auf schmalen Fenstern reduzierte Abstände. Full Navy und bestehende Farbsemantik unverändert. Diese Regeln ersetzen abweichende ältere Grössen-/Breitenvorgaben.

## Stepper und Sidebar ab v0.7.8 (massgebend)
- Desktop: Kreise 56 px, Ziffern 22 px, Labels 20 px, Status 16 px, Fortschrittsangabe 18 px, Abstand innerhalb der Schritte 12 px, Verbindungslinie 3 px, Stepper maximal 1120 CSS-px. Bei Arbeitsbereich bis 700 px Kreise 44 px, Labels 16 px; bis 420 px Kreise 36 px und kompaktere Texte.
- Sidebar: Marke/Untertitel 8 px, Markenblock unten 16 px, anschliessend 24 px bis Recherche; 12 px zwischen Gruppentitel und Aktionen sowie zwischen Aktionen, 32 px zwischen Gruppen. Statuszeilen 8 px, Version mit Abstand und Trennlinie. Footer bei ausreichender Höhe unten, bei kurzer Höhe scrollbar. Breite, Farbpalette und native Navigation unverändert.

## Sequentieller Wizard ab v0.7.9 (massgebend)
- Ein Schritt, ein Hauptfokus: Auswahl und zugehörige Hilfe als vertikale Gruppen in einer weissen Karte, auch auf breiten Bildschirmen. 32 px Kartenpadding und Gruppenabstand am Desktop, bestehende responsive Reduktion.
- Umfang: kompakte Kriterienzusammenfassung, aktive LINDAS-Karte, sichtbare Trefferzahl. Zefix-Karte erst nach gültiger positiver Trefferzahl darunter einblenden; LINDAS-Karte bleibt als abgeschlossen sichtbar. Bei Fehler oder null Treffern klarer nächster Handlungsschritt statt inaktiver Folgekarte.
- Kleine Metadaten und Navigationsaktionen dürfen nebeneinander stehen. Der grosse horizontale Stepper bleibt unverändert, Tabellen behalten ihre volle Breite. Kein künstliches Füllen von freiem Platz.
- Bestehende Farbpalette, Grössentokens und Sidebar beibehalten. Visuelle Vorschauen als Entwürfe kennzeichnen; Browserabnahme separat.

## Heller Arbeitsbereich, Sidebar und klickbarer Stepper ab v0.8.1 (massgebend)
- Freigegebene helle Vorschau: weisser Hauptbereich, dunkle Navy-Sidebar (#16243A), dezente Kartenrahmen, dunkle Kartenüberschriften mit blauem Akzent für aktive Aufgaben. Blau bleibt primäre Aktionsfarbe. Gilt auf allen Hauptseiten und ersetzt die Full-Navy-Flächenregel. Vorhandene Schrift-, Breiten- und Grössentokens bleiben.
- Sidebar: vier vertikale Bereiche Marke, Recherche, Verwaltung, Systemstatus/Version mit flexibler Verteilung über die verfügbare Höhe; Mindestabstand 40 px zwischen Bereichen, 16 px innerhalb der Menüs und 10 px zwischen Statuszeilen. Bei kurzen Fenstern normal scrollen, keine fixierte Überlagerung. Status beschreibt weiterhin Konfiguration bzw. letzte Prüfung, nicht eine ungeprüfte Live-Verbindung.
- Stepper: Kreise und Schrittnamen sind gemeinsam native Schaltflächen, keine zweite Navigation und kein Dropdown. Bereits erreichte Schritte sind per Klick oder Tastatur anwählbar. Aktueller und noch nicht erreichte Schritte sind deaktiviert, Zustände werden als Text angezeigt. Bei geänderten Suchkriterien bleiben Zählung und Bestätigung nach bestehender Invalidierungslogik gesperrt; Schrittsprünge lösen keine API-Abfrage aus. Zurück/Weiter bleibt erhalten.
- Gemeindeauswahl, Rechtsformen, sequentieller Umfang, Datenverarbeitung und lokale Speicherpfade unverändert. Die im Mockup sichtbare Option «Alle Gemeinden» wird nicht eingeführt. Keine neuen Abhängigkeiten, keine zusätzlichen Live-Tests. Live-Stichprobe v0.8.0 auf Windows erfolgreich (je drei Einträge); keine vollständige technische Abnahme.
- Browser-/Windows-Abnahme, insbesondere Sidebar-Fussbereich und die realen Klick-/Fokusflächen, bleibt offen; simulierte Tests ersetzen sie nicht.

## Fünf eigenständige Wizard-Schritte ab v0.9.1 (massgebend)
- Jede Wizard-Seite enthält genau eine fachliche Hauptaufgabe in einer Inhaltskarte: 1 Gemeinden, 2 Rechtsformen, 3 Trefferzahl, 4 Umfang, 5 Bestätigung. Dies ersetzt den bisherigen zweigeteilten Umfang. Zusammenfassungen, Hinweise und bedingte Eingabefelder derselben Aufgabe sind zulässig; keine zweite Aufgabe und keine zusätzliche Navigationskarte.
- Die einmalige Zefix-Ersteinrichtung ohne Kataloge bleibt eine separate Voraussetzung ausserhalb der fünf Schritte. Gemeinde- und Rechtsformauswahl bleiben unverändert. Die Bestätigung zeigt nur die Angaben und den ausdrücklichen Downloadstart; Änderungen über den klickbaren Stepper.
- Trefferzahl ausschliesslich manuell ermitteln. Nur eine positive Trefferzahl zur aktuellen Suchsignatur erlaubt den Wechsel zum Umfang. Bei geänderten Kriterien, erneuter Zählung, null Treffern oder Fehlern veraltete Bestätigungen verwerfen und spätere Schritte sperren. Navigation allein löst keinen externen Abruf aus. Bestätigung verlangt gültige, zur Trefferzahl und Suchsignatur passende Mengenauswahl.
- Fünf gleich breite Stepper-Elemente mit bestehender Farb- und Grössenlogik. Heller Arbeitsbereich, Navy-Sidebar, KI, Excel, Speicher und Registerdienste unverändert. Keine neuen Abhängigkeiten, keine zusätzlichen Live-Abfragen. Browser-/Windows-Abnahme bleibt offen.

## Recherche und Analyse ab v0.9.4 (massgebend)
- Sidebar-Gruppen Recherche, Analyse, Verwaltung; KI-Bewertungen ausschliesslich im Analysebereich. Eigenständiger Vier-Schritte-Wizard (Recherche, Vereinsprofil, Umfang, Bestätigung), eine Hauptaufgabe pro Karte, native klickbare erreichte Schritte. Profilversion und Auswahl prüfen, vor lokalem Start neu kontrollieren. Kein automatischer Modellstart, keine Registerabfragen.
- Ergebnisse und Fortschritt im Analysebereich; vorhandene Bewertungen ohne erneute Inferenz ansehen. Separate Auswahl für alle, unbewertete, veraltete und fehlgeschlagene Bewertungen. Bestehende Bewertungshistorie und Regelversion v3 unverändert.
- Ein sichtbarer Excel-Downloadbutton pro Ergebnisbereich. Meine Recherchen liefert Registerliste ohne Profilbewertung; Analyse liefert vollständige Liste für gewähltes Profil. Sechs sichtbare Spalten bleiben. XLSX wird beim Rendern lokal vorbereitet und nur bei verändertem Snapshot neu erzeugt (ein Cache-Eintrag pro Sitzung); keine zusätzliche Benutzeraktion und kein externer Abruf.
- Heller Hauptbereich, Navy-Sidebar, bestehende Abstände und fünfstufiger Recherchewizard bleiben. Tatsächliche Browserabnahme, insbesondere Sidebar bei niedriger Fensterhöhe und Downloadbutton, separat.

## Ergänzung v0.9.6 (massgebend)
- Alle fünf Hauptseiten: Titel und Kartentitel in 700, gemeinsame kontrastreiche Palette, sichtbarer Fokus und kontrastreiche Eingaberahmen.
- KI-Wizard: sieben getrennte Ansichten; Bestätigung, Fortschritt, Übersicht und Ergebnisliste niemals auf derselben Ansicht kombinieren. Vorhandene Bewertungen ohne erneuten Modellstart anzeigen.
- Excel nur auf der Ergebnisansicht, ein Downloadbutton. Keine zusätzlichen Registerabrufe.
- Browserprüfung: alle Seiten sowie sieben KI-Schritte bei normaler und schmaler Arbeitsfläche, Tastaturbedienung, Zoom, nicht abgeschnittene Metriklabels und lesbare Statusanzeigen prüfen. Noch offen.

## Gültige Navigation ab v0.9.10
Die obere Navigation ersetzt die Sidebar. Recherche-Laschen, Systemstatus in der Fussleiste, Rechtsformen als Chips und Textauswahl gemäss [v0.9.10](oberflaeche/24_Navigation_UI_Simplification_v0.9.10.md). Abweichende historische Layoutregeln sind ersetzt. Browser-/Windows-Abnahme bleibt erforderlich.

## Header ab v0.9.15
Massgebend ist der freigegebene [klassische Header](oberflaeche/30_Classic_Navigation_v0.9.15.md): Wortmarke ohne Untertitel, kompakte vier Hauptlaschen mit 16 px Abstand und blauer Unterstreichung der aktiven Lasche. Sekundäre Recherche-Laschen mit heller aktiver Fläche. Keine verteilten Navigationsgruppen. Tastaturfokus, Umbruch bei kleiner Fensterbreite und bestehende Arbeitszustände sind bei der Browserabnahme zu prüfen.
