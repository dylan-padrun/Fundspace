# Fundspace v0.9.9 – Quality Assurance / Release Candidate

## Umfang und Befunde

Basis: v0.9.8-rc.1 (1949c12), aus dem vollständigen Git-Bundle wiederhergestellt. Keine neue Funktion, kein Wechsel des Bewertungsregelwerks, der Registerabfragen, des UI oder der Speicherpfade.

- Eine vorhandene Schutzdatei mit JSON `null` wurde wie eine nicht vorhandene Datei behandelt. Nun wird nur bei tatsächlich fehlender Datei die Initialisierung bzw. Migration ausgeführt. Ungültige vorhandene Schutzdaten führen zu einer Sperre statt zu einer stillen Rücksetzung.
- Excel kann XML-unzulässige Steuerzeichen in Texten nicht speichern. Diese Zeichen werden ausschliesslich in der Exportkopie durch U+FFFD ersetzt. Die lokalen Originaldaten bleiben unverändert. Formelzellen aus fremdem Text werden weiterhin als Text gespeichert.
- Offline-Tests sperren echte HTTP-Übertragungen über requests.Session.send. Simulierte Adapterantworten bleiben möglich. Ein zusätzlicher Integrationstest verbindet Zählung, LINDAS-Adapter, Anfragesteuerung, HTTP 429, gespeicherte Sperrfrist, manuelles Fortsetzen, Journal, simulierte lokale KI und Excel. Die Testuhr ist simuliert; keine externen Dienste angesprochen.

## Ausgeführte Prüfungen

| Prüfung | Ergebnis |
|---|---|
| Baseline v0.9.8, pytest | 150 bestanden, 1 Modul übersprungen |
| v0.9.9, pytest -q -rs | 155 bestanden, 1 Modul übersprungen |
| Neue Regressionstests | 5 bestanden (3 ungültige Schutzdateien, 1 Excel-Zeichentest, 1 Ende-zu-Ende-Ablauf) |
| Python-Umgebung | Linux, Python 3.13.5 |
| Streamlit-Integration | Nicht ausgeführt: Streamlit fehlt; 7 Testfälle im übersprungenen Modul |
| Windows / Credential Manager / Dateisperre / BAT-Installation | Nicht ausgeführt; Startskripte statisch geprüft |
| Browser / visuelle Kontraste / Tastaturbedienung | Nicht ausgeführt |
| Qwen3 echte Inferenz / 80 fachliche Referenzen | Nicht ausgeführt; Modellantworten simuliert |
| Echte Register- oder Live-API-Abfragen | Keine |

Die Tests beweisen nicht die Vollständigkeit der Registerdaten, die fachliche Eignung eines Geldgebers oder die Sicherheit bei mehreren gleichzeitig schreibenden App-Instanzen. Nur eine Fundspace-Instanz verwenden. Die Schnittstellenschutzwerte sind interne Schutzwerte, keine bestätigten Anbieterlimiten. Die Installationsabhängigkeiten bleiben in Versionsbereichen; eine reproduzierbare Windows-Installation wurde nicht verifiziert. Die tatsächliche Modellqualität bleibt eine eigene Abnahmeaufgabe.

## Manuelle Abnahme vor v1.0 (ohne neue Registerabfragen)

- [ ] Alte Fundspace-Instanz vollständig schliessen. Datenordner `%LOCALAPPDATA%\FundraisingFinderData` sichern, Sicherung nicht überschreiben. ZIP in neuen Ordner entpacken; `Installieren.bat`, dann `Starten.bat` ausführen. Installationsfehler dokumentieren. Installation kann Paket- und Schriftquellen benötigen, aber keine Registerabfragen.
- [ ] Version 0.9.9 sichtbar; vorhandene Recherche, Kataloge und Profile sind vorhanden; keine erneute Einrichtung eines bereits gespeicherten Zugangs nötig. Keine Zugangsdaten weitergeben.
- [ ] Alle fünf Sidebar-Seiten aufrufen; gute Kontraste, fett gesetzte Titel, lesbare Felder, sichtbare Tastaturfokusse bei normaler und schmaler Fenstergrösse prüfen. Keine Verbindung prüfen oder Kataloge aktualisieren.
- [ ] Recherchewizard bis zur Trefferzählung durchgehen; keine neue Trefferzählung starten. Bereits gespeicherte Recherche öffnen. Keine laufende Recherche fortsetzen, solange keine echte Abfrage erwünscht ist.
- [ ] Schnittstellenschutz: «Schonend» (10 s), «Besonders schonend» (30 s), benutzerdefiniert (z. B. 15 s) speichern und nach Neustart prüfen; am Ende gewünschte Einstellung wiederherstellen. Keine Registerverbindung testen.
- [ ] Unter KI-Bewertungen bestehende Recherche und Vereinsprofil auswählen; vorhandene Bewertungen öffnen; Übersicht und Ergebnisse müssen getrennte Ansichten bleiben. Optional vorhandene Organisationen mit Qwen3 lokal bewerten (keine Registerabfrage). Begründung max. zwei Sätze; Kategorien und Zweckbindungen fachlich beurteilen. Referenzkatalog dient als Soll-Entwurf, nicht als tatsächliches Modellresultat.
- [ ] Aus Meine Recherchen und KI-Bewertungen Excel direkt herunterladen. Beide Exporte mit Excel öffnen. Jeweils sechs sichtbare Nutzspalten, Analyse mit qualitativen Kategorien; keine Punkte oder Belegliste. Vorherige Daten und Bewertungen bleiben erhalten.
- [ ] Windows-Dateisperre und serverbedingte Pausen separat mit simuliertem HTTP und Testdaten prüfen (Entwicklungsumgebung; keine Produktivdaten). Streamlit-Testmodul in einer Umgebung mit installierten Abhängigkeiten ausführen.

## Freigabeentscheidung

v0.9.9 ist ein RC, keine Produktivfreigabe. Vor v1.0 sind die offenen wesentlichen Abnahmeprüfungen durchzuführen bzw. deren verbleibende Risiken ausdrücklich zu akzeptieren. Fehler werden in einem weiteren RC behoben; keine neuen Funktionen bis v1.0. Keine weiteren echten Registerabfragen ohne ausdrückliche Zustimmung. Historische Tags unverändert lassen.
