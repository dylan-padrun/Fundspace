# Phase B · Drei Arbeitsweisen für Fundspace

Phase A ist fachlich abgenommen. Die folgenden Entwürfe setzen die bestätigten Nutzerwege und den Entscheid zum OpenAI-Hinweis um. Jede HTML-Datei lässt sich einzeln in einem lokalen Browser öffnen. Bedienelemente wirken auf fiktive Daten im Arbeitsspeicher. Neu laden stellt den Ausgangszustand wieder her.

| Entwurf | Erste Aufgabe zum Ausprobieren | Stärke und Grenze der Variante |
|---|---|---|
| [A · Geführte Recherche](44B/A.html) | Wähle Thun, zwei Rechtsformen, zähle und starte einen begrenzten Download. | Der nächste Schritt ist sofort sichtbar. Wer eine bestehende Liste sucht, muss zuerst «Meine Recherchen» öffnen. |
| [B · Meine Arbeit](44B/B.html) | Öffne den pausierten Arbeitsstand und sichere seine 72 Organisationen als Registerliste. | Status und Fortsetzung sind am Einstieg greifbar. Die Liste selbst folgt erst im Detail. |
| [C · Organisationsliste](44B/C.html) | Öffne «Diese Recherche bewerten», filtere auf «Weitere Abklärung erforderlich» und wähle zwei verschiedene Organisationen. | Liste und Prüfhandlung stehen auf breiten Bildschirmen nebeneinander. Auf schmalen Ansichten folgt das Detail unter der scrollbaren Tabelle. Diesen Wechsel gezielt mit der Tastatur testen. |

**Empfehlung zur Auswahl:** B eignet sich als Ausgangspunkt für die tägliche Arbeit. Die geführte Neuanlage aus A deckt die Erstnutzung ab. C bietet einen konkreten Vorteil, sobald jemand mehrere Organisationen nacheinander prüft. Ob die seitliche Detailansicht ihren Platzbedarf rechtfertigt, ist eine offene Frage für die praktische Abnahme.

## Fachlicher Entscheid zum PDF

Für alle Entwürfe gilt der Nutzerentscheid nach Phase A. Vor dem manuellen OpenAI-Start steht «Verwende ein Vereins-PDF ohne sensible Daten.» Daneben nennt Fundspace den Empfänger, den ausgelesenen PDF-Text, die vier Organisationsfelder, mögliche Kosten, das Lauflimit und die von den Einstellungen abhängige mögliche Trainingsnutzung. Die Person startet direkt mit «Mit OpenAI bewerten». Eine Textvorschau, Auszugswahl oder zusätzliche Bestätigung entfällt. Die lokale Ollama-Aktion ist separat beschriftet.

Dieser Entscheid löst für das Redesign die offene Frage aus Phase A. Der bestehende Streamlit-Stand zeigt noch eine Vorschau. Bei einer später freigegebenen Umsetzung sind FR-009, Dokument 43 sowie die betroffenen UI- und Vorschautests an den Entscheid anzupassen. Änderungen an Umfang, Empfänger oder technischer Prüfung der Daten ergeben sich daraus nicht.

## Vergleich mit denselben Aufgaben

Die beiden Ausgangslisten stammen aus derselben synthetischen Recherchegemeinde und tragen denselben Zeitstempel. Ihre Rechtsformen unterscheiden sie. Die grössere Liste umfasst 346 Registertreffer, einen gewählten Umfang von 120, 80 verarbeitete Einträge und 72 gespeicherte Organisationen. Für «Verein Beispiel» sind bei Ollama 12 geeignet, 20 abzuklären, 16 ungeeignet, 18 unbewertet, 4 veraltet und 2 fehlgeschlagen. Die zweite Liste enthält 38 Stiftungen.

