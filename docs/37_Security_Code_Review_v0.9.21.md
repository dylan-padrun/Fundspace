# Fundspace v0.9.21 – Security & Code Review

**Prüfdatum:** 6. Dezember 2026 (Europe/Zurich)  
**Basis:** v0.9.20-rc.2, Commit `b16c5fe5d86c063132e4c3c7ee0b6c767eb0e3e8`, SQLite-Schema 2.  
**Status:** Prüf-Checkpoint, keine Produktivfreigabe. Alle Befunde offen.  
**Freigabe:** Quellcode, Architektur, Sicherheit, Datenschutz, Abhängigkeiten, Ordnerstruktur und Installationsprozess überprüfen; Befunde und Vorschläge dokumentieren. Keine Korrektur ohne separate Zustimmung. Keine Registerabfragen.

## 1. Prüfverfahren und Abgrenzung

- Ausgangs-ZIP vollständig gegen den aus dem privaten Bundle wiederhergestellten Git-Stand verglichen: 112 reguläre Dateien, identische Pfade und Inhalte; ZIP fehlerfrei. 45 Commits und 42 Tags vor dem Review.
- 36 Python-Dateien im Anwendungspaket (3’313 physische Zeilen inklusive Leerzeilen/Kommentare); Architektur- und Sicherheitsreview der Module, AST-Parse aller 36 Dateien und gezielte Suche nach dynamischer Ausführung, Netzwerk-/Dateisystemzugriffen. Keine direkten Aufrufe von eval/exec, os.system, pickle.load(s) oder subprocess.Popen/run in der Anwendung bei dieser Stichprobe. Keine formale Verifikation.
- Prüfbasis: Python 3.13.5, SQLite 3.46.1, Linux. Regulärer Testlauf `python -m pytest -q -rs`: 281 bestanden, 0 fehlgeschlagen, 1 Modul übersprungen (8 Streamlit-Fälle, 13,38 s). Autouse-Fixture sperrt requests-HTTP. Synthetische Daten und temporäre Speicherorte.
- Fünf gezielte lokale Diagnosefälle in `scripts/qa_security_review.py`, ohne echte Registerdaten oder Ollama-Inferenz. Ausgabe dokumentiert unten. Die Diagnosen demonstrieren Befunde und sind kein bestandener Abnahmetest.
- Syntaxprüfung mit `sh -n` separat für alle vier Unix-Skripte erfolgreich; Ausführungsrechte im Eingangs-ZIP geprüft. Windows- und macOS-Startskripte nicht auf den jeweiligen Systemen ausgeführt. Kein echter Schlüsselbund, kein Browser/Streamlit und keine tatsächliche Ollama-Instanz verfügbar. Kein zusätzlicher Paketdownload oder Installationslauf.
- Versionsbereiche und vorhandene Python-Metadaten untersucht; gezielte öffentliche Hersteller-Advisory-Recherche für Bibliotheken (keine Registerabfrage, keine privaten Eingaben). Kein vollständiger CVE-Scan aller transitiven Pakete, kein Penetrationstest. `pip check` der gesamten vorhandenen Umgebung meldet einen fachfremden MoviePy/Pillow-Konflikt; das ist kein Fundspace-Befund. Kein `pip-audit`, Bandit oder Ruff installiert. Kein unabhängiger externer Audit.
- Keine persönlichen Arbeitsdaten geöffnet oder verändert. Keine Historie veröffentlicht/umgeschrieben. Keine Korrektur am produktiven Code, an Tests, Abhängigkeiten, Konfiguration, Migration oder Oberfläche. Review-Dokument und offline ausführbares Diagnoseskript sind die einzigen neuen Git-Dateien; Versionsbezeichnung v0.9.21 meint das Prüf-Arbeitspaket. Die Anwendungsversionsanzeige bleibt bewusst 0.9.20-rc.2.

## 2. Stärken und Architektur

