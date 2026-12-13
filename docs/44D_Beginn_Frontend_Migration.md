# Arbeitspaket 44 · Phase D, erster Umsetzungsschritt

**Stand:** 13. Dezember 2026 · **Status:** React/FastAPI-Migration begonnen; Produktivstart bleibt vorerst beim bestehenden Streamlit-Frontend.

**Freigabe:** Der Nutzer hat den Wechsel ausdrücklich befürwortet und Git-Versionierung als Rückweg bestätigt. Die Umsetzung verwendet weiter die bestehende Python-Service- und SQLite-Schicht. Produktive Daten werden in diesem Arbeitsschritt nicht geöffnet oder verändert. Es gab keine Register-, Zefix- oder Modellabfrage.

## Umgesetzter erster Durchstich

- React, TypeScript und Vite als neue Oberfläche; FastAPI stellt sie aus demselben lokalen Server bereit. Der Produktionsbuild benötigt auf dem Zielgerät kein Node.js.
- Fünfschrittige Recherche mit amtlichen Gemeinde- und Rechtsformauswahlen, manueller Trefferzählung, Abrufabstand, Umfang und ausdrücklichem Start. Geänderte Kriterien verwerfen Zählergebnis und Freigabe. Die API bindet Startfreigaben serverseitig kurzlebig an Auswahl und Abrufabstand.
- Rechercheübersicht, Status, Pause/Fortsetzung, Suchfeld, manuelle Organisationsergänzung und XLSX-Download nutzen vorhandene Import-, Speicher- und Exportfunktionen.
- Vereinsprofile können lokal mit textlesbarem PDF angelegt und bearbeitet werden. Beim Bearbeiten bleibt die Profilkennung gleich; vorherige Profilversionen und Bewertungshistorie richten sich nach dem bestehenden Storage-Vertrag. Die Oberfläche zeigt keine PDF-Auszüge und erinnert daran, keine sensiblen Daten einzuschliessen.
- Bewertungsumfang, manuelle KI-Auslösung, Ollama-/OpenAI-Auswahl, Modellwahl und Schlüsselverwaltung sind angebunden. Der Schlüssel verbleibt im bestehenden System-Schlüsselbund. Vorhandene Status- und Versionsprüfungen laufen im Backend.
- Schreibende Browseranfragen verlangen den passenden lokalen Ursprung. Die API begrenzt Hosts auf Loopback, setzt Sicherheitsheader und hält eine pro Datenordner exklusive Server-Sperre. SQLite, Datenpfad und Credential-Manager-Dienst bleiben unverändert.

## Prüfung

| Prüfung | Ergebnis |
|---|---|
| React/TypeScript `npm run typecheck` | bestanden |
| Vite `npm run build` | bestanden; JS 238,68 kB (gzip 74,01 kB), CSS 4,55 kB (gzip 1,59 kB) |
| API-Tests | 5 bestanden; Ursprungsschutz, Mehrinstanzsperre, statische Auslieferung, Auswahlbindung, manuelle Ergänzung, sechs XLSX-Spalten, Profil anlegen/bearbeiten |
| Vollständiger Python-Testbestand | 382 bestanden in 66,28 s |
| Browser-/Tastatur-/Zoomprüfung | nicht ausgeführt: Chromium kann in dieser Laufzeit wegen fehlender Systembibliotheken nicht starten; Systempakete können hier nicht installiert werden |
| Windows/macOS/Linux-Start und Credential Manager | nicht ausgeführt |
| Live-Register, echte Ollama-/OpenAI-Inferenz | nicht ausgeführt |

## Noch nicht abgeschlossen

Die vorhandenen Startskripte starten weiter Streamlit. Dieser Zwischenstand ist noch nicht als Benutzer-Frontend freigegeben: echter Browserlauf, vollständige Journeys, Verhalten bei Neustart/zweiter Instanz, plattformspezifischer Start und fachlicher Vergleich der Ergebnisse fehlen. Beide Frontends dürfen nicht gleichzeitig auf denselben aktiven Datenordner zugreifen. Erst nach Funktionsgleichheit, Tests und Browser-/Plattformprüfung wird der Start umgestellt. Streamlit bleibt bis dahin der Rückweg.

Der nächste Umsetzungsschritt ist die durchgängige Prüfung der KI-Ergebnisse und Teilstand-Exporte mit synthetischen SQLite-Daten, danach Start-/Updatepfad und Browserprüfung in einer Umgebung mit verfügbaren Browserbibliotheken. Keine Schemaänderung und keine automatische Wiederaufnahme sind Teil davon.
