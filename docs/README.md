# Fundspace bedienen

[Installation und Update](../README.md) · [Historie](Historie.md)

Starte unter Windows `Starten.bat` und öffne [Fundspace im Browser](http://127.0.0.1:8501). Für eine erste Liste genügen eine Recherche und der Excel-Download. Ein Vereinsprofil mit PDF brauchst du erst für die KI-Bewertung.

## Oberfläche und Navigation

Du startest auf **Meine Recherchen**. Oben wechselst du zwischen Recherche, KI-Bewertungen, Vereinsprofilen und Einstellungen. Die lokale Konfiguration und die Version findest du am Seitenende. «Zefix-Zugang hinterlegt» sagt aus, dass Zugangsdaten gespeichert sind. Den aktuellen Verbindungsstatus prüfst du in den Einstellungen.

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

Die **Mappen** sind nach Status gruppiert. Laufende Recherchen stehen oben. Die Zahl hinter jedem Status nennt die Anzahl der passenden Mappen. In der **Liste** siehst du den Status pro Zeile. Suche und Statusfilter stehen zusammen neben oder unter der Ansichtswahl. Sie bleiben beim Ansichtswechsel erhalten. Mit «Filter zurücksetzen» entfernst du beide Einschränkungen.

Klicke auf eine Mappe oder Zeile, um die Recherche zu öffnen. Mit der Tastatur erreichst du sie über Tab und öffnest sie mit der Eingabetaste. Die drei Ebenen im Logo setzen sich beim Öffnen und danach alle zehn Sekunden zusammen. Wenn du in Windows reduzierte Bewegung einstellst und dein Browser diese Einstellung übernimmt, zeigt Fundspace die Ansichten ohne Animationen.

Öffne eine gespeicherte Recherche, um Fortschritt und Status zu prüfen. Die drei Kennzahlen zeigen die ursprüngliche Trefferzahl, die verarbeiteten Registereinträge und die gespeicherten Organisationen. Ein Strich steht für eine fehlende Angabe. Während eines Downloads kann pausiert werden; eine bereits laufende HTTP-Anfrage wird gegebenenfalls erst abgeschlossen. Fortsetzung nach Abbruch oder Neustart nur manuell. Die auftragsbezogene Abrufgeschwindigkeit wird angezeigt; ältere Aufträge ohne Auswahl nutzen 10 Sekunden. Ein gestarteter Worker kann weiterlaufen, solange der lokale Fundspace-Server läuft, auch wenn die Browserseite geschlossen wurde; zum Beenden zuerst pausieren und danach das Server-Konsolenfenster schliessen.

Organisationen manuell ergänzen, wenn sie nicht im Register enthalten sind. Die Herkunft bleibt kenntlich. «Excel herunterladen» exportiert alle gespeicherten Organisationen ohne profilbezogene Bewertungen, unabhängig vom Suchfilter. Fehlende Zwecktexte bleiben leer; Teilbestände werden ausgewiesen.

Recherche und KI-Bewertungen zeigen bis zu 50 Organisationen pro Ergebnisseite. Mit **Zurück** und **Vor** direkt unter den Ergebnissen blätterst du durch die Seiten. Bis 1’120 Pixel verfügbarer Fensterbreite erscheinen die sechs Felder pro Organisation in einzelnen Blöcken. Auch der Browserzoom verändert die verfügbare Breite.

### Karte

Wähle unter **Meine Recherchen** neben Mappen und Liste die **Karte**. Suche und Statusfilter gelten auch hier. Bei einer Recherche über mehrere Gemeinden erscheint jeder gewählte Ort. Die Markierungen liegen innerhalb der vereinfachten Gemeindegebiete und zeigen keine Adressen.

- **Runder Punkt** – Wähle eine Gemeinde auf der Karte oder in der Ortsliste. Die zugehörigen Recherchen erscheinen mit Datum, Status und Anzahl der Organisationen der gesamten Recherche. Ein geteilter Ring mit Zahl steht für mehrere Recherchen im selben Ort. Öffne eine Recherche über ihren Eintrag.
- **Eckige Zahl** – Mehrere nahe Gemeinden sind gruppiert. Wähle die Gruppe zum Vergrössern. Verschiebe die Karte mit der Maus oder den Pfeiltasten und zoome mit Plus und Minus. «Ganze Schweiz» setzt den Ausschnitt zurück.
- **Abdeckung** – Grün zeigt die Gemeindeauswahl der gefilterten Recherchen einschliesslich Teilständen. Die Markierung sagt nichts darüber aus, wie viele Rechtsformen oder Einträge abgerufen wurden.
- **Ohne Zuordnung** – Hier findest du auch manuelle Listen und ältere Recherchen mit fehlender oder unbekannter BFS-Nummer. Bei teilweise zuordenbaren Recherchen bleiben die bekannten Gemeinden auf der Karte.

Die Anwendung lädt die vereinfachten Kartendaten lokal. Quelle ©swisstopo, [swissBOUNDARIES3D vom Januar 2026](https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swissboundaries3d/items/swissboundaries3d_2026-01) und [swissTLMRegio 2026](https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swisstlmregio/items/swisstlmregio_2026).

## Vereinsprofile und KI-Bewertungen

Unter Vereinsprofile einen Namen und ein textlesbares PDF hinterlegen oder ein vorhandenes Profil ersetzen. PDF-Änderungen machen betroffene Bewertungen veraltet, andere Vereinsprofile bleiben getrennt. Gescannte oder verschlüsselte PDFs werden nicht automatisch per OCR verarbeitet.

Unter **KI-Bewertungen** wählst du eine gespeicherte Recherche, ein Vereinsprofil und den Umfang auf derselben Seite. Voreingestellt sind unbewertete Organisationen. Du kannst auch alle, nur veraltete oder nur fehlgeschlagene Fälle wählen. Ergebnisse und Excel-Download erscheinen direkt nach der Auswahl. Ein neuer Lauf beginnt erst mit der Startschaltfläche. Die Auswahl bleibt für weitere Läufe erhalten. Während der Bewertung siehst du den Fortschritt auf der Seite. Der Lauf lässt sich nicht pausieren. Einzelne ungültige Antworten werden kontrolliert behandelt; bei Systemfehlern bleibt der bisherige Stand erhalten.

Drei fachliche Kategorien: Geeignet, Weitere Abklärung erforderlich, Nicht geeignet. Technische Zustände: Nicht bewertet, Bewertung fehlgeschlagen, Bewertung veraltet. Keine Punkte. Begründung maximal zwei kurze Sätze (320 Zeichen); bei weiterer Abklärung zusätzlich eine konkrete Prüfhandlung (240 Zeichen). Ein regionaler Bezug kann ein plausibler Ansatz sein, aber der Sitz belegt kein Fördergebiet oder Förderengagement. Eignung bedeutet Kontaktpriorität, keine Förderzusage. Die KI interpretiert das gesamte Vereinsprofil und den vollständigen Zweck. Nur eindeutig deklarierte Ausschlüsse (`Ausschluss: <vollständiger Zweck>`) mit vollständiger normalisierter Übereinstimmung werden lokal entschieden; allgemeine Ethikregeln und mehrdeutige Zwecke bleiben Aufgabe der KI.

Veraltete Bewertungen bleiben gespeichert. Mit «Nur veraltete Bewertungen» kannst du sie gezielt neu prüfen lassen. Die bisherigen Ergebnisse bleiben in der Historie erhalten.

## Einstellungen

- **Zefix-Zugang:** Der Benutzername bleibt in lokalen Einstellungen, das Passwort im sicheren System-Schlüsselbund unter `FundraisingFinder`. Bei bestehendem Windows-Zugang ist keine erneute Einrichtung notwendig.
- **Lokale KI:** Für eine lokale Bewertung Ollama starten, Modellliste aktualisieren, ein geeignetes lokales Textmodell wählen und ausdrücklich speichern. Der bisherige Standard ist qwen3:8b; durch explizites Speichern wird zusätzlich dessen Digest gebunden. Erkennbare Cloud- und reine Embedding-Modelle werden ausgeschlossen. Bei Modellwechsel oder geänderter Identität werden nicht passende Bewertungen veraltet; keine automatische Neubewertung. Modell während des Laufs nicht wechseln, auch nicht extern in Ollama. Die lokale Modellprüfung garantiert weder fachliche Qualität noch eine vollständig netzwerkisolierte Ollama-Installation. Ollamas Cloud-Funktion kann separat deaktiviert werden.

## Optional mit OpenAI bewerten

1. Unter **Einstellungen → KI-Anbieter** OpenAI API auswählen.
2. Einen [API-Schlüssel für dein OpenAI-Projekt](https://platform.openai.com/api-keys) mit **Schlüssel sicher speichern** hinterlegen. Die API wird über das API-Projekt abgerechnet. Mit **Modellzugriff prüfen** lässt sich der Zugriff ohne Bewertungsdaten prüfen.
3. Unter **Vereinsprofile** ein textlesbares Vereins-PDF ohne sensible Daten hinterlegen.
4. Die Seite **KI-Bewertungen** öffnen. Die angezeigte Anzahl prüfen und den Hinweis zur Datenübermittlung beachten und **Mit OpenAI bewerten** wählen. Pro Lauf werden höchstens zehn Organisationen bewertet. Für grössere Listen kannst du danach «Nur unbewertete Organisationen» wählen.

Verwende ein PDF ohne sensible Informationen. Je nach Projekteinstellungen können Daten für Modelltraining verwendet werden. Beim Start sendet Fundspace den aus dem Vereins-PDF ausgelesenen Text sowie Name, Rechtsform, Ort und Zweck der angezeigten Organisationen. Das PDF, private Notizen und Registerrohdaten bleiben lokal. Einzelheiten zu möglichen Aufbewahrungsfristen stehen in den [OpenAI-Datenkontrollen](https://developers.openai.com/api/docs/guides/your-data).

## Excel und Datenhaltung

Fundspace speichert den Arbeitsstand lokal in der SQLite-Datenbank `fundspace.db`. Beim Umstieg sichert und prüft das Programm die bisherigen Daten. Nach erfolgreicher Übernahme entfernt es unveränderte, bereits gesicherte JSON- und JSONL-Dateien aus dem aktiven Ordner. Die Sicherung bleibt erhalten.

Excel enthält die sechs Spalten Organisation, Rechtsform / Typ, Ort, Zweck / Tätigkeit, Bewertung und Begründung. Das sichtbare Zusatzblatt Informationen enthält Rechercheparameter, Stand und Quellenhinweise. Technische Blätter sind ausgeblendet. Formeleinschleusung wird verhindert, ungültige XML-Zeichen werden nur in der Exportkopie ersetzt. Excel ist eine Ausgabe, kein führender Datenbestand. Änderungen in Excel werden nicht importiert.

## Daten sichern und wiederherstellen

Pausiere laufende Recherchen, warte das Ende der Bewertung ab und schliesse das Serverfenster. Kopiere den gesamten Ordner `%LOCALAPPDATA%\FundraisingFinderData` einschliesslich Datenbank und PDFs an einen geschützten Ort. Zefix-Passwort und OpenAI-Schlüssel liegen separat im Windows Credential Manager.

Sichere bei Problemen zuerst den aktuellen Stand separat. Verwende für eine Wiederherstellung eine vollständige, zur Programmversion passende Sicherung. Mische keine einzelnen Datenbankdateien. Ältere Versionen vor SQLite benötigen den vollständigen Datenbestand von vor der Migration. Spätere Änderungen werden nicht automatisch zurückübertragen.
