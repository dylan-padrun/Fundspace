# Interaktionsmuster

Vier Schritte: Gemeinden, Rechtsformen, Umfang, Bestätigung. Erreichte Schritte anklickbar; spätere Schritte erst nach Validierung freigeben. Eingaben unabhängig von Widget-Lebensdauer halten. Änderungen an Gemeinde oder Rechtsform entwerten die Trefferzahl und Bestätigung. Kein Download durch Navigation.

Progressive Disclosure: Fachbegriffe und technische Fehlerdetails bei Bedarf aufklappen. Rechtsformauswahl vollständig und durchsuchbar. Trefferzahl vor Download, alle oder benutzerdefinierte Anzahl (Vorschlag 100). Bestätigung mit Änderungsaktionen. Fortschritt, Pause und manuelle Fortsetzung; Teilbestand exportierbar. Ergebnisliste durchsuchbar; Filter und Detailansicht als weitere Ziele. Leere Zustände erklären den nächsten Schritt. Verbindungsstatus nur als bestätigt anzeigen, wenn geprüft; gespeicherter Zugang ist nicht dasselbe wie eine aktuelle Verbindung.

Referenzen: https://www.nngroup.com/articles/ten-usability-heuristics/ ; https://design-system.service.gov.uk/patterns/check-answers/ ; https://designsystem.digital.gov/components/step-indicator/ ; https://www.w3.org/TR/WCAG22/

## Ab 0.7.0
Excel bewusst erstellen und anschliessend herunterladen; vorbereitete Datei als Momentaufnahme kennzeichnen. KI-Dialog erst auf Wunsch; Vereinsprofil, alle oder unbewertete Organisationen. Zugang hinterlegt nicht als Live-Verbindung ausgeben.

## Verbindliche Ergänzungen v0.7.1
Proximity, Common Region, Visual Hierarchy und Information Architecture: zusammengehörige Informationen räumlich gruppieren; Rahmen sparsam einsetzen. Contextual Help, Plain Language, Recognition over Recall und Data Transparency: relevante Erklärungen und bisherige Auswahl vor der Entscheidung sichtbar machen. User Control und Visibility of System Status: externe Abfragen bewusst auslösen, laufenden Vorgang und Grenzen beschreiben. Keine technischen Begriffe ohne Erklärung bei erstmaliger Verwendung.

## Ab v0.7.2
Semantische Kartenkopfzeilen: normal und abgeschlossen navy, aktiv blau, noch nicht verfügbar schiefergrau. Zustände zusätzlich beschriften. Nach gültiger positiver Trefferzahl wechselt der aktive Bereich zur Umfangsauswahl. Bei null Treffern, Fehler oder ungültiger Suchsignatur bleibt die Trefferermittlung aktiv. LINDAS und Zefix verwenden identische Hilfeblöcke.

## Ab v0.7.5: Application Shell, Content Cards und Whitespace
Ein gemeinsamer dunkler Arbeitsrahmen umfasst die Hauptaufgabe; weisse Karten bilden räumlich klar getrennte Inhaltsgruppen. Titel und Beschreibung zusammen, Eingabe samt Beschriftung und Auswahlstatus zusammen, ergänzende Hilfe separat. Abstände zentral statt über Leerzeilen oder willkürliche Einzelwerte definieren. Kopfzeilen bündig mit den Karten, Aktionsnavigation innerhalb des Rahmens in einem eigenen Footer. Visuelle Hierarchie durch zwei Hauptfarben und neutrale Flächen statt zusätzliche Farbcodes. Native Widgets erhalten; farbliche und räumliche Gestaltung ergänzt, ersetzt aber nicht Textzustände oder Tastaturbedienung.

## Ab v0.7.6: Persistent Navigation und Fluid Layout
Full Navy als durchgehende Application Shell; weisse Inhaltskarten als klarer Fokus. Navigation nach Recherche/Verwaltung gruppieren, gleiche Icon- und Textausrichtung, aktiver Bereich blau, Tastaturfokus und Hover sichtbar. Systemstatus und Version unten, bei kurzer Höhe scrollbar; Status beschreibt nur lokale Konfiguration. Flexible Breite statt statischem Seitenlimit; Spaltengestaltung für nicht-sequentielle Inhalte; ab v0.7.9 im Wizard vertikale Führung (siehe unten). Keine Inhalte allein zur Flächenfüllung. Formulare und Ergebnislisten nutzen vorhandene Breite, Datentabellen bleiben vollständig in ihrem Inhaltsbereich. Frühere äussere Rahmenvorgabe entfällt.

## Ab v0.7.7: Proportional Layout und zielgerichtete Breite
Formularseiten erhalten lesbare begrenzte Breite, Ergebnislisten nutzen den Platz für Daten. Stepper und Eingaben nicht über die ganze verfügbare Breite strecken. Gemeinsame Grössentokens für Typografie und Klickflächen; linksbündiger Seitenaufbau, durchgängig Navy. Freiraum nicht mit dekorativen Inhalten füllen. Flexibler Sidebar-Footer soll bei ausreichender Höhe unten stehen und bei kurzer Höhe scrollbar bleiben. Native Widgets, Zoom und Tastaturbedienung erhalten. Siehe aktuelle Vorgaben in docs/08.

## Ab v0.7.8: Stepper-Prominenz und Sidebar-Whitespace
Der Stepper ist als wichtiger Orientierungsanker grösser als normale Bedienelemente. Navigation nach Aufgaben gruppieren; Abstände zwischen Gruppen grösser als innerhalb einer Gruppe. Systemstatus und Version als eigener Footer; keine künstlichen Leerzeilen oder absolute Überlagerung.

## Ab v0.7.9: Sequential Wizard und Progressive Disclosure
Ein Schritt = ein Hauptfokus. Auswahl und Erläuterungen folgen vertikal. Die Folgeaufgabe im Umfang wird erst nach positiver, zur aktuellen Suchsignatur passender Trefferermittlung sichtbar. Vorher lediglich den nächsten Schritt beschreiben. Bei Fehlern, null Treffern und geänderten Kriterien darf keine alte Bestätigung genutzt werden. Bereits ermittelte Treffer bleiben nach erfolgreicher Abfrage oberhalb der Umfangsauswahl sichtbar. Die vier Hauptschritte und ihre Navigation bleiben erhalten.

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
