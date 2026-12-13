# Arbeitspaket 44 · Phase D, erster Umsetzungsschritt

**Stand:** 13. Dezember 2026 · **Status:** React/FastAPI ist der Windows-Startpfad. Die praktische Browser- und Windows-Abnahme ist offen.

**Freigabe:** Der Nutzer hat den vollständigen Wechsel ausdrücklich freigegeben und Git-Versionierung als Rückweg bestätigt. Die Anwendung verwendet weiter die bestehende Python-Service-, SQLite- und Credential-Manager-Schicht. In dieser Umsetzung wurden keine produktiven Arbeitsdaten geöffnet oder verändert und keine Register-, Zefix- oder Modellabfrage durchgeführt.

**Rückmeldung nach der Umstellung auf Windows (a77b799)**

Der Nutzer hat den erfolgreichen Start unter Windows bestätigt. Die Tabelle unten dokumentiert die vorherige technische Prüfung. Die vollständigen Nutzerwege und der Zugriff auf den Credential Manager bleiben offen.

## Umgesetzt

- React, TypeScript und Vite bilden die neue Oberfläche; FastAPI stellt den gebauten Client am selben lokalen Server bereit. Der Laufzeitstart benötigt kein Node.js.
- `Starten.bat` startet FastAPI auf `127.0.0.1:8501`; die Adresse wird angezeigt und der Browser wird nicht automatisch geöffnet. Unix-Launcher sind entfernt; `start.py` und der API-Lebenszyklus verweigern den Produktstart ausserhalb von Windows.
- Beim Start wird die vorhandene Datenmigration ausgeführt. Eine exklusive Sperre verhindert parallele Instanzen im selben Datenordner; Integritätsprüfung und Schreibaktionen bleiben in der vorhandenen Storage-Schicht.
- Die Recherche bietet fünf Schritte, amtliche Gemeinde- und Rechtsformauswahl, manuelle Trefferzählung, Umfangsauswahl und ausdrücklichen Downloadstart. Geänderte Kriterien verwerfen Zählergebnis und Freigabe. Externe Abfragen bleiben manuell und laufen durch `request_control`.
- Gemeinde- und Rechtsformlisten sind lokal durchsuchbar. Suchen filtert die Anzeige, ändert keine gespeicherte Auswahl und löst keinen externen Abruf aus.
- Rechercheübersicht, Suche, Statusfilter, Fortschritt, Pause/Fortsetzung, manuelle Organisationsergänzung und XLSX-Export verwenden vorhandene Import-, Speicher- und Exportfunktionen. Ergebnisansichten werden in Seiten zu höchstens 50 Einträgen angezeigt.
- Vereinsprofile können lokal mit textlesbarem PDF angelegt und bearbeitet werden. Die Kennung bleibt beim Bearbeiten erhalten; Profilversionen und Bewertungshistorie folgen dem Storage-Vertrag. Die Oberfläche zeigt keine PDF-Auszüge und weist darauf hin, keine sensiblen Daten einzuschliessen.
- Bewertungsumfang, manuelle KI-Auslösung, Ollama-/OpenAI-Auswahl, Modellwahl und Schlüsselverwaltung sind angebunden. Vor dem Start zeigt die Oberfläche die Anzahl der Kandidaten; sie sendet keinen Profil- oder PDF-Auszug zur Vorschau. Der Hinweis nennt die übertragenen Datenarten, mögliche Nutzung fürs Modelltraining, Kosten und den Ausschluss sensibler PDF-Daten. Fortschritt und Bewertungskategorien werden im Analysebereich angezeigt.
- Schreibende Browseranfragen verlangen den passenden lokalen Ursprung. Hosts sind auf Loopback beschränkt, Sicherheitsheader werden gesetzt, und der Server verwaltet eine exklusive Sperre pro Datenordner. Datenpfad, SQLite-Schema und Credential-Manager-Dienst bleiben unverändert.
- Streamlit-Code und -Abhängigkeit bleiben vorläufig als technischer Rückweg erhalten; die Startskripte starten jedoch den neuen Client.

## Prüfung

| Prüfung | Ergebnis |
|---|---|
| React/TypeScript `npm run typecheck` | bestanden |
| Vite `npm run build` | bestanden; JS 247,53 kB (gzip 76,49 kB), CSS 5,68 kB (gzip 1,84 kB) |
| Plattform-, API-, Start- und Strukturtests | 25 bestanden; Windows-only-Guard, Ursprungsschutz, Mehrinstanzsperre, statische Auslieferung, manuelle Ergänzung, XLSX, Profile und Startvertragsprüfungen |
| Linux-Produktstart nach Windows-only-Entscheid | mit frischem temporärem Pfad vor Migration abgewiesen; Testdatenordner blieb unberührt |
| Isolierter lokaler Webstart vor Windows-only-Entscheid | Seite, Bundle, SQLite-Health und Rechercheübersicht HTTP 200; fremder Host HTTP 403; keine echten Dienste |
| Python-Kompilierung und `git diff --check` | bestanden |
| Vollständiger Python-Testbestand | 384 bestanden in 68,12 s |
| Browser-/Tastatur-/Zoomprüfung | nicht ausgeführt: Chromium startet wegen fehlendem `libnspr4.so` nicht; Systembibliotheken werden hier nicht installiert |
| Echter Windows-Start und Credential Manager | nicht ausgeführt; Entwicklungscontainer ist Linux. Nicht unterstützte Laufzeit wird vor Migration und API-Start abgewiesen |
| Live-Register, echte Ollama-/OpenAI-Inferenz | nicht ausgeführt |

## Abnahmegrenzen und nächste Schritte

Der neue Windows-Startpfad ist technisch gebaut, aber noch nicht praktisch abgenommen. Browser- und Tastaturbedienung, Zoom und responsive Ansichten, vollständige Journeys mit realem Browser, Windows-Start und Credential Manager sowie Verhalten mit einer gesicherten Testkopie vorhandener lokaler Daten müssen separat geprüft werden. macOS- und Linux-Produktstarts gehören nicht mehr zum Abnahmeumfang. Insbesondere wurde keine Ende-zu-Ende-Abfrage gegen Register oder KI-Dienst ausgeführt.

Der technische Ausgangs-Checkpoint ist `99188a6`; die letzten UI-Korrekturen und deren Prüfnachweis sind in `5dc3c59` und `33ad31a` gesichert. Ein RC-Tag und eine Benutzerabnahme folgen erst, wenn die dafür vorgesehene Release-Prüfung abgeschlossen ist. Es gab keinen Push und keine Änderung an Tags. Die Umstellung kann über Git auf den vorherigen Checkpoint zurückgenommen werden; Streamlit ist bis zur Abnahme als Quellcode und Abhängigkeit erhalten.