| Weg | Aufgabe im Entwurf | Zu beobachten |
|---|---|---|
| J1 | Unter «Testzustand wählen» die fehlende Einrichtung wählen. Kataloge laden, erste Recherche durchführen, Registerliste herunterladen. | Gelingt der Weg ohne Profil und ohne Kontakt mit der KI-Seite? |
| J2 | Gemeinden und Rechtsformen wählen. Zählen, zurückgehen und Kriterien ändern. Null Treffer sowie Zählfehler ausprobieren. | Erkennt die Person die Voraussetzung für den nächsten Schritt und die Bedeutung des Limits? |
| J3 | Eine pausierte Recherche fortsetzen, Pause anfordern und den Teilstand öffnen. Den Zustand «Unterbrochener Auftrag» ausprobieren. | Kann sie erklären, wann der Download tatsächlich pausiert und wie er wieder startet? |
| J4 | Von den beiden Thuner Listen die Stiftungsliste öffnen. Im Detail eine Organisation mit Quelle ergänzen, suchen und zur Übersicht zurückkehren. | Richtige Liste, nachvollziehbare Ergänzung, Rückweg ohne neuen Abruf. |
| J5 | Erst Liste A bewerten, dann über das Detail der Stiftungsliste zur KI wechseln. Ein neues Profil anlegen. Vor einem externen Lauf den Anbieter bewusst auswählen. | Sind Liste, Profil, Empfänger und mögliche Kosten vor Start klar? Erfolgt der Wechsel ohne Bewertung? |
| J6 | Offene fachliche Abklärungen finden. Einen Fall öffnen und den Prüfschritt nennen. Danach nur fehlgeschlagene Fälle für den Lauf wählen. | Werden Ansichtsfilter und Laufumfang auseinandergehalten? |
| J7 | Bei aktiver Namenssuche beide Exportarten aufrufen. | Erkennt die Person, welcher Stand und wie viele Zeilen in der Datei wären? Der Entwurf zeigt eine Downloadbestätigung. |
| J8 | Registerverbindung prüfen, Katalog aktualisieren, Anbieter wechseln, lesbares oder gescanntes Beispieldossier ausprobieren. | Werden gespeicherter Zugang, letzte Prüfung, PDF-Wechsel und veraltete Ergebnisse verstanden? |

## Bedienung und Design

- **Rückwege.** «Meine Recherchen» führt aus dem Auftrag zur Übersicht. Der Direktwechsel zur KI übernimmt die konkrete Liste. «Zur Recherche» kehrt dorthin zurück. Die Profilanlage bietet den Rückweg zur Vorbereitung. Die Hauptnavigation erlaubt den direkten Bereichswechsel.
- **Tastatur.** Tab und Umschalt+Tab bewegen den Fokus, Enter oder Leertaste aktivieren native Schaltflächen. Select-Felder unterstützen Pfeiltasten. Bei Seitenwechsel erhält die Überschrift den Fokus. Organisationsauswahl hält die Scrollposition der Tabelle. Schmale Ansichten stapeln die Spalten.
- **Visuelle Grundlage für B.** Navy #16243A im Kopf, helle Arbeitsfläche #F3F5F8, weisse Karten, Primäraktion #2053B7. Manrope für die Wortmarke und Inter für die Oberfläche, soweit lokal installiert, sonst Systemschrift. Haupttitel 28–42 px, Kartenüberschrift 21 px, Fliesstext 16 px. Flexible Kartenabstände von 16–32 px. Status zusätzlich als Text, Fokus über eine 3-px-Kontur. Fehlermeldungen erscheinen im Statusbereich und nennen den möglichen Rückweg.
- **Bewusst vereinfachte Funktionen.** Name und Herkunft genügen zur manuellen Musterergänzung. PDF-Auswahl, Modellzugriff, Zugang, Registerantworten, Inferenz und Export sind Simulationen. Anbieterwahl wird im Entwurf sofort wirksam. Die Zeitsteuerung zeigt wenige repräsentative Fortschrittsschritte. Ein laufender simulierter KI-Aufruf wird beim Navigieren verworfen. Geräteübergreifende Darstellung, Verhalten realer Worker, technische Versionsprüfungen und vollständige Featureparität gehören zur späteren Prüfung.

## Prüfung und Übergabe

Die eingebetteten Skripte aller drei Ausgabedateien wurden mit Node.js und einem simulierten Dokument- und Timerkontext ausgeführt. Je Variante wurden Einstieg, Katalogeinrichtung, Schrittsperre, positiver Zählpfad, Start, Pause, Fortsetzung, Kontextwechsel zur Stiftungsliste, OpenAI-Hinweis und Limit von zehn Bewertungen, Exportumfang, Ergebnisfilter, unlesbares Dossier, Veraltung nach PDF-Ersatz, manuelle Ergänzung, Nulltreffer und Fehlerzustand geprüft. Die Sollvergleiche bestanden. Es gab keine Übertragung an Register oder KI-Anbieter.

Eine tatsächliche visuelle Browser-, Tastatur- und Nutzerabnahme steht aus. Für einen separat organisierten Vergleich die Reihenfolge A/B/C zwischen drei bis fünf Teilnehmenden wechseln. Je Aufgabe Abschluss ohne Hilfe, Zeit, Rücksprünge und falsch gewählte Liste oder Profil protokollieren. Ein versehentlicher externer Start oder eine Verwechslung beim Start erfordert eine Überarbeitung. Eine gemessene Überlegenheit einer Variante liegt bisher nicht vor.

**Entscheid B:** Designrichtung anhand der drei Entwürfe auswählen. Für einen separat freizugebenden technischen Nachweis empfehle ich den Weg «pausierte Recherche finden → Teilstand exportieren → dieselbe Liste für den Verein öffnen» sowie den fünfstufigen Erstimport aus Arbeitspaket 44. Für optimiertes Streamlit und React mit FastAPI sollen dabei dieselben synthetischen Daten und Erfolgskriterien gelten.
