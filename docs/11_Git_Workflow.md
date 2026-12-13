# Lokale Versionsverwaltung – Fundspace

Dieser Workflow ist mit der Git-Bereinigung freigegeben. Er ersetzt ältere Regeln, die technische Commits erst nach der Benutzerabnahme vorsahen. Fachliche Freigaben, MVP-Umfang, Datenschutz und die Grenzen von WP-00 bleiben unverändert.

## 1. Technische Checkpoints und fachliche Abnahme trennen

- Vor einem freigegebenen Arbeitspaket: vorhandenen Stand und `git status --short` prüfen; auf `main` nur nachvollziehbare, abgegrenzte Änderungen sichern. Keine Historie umschreiben, keine fremden Änderungen verwerfen.
- Nach abgeschlossener Implementierung und tatsächlicher Ausführung der relevanten verfügbaren Tests: einen lokalen Commit mit aussagekräftiger Beschreibung erstellen. Offene bzw. fehlgeschlagene Tests dokumentieren; blockierende Fehler nicht als bestandene Abnahme ausgeben.
- Vor Bereitstellung zur Benutzerabnahme: `CHANGELOG.md` mit Änderungen, Testergebnissen und Einschränkungen aktualisieren, Release aus dem Commit erstellen und einen annotierten RC-Tag setzen, beispielsweise `v0.7.4-rc.1`. Bei Korrekturen eigener Commit und nächster RC-Tag. Bereits veröffentlichte Tags nicht verschieben.
- Nach ausdrücklicher fachlicher Abnahme: finalen annotierten Tag (z. B. `v0.7.4`) auf den tatsächlich abgenommenen Commit setzen. Die Abnahme separat mit Datum und Umfang dokumentieren. Ein RC-Tag ist keine fachliche oder Produktivfreigabe.
- Bei jeder bereitgestellten Version ein vollständiges lokales Git-Bundle aktualisieren, `git bundle verify` ausführen und den Release-Inhalt gegen den zugehörigen Tag prüfen. Das Bundle bei Bedarf separat sichern; keine Arbeitsdaten hineinpacken. Keine Remotes oder Pushs ohne separate ausdrückliche Freigabe.

## 2. Datenschutz vor jedem Commit

`git status --short`, `git diff --cached --name-status`, `git diff --cached` und `git ls-files -ci --exclude-standard` prüfen. Nur vorgesehene Quellcode-, Konfigurations-, Test- und Dokumentationsdateien stagen. Neue Ausschlussregeln mit `git check-ignore --no-index` testen. Keine Zugangsdaten (auch nicht in Code, Testdaten, Logs oder Git-Konfiguration), Vereinsprofile, private Dokumente, Registerdaten, Exporte, lokale Schriftdateien oder Arbeitsdaten committen. Keine ignorierten Dateien mit `git add -f` aufnehmen. JSON-Testfixtures nur nach expliziter Prüfung mit eng begrenzter Ausnahme.

`.gitignore` schützt nicht vor bereits getrackten Dateien, hartcodierten Secrets oder älteren Git-Objekten. Bei Verdacht Commit/Bundling stoppen und Befund melden; nicht ungefragt die Historie umschreiben. Geheimnisse gegebenenfalls widerrufen/rotieren lassen. Eine Mustersuche ersetzt keine vollständige manuelle Sicherheitsprüfung. Vor Bundle-Erstellung zusätzlich alle erreichbaren Commits prüfen. Backups des gesamten Arbeitsverzeichnisses können private Daten enthalten: lokal und geschützt halten, nicht als Release oder Bundle weitergeben.

## 3. Rekonstruierte Historie und Abnahmestand

Die ursprünglichen fünf Tags und der vorhandene Dokumentations-Commit `750d012` wurden unverändert erhalten. Die sechs weiteren Releases wurden aus den jeweiligen Original-ZIPs in separaten Commits rekonstruiert. Die Commit-Zeitpunkte sind Rekonstruktionszeitpunkte, nicht die historischen Entwicklungsdaten. Alle Archive wurden auf Integrität geprüft. Bei v0.1.0–v0.5.0 ist die nachträglich ergänzte `.gitignore` die einzige zusätzliche Datei gegenüber dem ZIP. Bei den sechs neuen RC-Tags stimmen Dateiliste und Dateiinhalte exakt mit dem ZIP überein. Der anschliessende Workflow-Commit ist bewusst nicht Teil des historischen v0.7.3-RC-Tags.