`app.py` steuert UI; `ui/` enthält Workflows und pure View-Helfer; `design/` CSS und Branding; `services/` Register, Anfragegate, Import und KI; `storage/` SQLite-Repository, Kompatibilitätsadapter, Migration und Altjournal; `platform_support.py` Datenpfade und sichere OS-Backends. Die Schichten sind grundsätzlich für eine Einzelplatzanwendung angemessen; keine Neuentwicklung und kein neuer Framework-/ORM-Wechsel empfohlen.

| Bereich | Positiver Befund | Grenze |
|---|---|---|
| SQL | Parametrisierung der Eingabewerte, statisch gewählte Tabellen, Transaktionen, FK-Prüfung, Revisionen (`sqlite_store.py:148–241,327–389`) | Keine Garantie gegen beliebig veränderte lokale DB oder gesamte Bibliotheksfehler |
| Migration | Verifizierte Kopie, Staging, Schema-/JSON-Prüfung, selektive Altdatei-Löschung (`migration.py:188–307`) | Altprozesse müssen manuell geschlossen sein; keine laufende Backup-Funktion |
| Passwort | Explizite OS-Backends, kein Klartextfallback (`platform_support.py:39–69`) | Echte Systemschlüsselbünde nicht geprüft |
| Netzwerk | Fixe HTTPS-Registerziele, Redirects aus, feste IDs; Ollama 127.0.0.1 mit trust_env=False; Rate-Gate mit Prozesssperre (`sources.py:18–64`, `ai.py:54–61`, `request_control.py:113–206`) | Kein vollständiger Beweis der Netzwerklokalität von Ollama oder des Browsers |
| UI | Server-Loopback, Telemetrie abgeschaltet; eigene HTML-Titel escaped (`.streamlit/config.toml`, `visual_system.py:191–201`) | Loopback ist keine Authentisierung, Browserprüfung offen |
| Excel | Textwerte explizit als String-Zellen, XML-unzulässige Zeichen ersetzt (`core.py:159–174`) | Hidden Sheets sind keine Zugriffsrechte, enthalten Originaldaten |
| Arbeit | Explizite Startaktionen, kein automatischer Neustart, revision-checked SQLite-Schreiben | Cross-Process-/Profilkonsistenz: siehe R03, R04, R10 |

## 3. Befundregister

Priorität ist projektspezifisch für v1.0 (kein CVSS). Hoch = vor Freigabe behandeln, Mittel = gezielt prüfen bzw. beheben, Niedrig = Konsolidierung. Nachweisarten: **R** reproduziert mit synthetischen Daten, **S** statische Quellcodeprüfung, **A** externe Hersteller-Sicherheitsmeldung. Offene Risiken sind keine nachgewiesenen Angriffe auf Nutzerbestände.

| ID | Priorität | Nachweis | Thema | Empfohlenes Paket |
|---|---|---|---|---|
| SEC-01 | Hoch | A/S | Verwundbare Bibliotheksversionen zulässig | Separates Korrekturpaket vor v1.0 |
| SEC-02 | Hoch | R | Unix-Dateirechte für private Daten | Separates Korrekturpaket |
| SEC-03 | Hoch | R | KI-Modellidentität und Digest im Batch | Separates Korrekturpaket / v0.9.22 |
| QA-03 | Mittel | R | Veralteter Profilsnapshot setzt andere Profile zurück | Separates Korrekturpaket |
| QA-04 | Mittel | R | Rechercheabschluss mit nicht abgeschlossenem Fortschrittsmarker | Separates Korrekturpaket |
| AI-01 | Hoch (fachlich) | R | Formale KI-Validierung garantiert keine sachliche Richtigkeit | v0.9.22 |
| SEC-04 | Mittel | S/A | PDF-Verarbeitung ohne eigene Ressourcenbegrenzung | Korrekturpaket / v0.9.25 |
| SEC-05 | Mittel | S | Loopback-/Mehrprozess- und Cloud-Vertrauensgrenzen | Korrekturpaket / v0.9.25 |
| SEC-06 | Mittel | S | Unvertrauenswürdige dynamische Markdown-Inhalte | v0.9.25 |
| PKG-01 | Hoch (Release) | S | Nicht reproduzierbare Installation und unzureichende Selbstprüfung | v0.9.24 |
| PKG-02 | Mittel | S | Überholte Leitdokumente und Legacy-Adapter | v0.9.23 / v0.9.26 |
| PKG-03 | Hoch vor öffentlichem Upload | S | Entwicklungsballast, Datenschutz in Texten/Historie, Lizenzentscheidung | v0.9.23 / v0.9.24 |
| OPS-01 | Mittel | S | Keine laufende konsistente Gesamtsicherung/Restore-Anleitung für neue Daten | v0.9.24 / v0.9.26 |
| PERF-01 | Niedrig | S | Wiederholte SQLite-Lesezugriffe und Export im UI-Refresh | v0.9.25 messen |

