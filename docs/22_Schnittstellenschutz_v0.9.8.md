# Fundspace v0.9.8 – Schnittstellenschutz (Release Candidate)

## Umfang und Bedienung

Freigegebenes Konzept: In «Einstellungen» gibt es eine zusätzliche Inhaltskarte «Schnittstellenschutz», keinen neuen Sidebar-Eintrag. Das bestehende Design (fette Titel, Kontraste) und die fünf Recherche-/sieben KI-Schritte bleiben unverändert.

| Modus | Mindestwartezeit nach Ende einer HTTP-Anfrage |
|---|---:|
| Standard | 5 s |
| Schonend (Standardwert) | 10 s |
| Besonders schonend | 30 s |
| Benutzerdefiniert | 5–120 s, ganze Sekunden |

Die Wartezeit gilt pro tatsächlicher HTTP-Anfrage, nicht pro Organisation. Die erste Anfrage benötigt keine künstliche Verzögerung, sofern keine frühere Wartefrist aktiv ist. Nach der letzten Anfrage wird nicht zusätzlich gewartet. Einstellungen sind lokal dauerhaft gespeichert und gelten ab der nächsten Anfrage; eine bereits geltende Wartezeit wird durch Absenken des Intervalls nicht verkürzt. Die Bestätigung zeigt den gespeicherten Modus, mit Verweis zu den Einstellungen. «Meine Recherchen» zeigt Abruf, Wartezeit bzw. Fehlerwartezeit, lokalen Fortschritt und Pause. Lokale Datensätze, Excel, Navigation und Ollama lösen weder HTTP-Registerabfragen noch Wartezeiten aus.

## Technische Umsetzung

`services/request_control.py` wird an beiden HTTP-Adaptergrenzen (`sources.zefix`, `sources.query`) aufgerufen. Damit sind Trefferzahl, Seitenabrufe, Einzeldetails, Kataloge und manuelle Verbindungsprüfung erfasst. Die SPARQL-Abfragen und REST-Endpunkte sind unverändert. Es gibt weiterhin keine automatischen regionalen Zefix-REST-Detailanfragen. Kein zusätzliches Netzprotokoll, kein kostenpflichtiger Dienst, keine zusätzliche Bibliothek.

- Prozessweiter Thread-Lock und Betriebssystem-Dateisperre unter dem bestehenden lokalen Datenordner verhindern parallele Abrufe durch diese Version auch bei mehreren Instanzen desselben Datenordners. Bei Belegung wird die zusätzliche Anfrage abgewiesen, nicht eingereiht. Windows-Dateisperre verwendet `msvcrt`, POSIX `flock`.
- `request-settings.json`: ausschliesslich Modus und individuelle Sekunden. `request-protection.json`: lokale Zeitstempel für letzte Antwort, frühesten weiteren Abruf und verbindliche Sperrfrist. `request.lock`: lokale Sperrdatei ohne Zugangsdaten. Atomare Speicherung; ungültige Schutzdaten verhindern neue HTTP-Aufrufe. Beim Upgrade werden noch geltende frühere jobbezogene Sperrfristen berücksichtigt, solange der neue Schutzstand noch nicht existiert.
- HTTP 429 und 503: keine automatische Wiederholung. Globale Sperre mindestens 60 Sekunden bzw. länger bei gewähltem Intervall oder `Retry-After`. Sekunden und HTTP-Datum werden unterstützt. Die Recherche muss nach Ablauf ausdrücklich fortgesetzt werden. Ein Neustart und eine Änderung der Einstellung verkürzen die Sperre nicht.
- Verbindungsfehler, Timeout und HTTP 500/502/504: maximal zwei Wiederholungen der bereits ausdrücklich ausgelösten Anfrage, mit mindestens 15 und 30 Sekunden Wartezeit, jeweils mindestens dem gewählten Intervall. Nach dem dritten Fehler mindestens 60 Sekunden Sperre. Ein gültiges zukünftiges `Retry-After` verhindert automatische Wiederholung. Andere Fehler werden nicht automatisch wiederholt. Keine Hintergrundprüfung und kein automatisches Wiederanlaufen nach Neustart.
- Während einer Wartezeit reagiert der Recherche-Worker auf Pause. Eine bereits laufende HTTP-Anfrage wird nicht gewaltsam abgebrochen; erfolgreiche Daten werden weiterhin zuerst gesichert. Der offene Eintrag bleibt beim Abbruch vor dem Versand unverarbeitet. Cachezugriffe erzeugen keine Wartezeit.
- Vor HTTP-Versand wird eine konservative Wiederanlaufsperre (zweifacher HTTP-Timeout plus Intervall) gespeichert; bei regulärem Abschluss wird sie durch die wirkliche Antwortzeit ersetzt. Ein harter Prozessabsturz kann die serverseitige Verarbeitung nicht kontrollieren. Zeitstempel hängen von der korrekten lokalen Systemzeit ab; keine Garantie bei absichtlich verstellter Uhr, gelöschten Schutzdaten, älteren Programmversionen oder anderen Clients.
- Der Standalone-Live-Test bleibt ein separater, explizit freizugebender Diagnoseweg; er wurde nicht ausgeführt. Die Anwendung selbst nutzt nur die geschützten Adapter.

## Prüfungen und offene Abnahme

150 automatisierte Offline-Tests bestanden (vorher 123), ein Streamlit-Testmodul mit sieben Fällen mangels installiertem Streamlit übersprungen. Neue Tests verwenden simulierte HTTP-Antworten, lokale temporäre Ordner und simulierte Zeit. Geprüft: beide Adapter, Mindestintervalle nach Antwort, Konfiguration, Server-Sperrfristen, Übernahme früherer Sperrfristen, Wiederholungsgrenzen, Parallelzugriff, Pause, Wiederanlauf, Fehlerzustände und Wizard-Anzeige. Keine echten Registerabfragen, keine Modellinferenz, kein Windows-/Browser-Test. Die Wartezeiten sind interne Vorsichtswerte, keine bestätigten offiziellen Limits oder Garantie gegen Überlastung. Verbindliche Vorgaben der Betreiber haben Vorrang.

## Weiterentwicklung

v0.9.9: Gesamtqualitätssicherung, insbesondere Windows-Sperre, Streamlit-Ansichten und Bedienbarkeit, Installation und Upgrade. v1.0 erst nach Abnahme. Fachliches Bewertungsregelwerk v0.9.7 bleibt unverändert; keine neue Bewertung alter Datensätze allein durch v0.9.8.
