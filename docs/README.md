# Fundspace bedienen

[Installation und Update](../README.md) · [Historie](Historie.md)

Starte unter Windows `Starten.bat` und öffne [Fundspace im Browser](http://127.0.0.1:8501). Für eine erste Liste genügen eine Recherche und der Excel-Download. Ein Vereinsprofil mit PDF brauchst du erst für die KI-Bewertung.

## Oberfläche und Navigation

Du startest auf **Meine Recherchen**. Die Kopfzeile mit Logo und Navigation bleibt beim Scrollen sichtbar. Über das Fundspace-Logo kommst du jederzeit zurück zur Startansicht «Meine Recherchen». Oben wechselst du zwischen Recherche, KI-Bewertungen, Vereinsprofilen und Einstellungen. Die lokale Konfiguration und die Version findest du am Seitenende. «Zefix-Zugang gespeichert» sagt aus, dass Zugangsdaten gespeichert sind. Den aktuellen Verbindungsstatus prüfst du in den Einstellungen.

Mit **Zurück** und **Vor** in der Kopfzeile wechselst du zwischen den zuletzt besuchten Seiten und Ansichten. Bei mittlerer Breite erscheinen die beiden Schaltflächen als Pfeile. Der Verlauf gilt für das geöffnete Fenster bis zum Neuladen. Er merkt sich beispielsweise die gefilterte Übersicht, die auf der Karte gewählte Gemeinde und die Ergebnisseite. Eine neue Seitenwahl ersetzt den bisherigen Vorwärtspfad.

Mit **Neue Recherche** öffnest du den Assistenten. Seine fünf Schritte stehen über der aktuellen Aufgabe. Bereits bearbeitete Schritte erreichst du mit der Maus oder mit Tab und Eingabetaste. Die Schaltflächen unter der Aufgabe führen durch die Schritte. Du kannst auch wieder direkt in bereits erreichte Schritte springen, solange deine Angaben gültig sind. Bei langen Auswahllisten erreichst du vor dem ersten Eintrag mit Tab die Schaltfläche «Zum Listenende».

Über **Meine Recherchen** kommst du zur Übersicht zurück. Hast du bereits Gemeinden ausgewählt, kannst du im selben geöffneten Browserfenster mit **Entwurf fortsetzen** weiterarbeiten. **Auswahl zurücksetzen** öffnet den ersten Schritt mit leerer Auswahl. Erst mit «Recherche starten» wird die Recherche gespeichert.

## Neue Recherche

1. Gemeinden aus dem amtlichen Katalog auswählen. Massgebend ist der eingetragene Sitz, nicht jeder tatsächliche Standort.
2. Rechtsformen suchen und auswählen. **Standardmässig keine Rechtsform ausgewählt.** Die Schaltfläche für alle Rechtsformen wählt den gesamten Katalog, auch bei aktiver Suche. Mindestens eine Rechtsform ist erforderlich.
3. Abrufgeschwindigkeit pro Recherche auswählen (Schonend 10 s voreingestellt; Standard 5 s, besonders schonend 30 s, individuell 5–120 s). Trefferzahl bewusst ermitteln. LINDAS zählt passende unterschiedliche Registerkennungen; dies ist weder eine Liste aller Organisationen im Gebiet noch eine Anzahl potenzieller Geldgeber.
4. Die maximale Zahl zu verarbeitender Einträge angeben. Fundspace schlägt bis zu 100 vor. Für den gesamten Umfang «Alle … Einträge verarbeiten» wählen. Bei genau einem Treffer entfällt diese Wahl. Das Limit betrifft verarbeitete Registereinträge, nicht garantierte gespeicherte Organisationen.
5. Angaben und Abrufgeschwindigkeit prüfen. Über «Ändern» gelangst du zum jeweiligen Schritt. Änderungen an Gemeinden, Rechtsformen oder Abrufabstand erfordern eine neue Zählung. Mit «Recherche starten» bestätigst du den Abruf. Die Geschwindigkeit bleibt im Auftrag gespeichert und gilt auch bei der Fortsetzung. Keine automatischen PublicREST-Detailabfragen; der regionale Import nutzt LINDAS.

Bei Gemeinden und Rechtsformen bleibt deine Auswahl beim Suchen erhalten. Rechts siehst du bis zu fünf ausgewählte Einträge und kannst die vollständige Auswahl einblenden. In schmalen Fenstern öffnest du sie über die Anzahl unter dem Suchfeld. Mit dem Kreuz entfernst du einen Eintrag. Mit «Auswahl aufheben» leerst du die Auswahl des aktuellen Schritts.

Bei fehlendem Zefix-Zugang bzw. fehlenden Katalogen ist eine einmalige Einrichtung erforderlich. «Verbindung prüfen» und «Amtliche Auswahllisten aktualisieren» sind echte Registeraktionen. Nur bei Bedarf auslösen.

Fundspace sendet jeweils eine Registeranfrage und wartet vor der nächsten den gewählten Abstand ab. Bei Überlastung oder zu vielen Anfragen kann der Dienst eine längere Wartezeit verlangen. Öffne die pausierte Recherche und setze sie nach der Wartezeit manuell fort.

## Meine Recherchen

In der **Liste** siehst du pro Recherche das Gebiet und die Rechtsformen, den Erstellzeitpunkt, den Abrufstatus und die Anzahl gespeicherter Organisationen. Laufende, pausierte und unterbrochene Abrufe stehen oben. Sortiere nach Datum oder Gemeinde und blättere durch bis zu 25 Recherchen pro Seite. Klicke auf eine Zeile oder wähle sie mit Tab und Eingabetaste, um die Recherche direkt zu öffnen.

Die drei Ebenen im Logo erscheinen nacheinander im Abstand von ungefähr einer Sekunde. Danach verschwinden sie in derselben Reihenfolge und der Ablauf beginnt erneut. Bei aktivierter Einstellung für reduzierte Bewegung bleibt das Logo statisch.

Lange Gemeindeauswahlen erscheinen verkürzt, bei mehreren Kantonen beispielsweise als «47 Gemeinden · 3 Kantone». Die Suche berücksichtigt alle gespeicherten Gemeinden, Kantone, Rechtsformen und das Datum. Mit dem Statusfilter kannst du zum Beispiel nur erledigte Recherchen anzeigen. Mit **Meine Recherchen** kommst du zur bisherigen Übersicht zurück.

### Geöffnete Recherche

Die Ergebnisliste zeigt Organisation, Rechtsform / Typ, Ort und Zweck / Tätigkeit. Mit **Mehr anzeigen** liest du einen langen Zweck vollständig. Das Suchfeld filtert nach Organisationsnamen. Rechts neben dem Recherchetitel stehen die verfügbaren Aktionen. **Recherche als Excel exportieren** enthält alle gespeicherten Organisationen mit dem vollständigen Zweck und den sechs Exportspalten, unabhängig von der Suche. Für die profilbezogene Bewertung wechselst du mit **KI-Bewertung** zur Auswahl von Profil, Umfang und Modell.

- **Läuft** zeigt den Fortschritt und die Wartezeit an. **Abruf pausieren** kann eine bereits laufende Anfrage noch abschliessen lassen. Das Schliessen des Browserfensters allein beendet den Abruf nicht.
- **Pausiert** oder **Unterbrochen** kannst du mit **Abruf fortsetzen** manuell weiterführen. Beachte angezeigte Fehler und Wartezeiten. Auch nach einem Neustart ist eine manuelle Fortsetzung erforderlich.
- **Erledigt** bedeutet, dass der Abruf regulär beendet wurde. Bei erreichtem Umfang können weitere Registertreffer vorhanden sein. Fundspace zeigt die Grenze als Hinweis an und kennzeichnet den Datenstand im Excel-Export.

Öffne **Suchkriterien und Abrufdetails**, um alle gewählten Gemeinden und Rechtsformen, die ursprüngliche Trefferzahl, den gewählten Umfang, die verarbeiteten Einträge und die gespeicherten Organisationen zu sehen. Bei mehreren Gemeinden kannst du darin gezielt nach einem Namen oder Kanton suchen. Ältere Aufträge ohne eigene Einstellung verwenden 10 Sekunden Abrufabstand.

**Organisation ergänzen** und **Archivieren** sind ebenfalls rechts beim Recherchetitel sichtbar, sobald die jeweilige Aktion möglich ist. Zum Wiederherstellen öffnest du **Archiv**, wählst die Recherche und klickst auf **Wiederherstellen**. Ergebnisse und Bewertungen bleiben erhalten. Während eines Registerabrufs oder KI-Laufs sind Änderungen am Archiv gesperrt. Auf schmalen Fenstern stehen die Aktionen unter den Rechercheangaben.

Recherche und KI-Bewertungen zeigen bis zu 50 Organisationen pro Ergebnisseite. Mit **Vorherige Seite** und **Nächste Seite** unter den Ergebnissen wechselst du die Seite. In schmalen Fenstern erscheinen die Felder pro Organisation als beschriftete Blöcke.

### Karte

Wähle unter **Meine Recherchen** neben der Liste die **Karte**. Suche und Statusfilter gelten auch hier. Bei einer Recherche über mehrere Gemeinden erscheint jeder gewählte Ort. Die Markierungen liegen innerhalb der vereinfachten Gemeindegebiete und zeigen keine Adressen.

- **Runder Punkt** – Wähle eine Gemeinde auf der Karte oder in der Ortsliste. Die zugehörigen Recherchen erscheinen mit Datum, Status und Anzahl der Organisationen der gesamten Recherche. Ein geteilter Ring mit Zahl steht für mehrere Recherchen im selben Ort. Öffne eine Recherche über ihren Eintrag.
- **Eckige Zahl** – Mehrere nahe Gemeinden sind gruppiert. Wähle die Gruppe zum Vergrössern. Verschiebe die Karte mit der Maus oder den Pfeiltasten und zoome mit Plus und Minus. «Ganze Schweiz» setzt den Ausschnitt zurück.
- **Abdeckung** – Grün zeigt die Gemeindeauswahl der gefilterten Recherchen einschliesslich Teilständen. Die Markierung sagt nichts darüber aus, wie viele Rechtsformen oder Einträge abgerufen wurden.
- **Ohne Zuordnung** – Hier findest du auch manuelle Listen und ältere Recherchen mit fehlender oder unbekannter BFS-Nummer. Bei teilweise zuordenbaren Recherchen bleiben die bekannten Gemeinden auf der Karte.

Die Anwendung lädt die vereinfachten Kartendaten lokal. Quelle ©swisstopo, [swissBOUNDARIES3D vom Januar 2026](https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swissboundaries3d/items/swissboundaries3d_2026-01) und [swissTLMRegio 2026](https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swisstlmregio/items/swisstlmregio_2026).

## Vereinsprofile und KI-Bewertungen

Unter **Vereinsprofile** einen Namen und ein kurzes PDF mit auswählbarem Text hinterlegen. Fasse darin Zweck, Zielgruppen, Tätigkeiten, Wirkungsgebiet und Finanzierungsbedarf zusammen. Ist das PDF zu lang, bittet Fundspace direkt beim Upload um eine kürzere Fassung. Gescannte PDFs werden nicht automatisch per OCR verarbeitet.

Wenn ein bestehendes Profil mehrere PDFs enthält, wähle eines davon für die Bewertung oder lade eine neue Zusammenfassung hoch. Frühere Profilversionen, PDF-Dateien und Bewertungen bleiben erhalten. Ein Wechsel der Bewertungsgrundlage kann frühere Bewertungen veralten lassen.

Unter **KI-Bewertungen** wählst du eine gespeicherte Recherche, ein Vereinsprofil und den Umfang auf derselben Seite. Voreingestellt sind unbewertete Organisationen. Du kannst auch alle, nur veraltete oder nur fehlgeschlagene Fälle wählen. Ergebnisse erscheinen nach dem Laden. **Recherche mit KI-Bewertungen als Excel exportieren** enthält alle gespeicherten Organisationen mit ihrem Bewertungsstand. Ein neuer Lauf beginnt erst mit der Startschaltfläche. Die Auswahl bleibt für weitere Läufe erhalten. Während der Bewertung siehst du den Fortschritt auf der Seite. Der Lauf lässt sich nicht pausieren. Einzelne ungültige Antworten werden kontrolliert behandelt; bei Systemfehlern bleibt der bisherige Stand erhalten.

Die Bewertungsübersicht zeigt bei unbewerteten Recherchen, wie viele Organisationen noch auf eine Bewertung warten. Sobald aktuelle Ergebnisse vorliegen, erscheinen die drei fachlichen Kategorien mit ihrer Verteilung. Veraltete und fehlgeschlagene Bewertungen werden nur angezeigt, wenn es solche Fälle gibt.

Drei fachliche Kategorien: Geeignet, Weitere Abklärung erforderlich, Nicht geeignet. Technische Zustände: Nicht bewertet, Bewertung fehlgeschlagen, Bewertung veraltet. Keine Punkte. Begründung maximal zwei kurze Sätze (320 Zeichen); bei weiterer Abklärung zusätzlich eine konkrete Prüfhandlung (240 Zeichen). Ein regionaler Bezug kann ein plausibler Ansatz sein, aber der Sitz belegt kein Fördergebiet oder Förderengagement. Eignung bedeutet Kontaktpriorität, keine Förderzusage. Die KI interpretiert das gesamte Vereinsprofil und den vollständigen Zweck. Nur eindeutig deklarierte Ausschlüsse (`Ausschluss: <vollständiger Zweck>`) mit vollständiger normalisierter Übereinstimmung werden lokal entschieden; allgemeine Ethikregeln und mehrdeutige Zwecke bleiben Aufgabe der KI.

Veraltete Bewertungen bleiben gespeichert. Mit «Nur veraltete Bewertungen» kannst du sie gezielt neu prüfen lassen. Die bisherigen Ergebnisse bleiben in der Historie erhalten.

## Einstellungen

- **Zefix-Zugang:** Der Benutzername bleibt in lokalen Einstellungen, das Passwort im sicheren System-Schlüsselbund unter `FundraisingFinder`. Bei bestehendem Windows-Zugang ist keine erneute Einrichtung notwendig.
- **Lokale KI:** Für eine lokale Bewertung Ollama starten, Modellliste aktualisieren, ein geeignetes lokales Textmodell wählen und ausdrücklich speichern. Der bisherige Standard ist qwen3:8b; durch explizites Speichern wird zusätzlich dessen Digest gebunden. Erkennbare Cloud- und reine Embedding-Modelle werden ausgeschlossen. Bei Modellwechsel oder geänderter Identität werden nicht passende Bewertungen veraltet; keine automatische Neubewertung. Modell während des Laufs nicht wechseln, auch nicht extern in Ollama. Die lokale Modellprüfung garantiert weder fachliche Qualität noch eine vollständig netzwerkisolierte Ollama-Installation. Ollamas Cloud-Funktion kann separat deaktiviert werden.

## Optional mit OpenAI bewerten

1. Unter **Einstellungen → KI-Anbieter** OpenAI API auswählen.
2. Einen [API-Schlüssel für dein OpenAI-Projekt](https://platform.openai.com/api-keys) mit **Schlüssel sicher speichern** hinterlegen. Die API wird über das API-Projekt abgerechnet. Mit **Modellzugriff prüfen** lässt sich der Zugriff ohne Bewertungsdaten prüfen.
3. Unter **Vereinsprofile** ein textlesbares Bewertungs-PDF ohne sensible Daten hinterlegen.
4. Die Seite **KI-Bewertungen** öffnen. Die angezeigte Anzahl prüfen und den Hinweis zur Datenübermittlung beachten und **Mit OpenAI bewerten** wählen. Pro Lauf werden höchstens zehn Organisationen bewertet. Für grössere Listen kannst du danach «Nur unbewertete Organisationen» wählen.

Verwende ein PDF ohne sensible Informationen. Je nach Projekteinstellungen können Daten für Modelltraining verwendet werden. Beim Start sendet Fundspace den aus dem Bewertungs-PDF ausgelesenen Text sowie Name, Rechtsform, Ort und Zweck der angezeigten Organisationen. Bei neueren Profilen wird auch der Dateiname des PDFs übertragen. Die PDF-Dateien, private Notizen und Registerrohdaten bleiben lokal. Einzelheiten zu möglichen Aufbewahrungsfristen stehen in den [OpenAI-Datenkontrollen](https://developers.openai.com/api/docs/guides/your-data).

## Excel und Datenhaltung

Fundspace speichert den Arbeitsstand lokal in der SQLite-Datenbank `fundspace.db`. Beim Umstieg sichert und prüft das Programm die bisherigen Daten. Nach erfolgreicher Übernahme entfernt es unveränderte, bereits gesicherte JSON- und JSONL-Dateien aus dem aktiven Ordner. Die Sicherung bleibt erhalten.

Excel enthält die sechs Spalten Organisation, Rechtsform / Typ, Ort, Zweck / Tätigkeit, Bewertung und Begründung. Das sichtbare Zusatzblatt Informationen enthält Rechercheparameter, Stand und Quellenhinweise. Technische Blätter sind ausgeblendet. Formeleinschleusung wird verhindert, ungültige XML-Zeichen werden nur in der Exportkopie ersetzt. Excel ist eine Ausgabe, kein führender Datenbestand. Änderungen in Excel werden nicht importiert.

## Daten sichern und wiederherstellen

Pausiere laufende Recherchen, warte das Ende der Bewertung ab und schliesse das Serverfenster. Kopiere den gesamten Ordner `%LOCALAPPDATA%\FundraisingFinderData` einschliesslich Datenbank und PDFs an einen geschützten Ort. Zefix-Passwort und OpenAI-Schlüssel liegen separat im Windows Credential Manager.

Sichere bei Problemen zuerst den aktuellen Stand separat. Verwende für eine Wiederherstellung eine vollständige, zur Programmversion passende Sicherung. Mische keine einzelnen Datenbankdateien. Ältere Versionen vor SQLite benötigen den vollständigen Datenbestand von vor der Migration. Spätere Änderungen werden nicht automatisch zurückübertragen.