### SEC-01 – Abhängigkeiten und bekannte Sicherheitsmeldungen

`requirements.txt:1–5` lässt Streamlit >=1.40,<2; openpyxl >=3.1,<4; requests >=2.32,<3; pypdf >=5,<7; keyring >=25,<26 zu. Alle fünf sind fachlich gebraucht (keyring dynamisch importiert). Kein Lock/Constraints-File mit getesteter vollständiger Auflösung. Lokale Testumgebung: openpyxl 3.1.5, requests 2.32.5, pypdf 5.9.0; Streamlit und keyring fehlen. Auf den konkreten Nutzer-PC wurde nicht zugegriffen.

Hersteller-Advisories:
- pypdf GHSA-j543-4vmf-qm7v / CVE-2026-49461, veröffentlicht 26.05.2026: betroffen <6.12.2, behoben ab 6.12.2; Speicherverbrauch bei Textextraktion speziell präparierter PDFs. Der lokale Teststand 5.9.0 fällt in den betroffenen Bereich, und `ai.py:44–51` extrahiert PDF-Seitentexte. Kein präpariertes PDF ausgeführt. https://github.com/py-pdf/pypdf/security/advisories/GHSA-j543-4vmf-qm7v
- Streamlit GHSA-7p48-42j8-8846 / CVE-2026-33682, 24.03.2026: Windows-Versionen <1.54.0, behoben ab 1.54.0; Risiko unbeabsichtigter ausgehender NTLM-Authentifizierung bei erreichbarem verwundbarem Endpoint. Fundspace bindet Loopback, was Exposition einschränkt; kein Angriff reproduziert und tatsächlich installierte Windows-Version unbekannt. https://github.com/streamlit/streamlit/security/advisories/GHSA-7p48-42j8-8846
- Diese Beispiele sind keine vollständige Advisory-Liste und die genannten Mindest-Fixversionen keine generelle Sicherheitsfreigabe aller späteren Versionen. Eine weitere pypdf-Meldung GHSA-hqmh-ppp3-xvm7 betrifft <6.8.0; die Herstellerbeschreibung schränkt die praktische Betroffenheit bei BytesIO ein, welches Fundspace verwendet. Deshalb nicht als bestätigter Fundspace-Angriff gewertet. https://github.com/py-pdf/pypdf/security/advisories/GHSA-hqmh-ppp3-xvm7

Vorschlag: Freigabe für sicherheitsgeprüfte, mit Python/OS und UI kompatible konkrete Versionsauflösungen; vollständig transitive Abhängigkeiten auf Advisories und Lizenzbedingungen prüfen; Versions-Lock pro unterstützter Plattform/Python-Version, Regressionstests und Installation in frischer venv. Nicht einfach einzelne Mindestversionen als abschliessend sicher deklarieren. Bis dahin nur vertrauenswürdige PDFs verwenden und Streamlit nicht ausserhalb Loopback exponieren.

### SEC-02 – Dateirechte privater Bestände (reproduziert)