| Version | Tag | Commit | ZIP-Dateien | Abnahme |
|---|---|---|---:|---|
| v0.1.0 | `v0.1.0` | `da9e0aa` | 17 | Bestehender Tag; ursprüngliche Abnahme nicht erneut bewertet |
| v0.2.0 | `v0.2.0` | `2c23384` | 19 | Bestehender Tag; ursprüngliche Abnahme nicht erneut bewertet |
| v0.3.0 | `v0.3.0` | `3cafaf9` | 20 | Bestehender Tag; ursprüngliche Abnahme nicht erneut bewertet |
| v0.4.0 | `v0.4.0` | `1aa22f4` | 20 | Bestehender Tag; ursprüngliche Abnahme nicht erneut bewertet |
| v0.5.0 | `v0.5.0` | `f685b61` | 23 | Bestehender Tag; ursprüngliche Abnahme nicht erneut bewertet |
| v0.6.0 | `v0.6.0-rc.1` | `b24da1a` | 28 | RC; Benutzerabnahme offen |
| v0.6.1 | `v0.6.1-rc.1` | `11656a2` | 29 | RC; Benutzerabnahme offen |
| v0.7.0 | `v0.7.0-rc.1` | `bf9db05` | 39 | RC; Benutzerabnahme offen |
| v0.7.1 | `v0.7.1-rc.1` | `5ebd27b` | 41 | RC; Benutzerabnahme offen |
| v0.7.2 | `v0.7.2-rc.1` | `b297068` | 43 | RC; Benutzerabnahme offen |
| v0.7.3 | `v0.7.3-rc.1` | `9a57ac4` | 43 | RC; Benutzerabnahme offen |

## 4. Quellen und SHA-256-Prüfsummen

- v0.1.0: `FundraisingFinder.zip` – `83dd94deba33adf0a0ed7c3d09378e420ebf866ad0bd6c9ffa1da840b150f953`
- v0.2.0: `FundraisingFinder_v0.2.zip` – `5b98db1e9196d94800fa6a94ef8591fc56314d3f107c7887b2e07b59971fc598`
- v0.3.0: `FundraisingFinder_v0.3.zip` – `521fe98cb522df5f31eb44c909c007047d365c171d42aa7fb4b3c769a031157e`
- v0.4.0: `FundraisingFinder_v0.4.zip` – `4ad6bc3f092816809a3630a81d3d622f6519d560140474da27836bf97e782bf3`
- v0.5.0: `FundraisingFinder_v0.5.zip` – `5302a695b4718bc9b322d824a9c031ca23f435aa640536bd2c86bf3d0a05bd72`
- v0.6.0: `Fundora_v0.6.0.zip` – `cf8fb3f0db0e4c0826eba57fa5396266fee110baa3b2b2bdaf5de607206620f2`
- v0.6.1: `Fundora_v0.6.1.zip` – `aa5cc158d18c49f97eeaba6a3b7bd4db7301136fee398a067a016a5449398893`
- v0.7.0: `Fundora_v0.7.0.zip` – `a49f5e583193ba84bfffa5120bacbf92668a33481a4170622c82cf1c26e09da5`
- v0.7.1: `Fundora_v0.7.1.zip` – `031c8f84b0fda9259ecbd2cba354f2d34a1aba409c0767422ef4488fd58903ad`
- v0.7.2: `Fundora_v0.7.2.zip` – `f08d01dc6e96ea0ceaf6936c986b0d58324939985e1024ba031c7f734b81adfa`
- v0.7.3: `Fundspace_v0.7.3.zip` – `01fddaeff7b70a9854053f42f27d7217ac77f69aa3d759477b942026e30ed224`

## 5. Prüfung bei der Rekonstruktion

- Original-ZIPs: 11/11 Integritäts- und Inhaltsprüfungen bestanden; alte Tags unverändert.
- Ausschlussregeln: alle erreichbaren historischen Dateipfade gegen die aktuelle `.gitignore` geprüft; keine ausgeschlossenen Dateien gefunden. Textquellen anhand typischer Schlüssel-, Token- und Passwortmuster geprüft, keine Treffer; keine Garantie für vollständige Geheimnisfreiheit.
- v0.7.3: `python -m pytest -q -rs` – 19 bestanden, 1 Testmodul übersprungen (Streamlit fehlt; drei UI-Testfälle). Keine Live-Register-, Windows-, Ollama- oder Browserprüfung.
- Keine Änderung von Anwendungsquellcode, Datenpfaden oder Credential-Manager-Dienstnamen.

## 6. Benutzerabnahme v0.7.9 (28.11.2026)

- Ausdrückliche Freigabe durch den Anwender im Chat nach Bestätigung der visuellen Entwürfe.
- Finaler Tag `v0.7.9` bezeichnet denselben Commit `922a1ca` wie `v0.7.9-rc.1`; das ursprüngliche ZIP bleibt unverändert und entspricht diesem Commit in allen 54 Dateien.
- Umfang: Abnahme der bereitgestellten Version durch den Anwender; keine neue technische Prüfung der tatsächlichen Browserdarstellung, Windows-Ausführung, fünf Streamlit-Integrationstests oder Live-Registerabfragen belegt. Die Abnahme ersetzt diese Prüfungen nicht.
- Die Abnahmedokumentation wird separat auf `main` committed; weder Softwarecode noch bestehende Tags werden verändert.
