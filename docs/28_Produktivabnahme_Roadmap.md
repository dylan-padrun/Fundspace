# Fundspace – Abnahme und Roadmap

## Feature Freeze
Keine weiteren Funktionen vor v1.0. Nur nachgewiesene Fehler korrigieren. Kein neuer Registertest ohne ausdrückliche Zustimmung. Bewertungsregelwerk, Design, Schnittstellenschutz und Datenformat bleiben bestehen.

## Praktische Abnahme v0.9.13 (mit vorhandenen Daten)

- [ ] Vor Installation alten Stand vollständig schliessen und `%LOCALAPPDATA%\FundraisingFinderData` sichern. Neues ZIP separat entpacken, Installieren.bat und Starten.bat ausführen. Version kontrollieren. Keine Registerverbindung prüfen, Kataloge aktualisieren oder Trefferzahl neu abfragen.
- [ ] Bereits gespeicherte Recherchen, Profile und Einstellungen vorhanden. Keine erneute Zugangseinrichtung erforderlich. Keine Zugangsdaten in Testprotokoll oder Screenshots weitergeben.
- [ ] Alle Hauptseiten prüfen: Header/Footer, fette Titel, Kontraste, Abstände, Tastaturfokus, normale und schmale Fensterbreite. Vertikale Schritte und Inhaltskarte; keine unnötigen Hinweistexte.
- [ ] Neue Recherche bis vor Trefferzählung: keine vorausgewählte Rechtsform, Einzelchips, Alle auswählen, Auswahl aufheben, Zurück/Weiter, Sperre ohne Auswahl. **Trefferzahl nicht neu ermitteln.** Gespeicherte Recherche öffnen, nicht fortsetzen.
- [ ] Schnittstellenschutz ändern und speichern (10 s bzw. individuell 15 s), nach Neustart prüfen, gewünschten Wert wiederherstellen. Keine echte Registerabfrage.
- [ ] Modellliste mit lokal laufendem Ollama anzeigen. Gewähltes Modell ausdrücklich speichern, Neustart, Auswahl prüfen. Bei vorhandenem zweitem Modell Wechsel und veraltete Ergebnisse prüfen; kein automatischer Modell-Download.
- [ ] Bestehende Recherche und Profil im KI-Wizard wählen. Vorhandene Bewertungen ohne Inferenz anzeigen. Schritte Übersicht und Ergebnisse getrennt prüfen. Ausdrücklich lokalen Modelllauf auf vorhandener Liste starten; 1–2 Sätze, vier Kategorien, technische Fehlerstatus, keine Förderzusagen. Export danach überprüfen. Keine Registerabfragen.
- [ ] Beide Excel-Exporte in Windows Excel öffnen; sechs Nutzspalten, Informationen zum Datenstand, profilbezogene Bewertung nur im Analyse-Export, gesamte Liste trotz Suchfilter. Vorherige Bewertungen und Profile erhalten.
- [ ] Entwicklerprüfung mit temporären Testdaten: Streamlit-AppTest (acht Fälle), Windows-Dateisperre und simulierte Serverfehler. Echte lokale KI mit Referenzkatalog testen (80 Fälle; 10 deterministisch bereits offline geprüft). Bei Abweichungen fachlich entscheiden, keine unfreigegebene pauschale Erfolgsquote.
- [ ] Offene Risiken zu Installation, Modellqualität, Registerabdeckung und tatsächlicher Betriebssicherheit schriftlich festhalten. Ohne ausdrückliche Abnahme kein stabiler 1.0-Tag.

## Freigabestufen

| Version | Ziel |
|---|---|
| v0.9.13 | Technisches Audit, Fehlerkorrekturen, Offline-Tests und Belastungstest; praktische Abnahme offen |
| v1.0.0-rc.1 | Nach praktischer Abnahme erforderliche Korrekturen, konsistente Versionierung und abschliessender Teststand |
| v1.0.0 | Produktivversion nach ausdrücklicher Abnahme |

## Vorschlag nach v1.0 (nicht freigegeben)

| Version | Schwerpunkt |
|---|---|
| v1.1 | Contact Intelligence: gezielte, manuell ausgelöste Recherche von öffentlichen Organisationswebsites und Geschäftskontakten, Herkunft dokumentieren |
| v1.2 | Multi-Agent Research: Agno als optionale Erweiterung prüfen, lokale Modelle und begrenzte, kontrollierte Rechercheschritte |
| v1.3 | Advanced Fundraising Intelligence: Förderprogramme, Gesuchsbedingungen, Fristen und vertiefte qualitative Einschätzung |
| v1.4 | Fundraising Management: Favoriten, Kontaktstatus, Notizen, Wiedervorlagen und Förderhistorie |
| v2.0 | Workspace: Unterstützungsgesuche, Sponsoringbriefe, Kontaktpflege und strategische Planung |

Jedes Paket benötigt eine eigene fachliche Freigabe, klare Quellen- und Datenschutzregeln, tatsächliche Tests, einen technischen Git-Checkpoint sowie ein geprüftes Windows-ZIP und Git-Bundle. Keine automatische Kontaktaufnahme oder unnötige Registerabfragen. Die Versionsnummern sind Vorschläge, keine Lieferzusagen.