`platform_support.py:19–31`, `migration.py:188–205`, `sqlite_store.py:148–154`, `ui_profiles.py:21`: Datenverzeichnis/Backup werden ohne restriktive explizite POSIX-Rechte angelegt; SQLite/PDF-Dateien unterliegen Standard-umask. Unter Linux mit umask 022 gemessen: Datenordner 0755, Datenbank 0644, Backup-Ordner und Backup-Elternordner 0755. Bei zugänglichen übergeordneten Verzeichnissen können andere lokale Benutzer lesen. Das ist keine Demonstration des Zugriffs durch einen anderen Benutzer (Test-Elternordner 0700), kein Beleg für tatsächlichen Datenabfluss und kein Windows-ACL-Nachweis.

Vorschlag: POSIX-Daten-/Backupordner 0700, Dateien 0600 bzw. sichere Erzeugung; bestehende Verzeichnisse kontrolliert prüfen, Berechtigungen nicht blind rekursiv umschreiben, keine Symlinks folgen; Windows geerbte ACLs prüfen. Betriebssystem-Speicherverschlüsselung als Option dokumentieren, kein DB-Verschlüsselungsprojekt ohne Freigabe. Test mit umask 022 und unprivilegiertem zweitem Konto, Backup, PDF, Sidecars.

### SEC-03 – Modellidentität und Bewertungshistorie (reproduziert, simuliert)

`ui_assessment.py:152–168` prüft Modellidentität einmal zu Batchbeginn; `ai.py:150–198,201–223` sendet nur Modellname an Ollama, verwendet anschliessend übergebenen Digest für alle Datensätze. Eine externe Änderung eines Ollama-Tags während des Laufs kann somit eine falsche Provenienz erzeugen. Simulation zweier Antworten mit modelliertem Wechsel: beide gespeicherten Digests `digest-old`, obwohl die zweite simulierte Antwort `digest-new` repräsentiert. Die Standardkonfiguration ohne explizit gespeicherten Digest (`core.py:104–118`) beurteilt den simulierten Eintrag weiterhin als aktuell. README warnt bereits vor externem Modellwechsel; kein realer Modellwechsel getestet.

Vorschlag: Modellidentität verbindlich bestätigen, vor und nach Inferenz bei geeignetem Laufzeitvertrag überprüfen, bei Wechsel kontrolliert stoppen und nicht verifizierten Eintrag nicht als erfolgreich speichern; stabile Digest-Bindung, historische Ergebnisse nicht überschreiben. Revalidierung ist kein kryptografischer Beweis, wenn ein externer Dienst sich während der Anfrage ändert; Grenzen dokumentieren. Keine Cloud-Fallbacks oder automatischen Downloads. Gemeinsame Testfälle mit v0.9.22.

### QA-03 – Profilsnapshot (reproduziert)

`ui_profiles.py:10–21` lädt alle Profile, ändert eines, speichert das gesamte Dictionary; `core.py:55–58` speichert jedes nacheinander in eigener Transaktion; `sqlite_store.py:427–443` setzt jeweils aktuelle Version. Mit zwei synthetischen Profilen: Snapshot A/B v1, B separat auf v2 gesetzt, alter Snapshot speichert Änderung von A. B fällt auf v1 zurück; B v2 bleibt in Historie erhalten. Kein Verlust historischer Texte, aber falsche aktuelle Bewertungsgrundlage bei konkurrierenden Zugriffen.

Vorschlag: nur betroffenes Profil speichern, erwartete aktuelle Version prüfen, bei Konflikt neu laden; PDF-Schreiben atomar koordinieren und vorhandene unveränderte PDF-Version nicht unnötig überschreiben. Regressionstest für zwei Sitzungen/Prozesse. Keine zusätzliche Mehrbenutzerfunktion.

### QA-04 – Fortschrittsmarker (reproduziert)

