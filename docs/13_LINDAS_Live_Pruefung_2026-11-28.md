# LINDAS-Live-Prüfung – 28.11.2026

## Umfang und Freigabe
Ausdrückliche Freigabe des Anwenders für Rapperswil-Jona (3340) und Eschenbach SG (3342), jeweils maximal drei Rechtseinheiten, alle Rechtsformen. Keine Zefix-REST-Abfragen, keine produktiven Importe. Softwarebasis: `v0.8.0-rc.1` (`cd17738`).

## Tatsächliche Versuche
Je Gemeinde wurde ein HTTP-POST an `https://register.ld.admin.ch/query` mit der bestehenden `sources.pattern()`-Abfrage, `SELECT DISTINCT ?company`, `ORDER BY STR(?company)` und `LIMIT 3` versucht. Beide Versuche scheiterten vor Erhalt einer HTTP-Antwort: `requests.exceptions.ConnectionError`, `NameResolutionError`, `Temporary failure in name resolution`. Ergänzende GET-Versuche via Webzugriff mit dem Cursorfilter der Anwendung lieferten ebenfalls keine verwertbare Antwort. Kein Hinweis auf die tatsächliche Verfügbarkeit des Dienstes ausserhalb dieser Umgebung. Keine tatsächlichen Trefferzahlen, keine erhaltenen Registerdaten; Detailabfragen konnten nicht ausgeführt werden. Datenqualität offen, nicht bestanden oder fehlgeschlagen im fachlichen Sinn, sondern blockiert.

## Quellenabgleich
- https://register.ld.admin.ch/.well-known/dataset/foj-zefix – offizieller aktiver Datensatz, tägliche Aktualisierung, Quellenangabe, SPARQL-Endpunkt `/query` und benannter Graph `https://lindas.admin.ch/foj/zefix`.
- https://register.ld.admin.ch/zefix/company/1331820 – veröffentlichtes RDF-Beispiel ausserhalb der Testgemeinden; kein regionaler Testdatensatz. Belegt `admin:ZefixOrganisation`, `admin:municipality`, `schema:additionalType`, `schema:legalName`, `schema:name`, `schema:description`, `schema:identifier`. UID-Wertabfrage, Regionalfilter, Vollständigkeit und Detailparser sind weiterhin nicht live verifiziert.

## Lokale Fortsetzung
Separates Testskript `scripts/lindas_live_test.py` verwendet die unveränderten Funktionen `sources.count`, `sources.candidates`, `sources.public_detail` und `sources.normalize`. Nur nach explizitem `--live`; je Gemeinde eine Zählung, maximal drei Kandidaten, je Kandidat eine Detailabfrage. Kein automatischer Retry, mindestens eine Sekunde Pause, Stopp bei HTTP 429/503. Kein Zugriff auf Zefix-Zugangsdaten oder Schreiben in Fundspace-Arbeitsdaten. Der JSON-Bericht enthält öffentliche Registerdaten und bleibt ausserhalb der Git-Historie. Kein Überschreiben eines vorhandenen Berichts beabsichtigt; Dateierstellung im Exklusivmodus.

Im entpackten v0.8.0-Ordner bei installierten Abhängigkeiten: `.venv\Scripts\python.exe lindas_live_test.py --live`. Skript alternativ im Unterordner `scripts` ausführen. Bericht zur Auswertung bereitstellen. Falls Fundspace die Abfragen im Wizard ausführt, maximal drei pro Gemeinde wählen; nicht zusätzlich beide Verfahren ohne Bedarf verwenden.

## Status
53 automatisierte Tests bestanden, ein Streamlit-Testmodul übersprungen. Keine Produktivfreigabe, keine Änderung des Anwendungscodes, kein neuer Release-Tag. Erst anhand der tatsächlichen Antworten kann über Anpassungen an der Registerlogik entschieden werden.