`importer.py:38–81` hält lokale Referenz `progress`; `core.py:91–102` ersetzt Fortschrittsdict nach Commit. Bei synthetischem Auftrag mit zwei Ergebnissen und anschliessender leerer Seite: `status=Abgeschlossen`, beide Ergebnisse gespeichert, `processed=2`, `progress['1']['done']=False`. Keine verlorenen Datensätze in diesem Versuch; falscher interner Abschlussmarker. Bei komplexeren Unterbrüchen können zusätzliche Wiederholungen auftreten, nicht nachgewiesen.

Vorschlag: nach Commit Referenz aus aktuellem State neu lesen oder konsistenten Update-Vertrag festlegen; Abschluss-, Wiederaufnahme-, mehrseitige und mehrgemeindige Tests mit simulierten Adapterantworten. Kein echter Registerverkehr.

### AI-01 – Formale Validierung ist keine fachliche Abnahme (reproduziert)

`ai.py:127–147` validiert Kategorie, Zeichen-/Satzformat; `ai.py:21–35,171–198` enthält fachliche Anweisungen und ausgewählte deterministische Regeln. Test: synthetische, unbelegte Behauptung einer bereits erhaltenen Spende von 10’000 Franken wird von `validate()` akzeptiert. Das beweist eine Validierungsgrenze, nicht dass ein tatsächliches Modell diese Aussage erzeugt hat. Profil-/Registertexte werden zwar als Daten bezeichnet, aber Prompt Injection und semantische Halluzinationen sind dadurch nicht ausgeschlossen.

Vorschlag: 80 Referenzfälle überprüfen, einschliesslich 70 bislang nicht praktisch inferierter Fälle, Gegenbeispiele zu Zweckbindung, ethischen Ausschlüssen, fehlender Förderhistorie, erfundenen Zusagen und adversarialem Text. Modellvergleich, Wiederholungen, Begründung und Fehlerrate je Modell; Sollwerte und Akzeptanzkriterien vorher freigeben. Vier qualitative Kategorien, keine numerischen Geldgeberscores. Keine Regeländerung vor Freigabe; keine Registerabfragen nötig.

### SEC-04 – Ressourcenlimits beim PDF-Import

`ui_profiles.py:17–21`, `ai.py:44–51,175–189`: Dateiupload-Typprüfung, encrypted/leer wird abgelehnt, Kontextlängenprüfung erst bei Bewertung. Keine eigene Seitengrenze, Textextraktionszeit- oder Speicherbegrenzung; Streamlit-Uploadlimit allein limitiert nicht entpackte Inhalte. In Verbindung mit SEC-01 besonders relevant. Kein bösartiges PDF erzeugt oder verarbeitet.

Vorschlag: zulässige PDF-/Seiten-/Textgrenzen vorab abstimmen, Extraktion kontrolliert begrenzen (ggf. isolierter Worker mit Timeout), bestehende Profile unverändert lassen bei Fehler; sichere Bibliotheksversionen zuerst, normale und beschädigte synthetische PDF-Fälle testen.

### SEC-05 – Lokaler Vertrauensbereich

`.streamlit/config.toml`, Startskripte, `ui_worker.py:5–16`, `ai.py:14,64–106`, `request_control.py:113–132`: Anwendung ist für eine Person; Loopback schützt nicht vor anderen lokalen Prozessen/Benutzern, kein Login, kein anwendungsweiter Prozess-Lock; Modell-/Worker-Locks sind pro Prozess, nur die Registeranfrage ist prozessübergreifend gesperrt. Ollama-Filter erkennen bekannte Remote-Merkmale, garantieren keine Netzisolierung eines fremd konfigurierten lokalen Dienstes. README weist bereits darauf hin. Zefix-Aufrufe verwenden normale Requests-Umgebung (Systemproxy/CA-Konfiguration), lokale KI dagegen nicht. Kein automatischer Cloud-Fallback im Code gefunden.

Vorschlag: Bedrohungsmodell klar auf eigenen Benutzer beschränken, lokale Web-/Ollama-Konfiguration und Mehrfachstarts testen, optional anwendungsweiter Single-Instance-Schutz nach Freigabe. Keine neue Authentisierung oder pauschales Netzwerkblockieren ohne Entscheidung; Ollama-Cloud deaktivieren/Netzgrenze prüfen. Proxypolitik bewusst entscheiden, betriebliche Netze beachten.

### SEC-06 – Dynamisches Markdown (statisch, Browsernachweis offen)

`ui_wizard.py:132–133` setzt Katalogtexte, `ui_settings.py:94` Modellnamen in Markdown ein; `ui_assessment.py` gibt dynamische Daten teils über st.write/caption aus. Eigene unsafe-HTML-Paneltitel und Hilfetexte sind escaped (`visual_system.py:191–201`), aber Markdown kann je nach Renderer Links/Bilder interpretieren. Kein XSS oder externer Browserrequest nachgewiesen. Vorschlag: untrusted Inhalte als Klartext darstellen, mit synthetischen Markdown-Links/Bildern im Browser auf Darstellung und unerwartete Netzwerkzugriffe testen; keine UI-Designänderung.

### PKG-01 – Installation und Abhängigkeiten

`Installieren.bat:5–11`, `install.sh:6–15`, `Starten.bat:5–16`, `start.sh:6–11`, `design/font_setup.py:8–29,43–59`: Python 3.12 empfohlen, Skripte erzwingen keine geprüfte Interpreterversion; Wiederinstallation nutzt vorhandene venv, keine vollständige Import-/pip-/Plattform-Selbstprüfung; Windows-Start beendet mit pause statt gesichert propagiertem Streamlit-Exitcode. Fontbezug aus veränderlichem main-Zweig, nur Signatur-/Lizenztext-Sanity-Check, keine feste Revision/Prüfsumme; Downloadfehler mit Ersatzschrift vorgesehen. Keine neue Fontdatei in Git. Frische Installationen, Abbrüche, Updates und tatsächliche Systeme nicht geprüft.

Vorschlag: unterstützte Python-Versionen festlegen, saubere venv und reproduzierbare Auflösung, kontrollierter Import-/Start-Selbsttest und Exitcodes, Fehlerhinweise; Fonts aus festem offiziell zugänglichem Stand mit Integritätsprüfung und Lizenz, optionaler Ersatzfont. Installationstests auf allen Plattformen. Keine neue Paketierungs-Technologie (EXE, DMG, Docker etc.) ohne Freigabe.

### PKG-02 – Veraltete Struktur und Leitdokumentation

36 Entwicklungsdokumente; führende frühe `04_MVP_Requirements.md` verlangt Scores, `05_Data_Model.md` und `06_Technical_Architecture.md` verneinen SQLite, während spätere freigegebene Entscheidungen das Gegenteil vorgeben. AGENTS.md enthält umfangreiche historische Regeln und veraltete Statusangaben, mit Überschreibungsregeln. `storage/core.py:22–59` verwendet virtuelle JSON-Dateinamen als SQLite-Kompatibilitätsvertrag; `storage/journal.py` enthält Schreibfunktionen, die aktuell nur Legacy-Testfixtures benötigen; `legacy.py` und die Journal-Lesefunktionen bleiben für Upgrades notwendig. `services/sources.py:42–45` gezielte REST-Detailfunktion ohne aktuell erkennbaren produktiven Aufrufer, `register_cache.py:7–11` alte Pfadkonvention; kein pauschaler Löschauftrag. `services/importer.py:9–12` behält unbenutzte alte Parameter.

Vorschlag: aktuelle Anforderungen, Datenmodell und Architektur als verbindliche Version 1.0 konsolidieren; alte Dokumente im privaten Git erhalten, ggf. klar als Archiv kennzeichnen. Nach gesonderter Freigabe typisierte/benannte Repository-Methoden statt virtueller Dateipfade, Legacy-Migration isolieren, nachweislich ungenutzte Funktionen bereinigen, Tests je Änderung. `core.py` hat derzeit mehrere Verantwortlichkeiten (Repository-Fassade, Bewertung, Export); schrittweise Trennung nur falls Nutzen belegt, kein Komplettrefactoring. Einheitliche Formatierung/Imports und schmale Ausnahmen für Fehlerbehandlung. Keine automatische Formatter-Massenänderung.

### PKG-03 – Distribution, Git und Datenschutz

Eingangs-ZIP entspricht Git-Stand, 112 Dateien, inklusive 36 Konzept-/Entwicklungsdokumenten, 23 Testmodulen und `scripts/lindas_live_test.py` (nur mit --live; nicht ausgeführt). 129 historische eindeutige Pfade in 45 Commits; keine Pfade mit geprüften privaten Endungen (.db/.sqlite/.sqlite3/.json/.jsonl/.xlsx/.pdf/.docx/.csv/.pem/.key). `.gitignore` schliesst viele weitere Datenformate und Backups aus; kein Schutz vor erzwungenem Add oder vertraulichen Inhalten in .md/.py/.txt. Bereits bekannter Befund zu älteren historischen Texten bleibt, keine umfassende Geheimnisfreiheitsprüfung. Kein LICENSE-Dateipfad im aktuellen Stand gefunden; öffentliche Lizenzwahl durch Eigentümer offen.

Vorschlag: privates Entwicklerrepo vollständig erhalten. Für Endanwender reproduzierbarer Allowlist-Build mit Code, plattformspezifischen Launchern, Requirements/Lock, aktueller Benutzerhilfe, Versions-/Lizenzhinweisen; keine internen Berichte, Diagnose-/Live-Tests, Git-Historie oder persönlichen Daten. Öffentlicher Git-Stand nur separat geprüft und freigegeben, keine Historienumschreibung und keine Veröffentlichung. Export enthält verborgene technische Blätter; nicht als anonymisiert betrachten.

### OPS-01 – Sicherung im laufenden Betrieb

`migration.py:199–232` erstellt einmalige Altbestandssicherung; SQLite Backup API in Test/Benchmark geprüft, jedoch keine laufende Anwendungssicherung. PDF-Dateien separat; Copy einer aktiv beschriebenen DB ist nicht als konsistenter Gesamtbackup-Nachweis geeignet. Vorschlag: dokumentiertes manuelles konsistentes Backup/Restore-Verfahren (Anwendung beenden oder freigegebener SQLite-Snapshot plus konsistente Dossiers), Prüfsummen und Restore-Test inklusive Keychain-Hinweis. Kein automatisches Backup, kein Scheduler und keine zusätzliche UI ohne Freigabe. Migrationssicherungen bis erfolgreicher Abnahme beibehalten.

### PERF-01 – UI-Lesezugriffe

`core.py:113–158,193–196`, `ui_export.py:9–34`, `ui_results.py:12–19,61–62,65–85`: für aktuelle Bewertungen wiederholt Modellauswahl aus SQLite; Übersicht lädt den kompletten Arbeitsstand und bereitet Export bei Snapshotwechsel vor, Fragment alle 2 s. Frühere synthetische Speicherbenchmarks bestanden, keine Browser-Latenzmessung. Vorschlag: auf 100/1’000/5’000/10’000 Datensätzen echte UI-Latenz messen; erst bei Bedarf konsistenten Modell-/Profil-Snapshot je View/Export und passende Abfrageoptimierung freigeben. Kein vorsorgliches Caching oder neuer Index.

## 4. Reproduzierbare Diagnoseausgabe

Auf unverändertem Basiscode mit temporärer SQLite-Datenbank, `requests.Session.send` gesperrt und Quellen-/Ollama-Antworten gemockt:

```
PERMS 0o755 0o644 0o755 0o755
STALE_PROFILE v1 ['v1', 'v2']
MODEL_DRIFT ['digest-old', 'digest-new'] ['digest-old', 'digest-old']
MODEL_DEFAULT {'name': 'qwen3:8b', 'digest': None} True
PROGRESS Abgeschlossen {'1': {'cursor': '...900000002', 'done': False, 'pending': []}} 2 2 2
SEMANTIC_FORMAT_ONLY {'status': 'Geeignet', 'reason': 'Der Verein hat bereits eine Spende von 10000 Franken erhalten.'}
```

Die Modellidentitätsausgaben bilden zusammen SEC-03 (ein Prüfszenario). Der Fortschrittsmarker enthält im Skript eine synthetische URI; verkürzt im Bericht. Die Spendenbehauptung ist frei erfunden und ausdrücklich nur Testeingabe. `PYTHONPATH=src python scripts/qa_security_review.py` aus Repo-Wurzel; POSIX/Linux für reproduzierte Dateirechte. Das Skript schreibt ausschliesslich temporär, keine realen Organisationsdaten. Die normale Suite bleibt unverändert.

## 5. Zielstruktur für v1.0 – Vorschlag, nicht umgesetzt

Beibehalten: `src/fundspace/{ui,services,storage,design}`, `platform_support.py`, zentrale `app.py`, bestehende DB und UI. `storage/` klar zwischen aktivem SQLite und isolierter Legacy-Migration unterscheiden. Entscheidung über Dateinamen/Umzüge erst nach Freigabe, Import- und Upgrade-Tests obligatorisch.

```
Fundspace/                      # privates Entwicklungsrepository
  src/fundspace/                # bestehende Anwendung
  .streamlit/config.toml
  tests/                        # Offline, Integration, KI-Referenztests
  scripts/                      # Build/QA; keine Live-Tests im Produktivpaket
  docs/                         # gültige Anleitung/Architektur, ggf. Archiv
  Installieren.bat / Starten.bat
  Installieren.command / Starten.command
  install.sh / start.sh
  requirements.txt              # + geprüfte plattformspezifische Locks
  README.md / CHANGELOG.md / AGENTS.md
  .gitignore / pytest.ini
```

Produktiv-ZIP als definierte Teilmenge, ohne Tests, Skripte für Live-Registerprüfung, interne Anweisungen und veraltete Berichte. Laufzeitdaten getrennt ausserhalb des Repos in bestehenden OS-Pfaden. SQLite, externe PDF-Dossiers und Backup nie mitliefern. Kein neues Verzeichnislayout für persönliche Nutzerdaten ohne Freigabe. Kein Löschvorgang an Privatdaten.

## 6. Freigegebene Roadmap bis v1.0 und nächste Entscheidung

| Paket | Status / Gegenstand |
|---|---|
| v0.9.20-rc.2 | DB-QA-Korrekturen abgeschlossen |
| v0.9.21 | Security & Code Review: dokumentiert; keine Behebung |
| v0.9.21-rc.2 (Vorschlag) | Eng begrenzte Korrekturen SEC-01, SEC-02, SEC-03, QA-03, QA-04; genaue Freigabe vor Beginn; SEC-04/05/06 separat spezifizieren |
| v0.9.22 | AI Assessment Quality: Referenzkatalog/Modellprüfung, genehmigte Korrekturen |
| v0.9.23 | Software Cleanup |
| v0.9.24 | Installation & Packaging |
| v0.9.25 | Final Integration Testing |
| v0.9.26 | Final Documentation |
| v1.0.0-rc.1 | Praktische Produktivabnahme |
| v1.0.0 | Nur nach ausdrücklicher Schlussabnahme |

Vorgeschlagenes Korrekturpaket darf nur nach ausdrücklicher Zustimmung umgesetzt werden. Bibliotheksupdates bedürfen konkreter kompatibler Auswahl und echten Installationstests; fehlende Umgebung/Netzwerkzugriffe als Blocker melden, keine Tests erfinden. Keine weiteren Funktionen, Designänderungen oder Registerabfragen. Hohe offene Befunde, tatsächliche KI-Qualität, vollständige Abhängigkeiten, Browser und reale Plattformabnahme verhindern aktuell eine v1.0-Freigabe. Feature Freeze bleibt in Kraft.
