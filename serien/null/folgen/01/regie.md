# Regie F1 „Minus“ (cinematic-director, 06.12.2026)

Regie-Durchgang über Fassung 3 (67,3 s) mit dem Skill `cinematic-director`. Projektregeln aus `halal-serie` haben Vorrang.

## Grundlagen

- **Genre:** Psychothriller in der Hülle eines Familiendramas. Kamera driftet, Gesichter halb im Licht.
- **Format:** Social vertikal 9:16.
  - Sichere Zonen: oben etwa 12 %, unten etwa 20 %.
  - Kürzeste Einstellung 0,7 s.
- **Stillinse:** keine. Nur wenn der Nutzer einen Regisseur nennt.
- **Dialog:** nur Stufe 3–5. Das heißt: Zeile aus dem Off über einem Zuhörer, Stimme von hinten, oder nur Reaktion. Nie ein sichtbar sprechender Mund.
- **Identität:** Strings in `../../bibel.md`, wortgleich in jedem Schlüsselbild-Prompt (`ID['SELMA']` in `folge_f1.py`). Bewegungs-Prompts nach S1: nur Veränderung plus Sperrsatz (siehe F1-Befund E20).

## Szenen und Beats

| Szene | Einstellungen | Aufgabe in der Geschichte | Wendepunkt |
|---|---|---|---|
| 1 Kaltstart, Telefonat | 1–12 | Geld weg, Behr setzt sieben Tage Frist und droht der Familie | „Für Ihre Familie.“ Danach Deniz' Gerät im Protokoll, Mailbox |
| 2 Ident, Stadt | 13–14 | Atempause, Ortswechsel | – |
| 3 Wohnung | 15–25 | Selma deckt Deniz mit einer Lüge. Yasmin hat den Beweis (3:12 Uhr) | 18: Selmas Blick verrät sie, bevor sie lügt. 25: allein, Augen zu = der Preis |

**Subtext Szene 3:** Selma schützt Deniz, und damit ihr eigenes Schweigen seit 2007. Yasmin will Kontrolle und bekommt eine Wand.

## Achse Szene 3 (Wohnung)

- Yasmin steht im Zimmer links, Selma in der Tür rechts. So zeigt es E20 (über die Schulter).
- Yasmin dreht sich in E17 nach rechts zu Selmas Stimme und schaut in E19 nach rechts. Beide Nahaufnahmen sind gespiegelt aus k18.
- Selma schaut zur Kamera oder leicht nach links (E18, E22).
- Hinter Yasmin (E17, E19): Fenster links, braune Tür rechts.

## QC-Befunde und Entscheidungen

| Code | Einstellung | Befund | Entscheidung | Stand |
|---|---|---|---|---|
| F7 | 17, 19 → 20 | Blick über die Achse: in E17 dreht Yasmin den Kopf nach links, in E19 schaut sie nach links, E20 stellt Selma aber rechts von ihr hin | E17 und E19 gespiegelt (Schnitt, keine Neuberechnung). Nur E19 zu spiegeln hätte Tür und Fenster zwischen E17 und E19 vertauscht | erledigt |
| F12 | 22 → 23 | Lichtsprung: warmer Flur in E22, kalt-grüner Flur in E23 | E23 nur in der Lichtfarbe an k17 angeglichen, Helligkeit bleibt (`--nur-farbe`) | erledigt, geprüft |
| F1 (Blocker) | 25 | Selma hat ein anderes, älteres Gesicht. Ursache: „fear and guilt“ in Extremnah, Anker statt Bildschirm-Gesicht als Referenz | Neues Schlüsselbild k25: Referenz k19, Identitäts-String, Verhalten statt Gefühl, Nahaufnahme statt Extremnah. 3 Kandidaten gegen E22/E18 im gleichen Maßstab: Seed 625 (dünne, gebogene Brauen, schmale Lippen); 425 dunkler und schwerer, 525 rundere Brauen | erledigt, geprüft |
| F16 | 25 | Neuer Clip w25: FastWan macht aus dem Schatten am rechten Nasenflügel einen goldenen Nasenring, in jedem Bild | Übermalt (`nasenring_weg`: goldene Pixel aller Bilder als eine Maske, 769 px). Lippen zu, Augen schließen sich und bleiben zu | erledigt, geprüft: 1:1 kein Ring, liest sich als Schatten am Nasenflügel |
| F2 | 18 | Selma ist eine Pose ohne Reaktion auf Yasmins Frage | Neuer Clip, 2 Versuche. v1: Blick geht zweimal zu Boden und zurück, endet nach links zu Yasmin, Lippen zu. v2: nur Blinzeln | v1 genommen, geprüft |
| F9 | 18 | In beiden Versuchen blitzen am linken Rand (< 25 px) ein Gesicht und etwas Blaues auf (Schlitzbild über alle Bilder) | Ausschnitt 40 px vom linken Rand (wie früher bei E19) | erledigt, geprüft: Schlitzbild ohne Gesicht, das Blau ist jetzt ein ruhiger Reflex am Türrahmen |
| Regel | 15–25 | Leben im Hintergrund fehlt in der Wohnung (Nutzerregel 03.12.) | Flurlampe setzt je Einstellung einmal kurz aus (`kamera.py --lampe`: 18, 20, 22, 23, 25), wie im Drehbuch für E18 vorgesehen. Astschatten im Wind im Fenster von Deniz' Zimmer (`--blaetter`: 17, 19). Ohne: 15 (Yasmin läuft selbst durchs Bild), 21 (Einschub, die Hand ist die Handlung) | erledigt, geprüft: Lampe 2–3 Bilder dunkler (oben 18 −8 %, 20 −8 %, 22 −16 %, 23 −4 %, 25 −19 %), ohne Hof; Astschatten bleiben nach dem Hochrechnen weich |
| F12 | 23 → 25 | 25 kälter als der Flur in 22/23 | 25 wie 23 nur in der Lichtfarbe an k17 angeglichen | erledigt, geprüft |
| F7 (Ort) | 20 ↔ 18, 21, 22 | Schnittbogen der fertigen Folge: In E20 steht Selma in einer weißen Tür vor einer beigen Wand, in E18, E21 und E22 vor dem langen Flur mit Deckenlampen. E20 schneidet direkt auf E21. Ursache: Der Prompt k20 beschrieb das Zimmer („plain walls“), nicht das, was die Kamera hinter Selma sieht. Zugleich Q4: E20 war die hellste Einstellung der Szene (L 41 gegen 26–36) | Neues Schlüsselbild k20 (Referenz k17 = Selma in der Tür vor dem Flur, Identitäts-String), 3 Kandidaten, Seed 420. Clip v1 verworfen (F1: Identitäts-String im Bewegungs-Prompt, Selma rund 15 Jahre jünger), v2 mit S1-Prompt (nur Bewegung plus Sperrsatz) genommen | erledigt, geprüft: Schnittbogen 19→20→21 durchgehend Flur, Achse hält, L 31,2 (Nachbarn 28,5–36,1), Lampe setzt in Bild 52–53 aus |
| F19 | 20 | FastWan löscht die Terminal-Schrift (der Beweis, 3:12 Uhr), der Bildschirm wird schwarz | Terminal je Bild eingesetzt: Ecken einmal an den Rahmenkanten gemessen, dann per ECC-Ausrichtung durch alle 77 Bilder geführt (Gegenprobe an den drei sichtbaren Kanten: im Mittel 0,8 px). Mantel und Daumen bleiben vorne, weiche Kante herausgerechnet. Erster Versuch (dunkle Fläche je Bild suchen) lief in den Mantel aus, verworfen | erledigt, geprüft (Bild 5, 38, 70 in 1:1) |
| F16 | 20 | Selmas bildlinkes Auge blau-violett, das andere braun (Bibel: pale grey-green eyes) | In Endgröße je Bild um die Augenpunkte alles Bläuliche auf Grau-Grün gezogen, Helligkeit bleibt (`augen_entfaerben`) | erledigt, geprüft: bläuliche Pixel je Bild von bis zu 257 auf höchstens 8 |
| F18 (Prüfung) | 17 | Liest sich Yasmins offener Mund als Sprechen? | Selmas Frage und ihr Untertitel enden 0,1 s nach dem Schnitt, Yasmins Mund öffnet sich erst ab Bild 12 (0,5 s): Schreck, kein Sprechen | geprüft, bleibt |
| Ton | ganze Folge | −14,6 LUFS, Spitze −1,4 dBTP, Ziel ≤ −1,5 dBTP knapp verfehlt | Spitzenziel im Lautheitsdurchgang von −2 auf −2,3 | erledigt, geprüft: −14,7 LUFS, −1,7 dBTP |

**Bewusst gelassen:**
- **Szene 1, Telefon:** Blickrichtungen im Telefonat bleiben. Ein Spiegeln würde das Telefon in Nachbar-Einstellungen ans andere Ohr setzen.
- **Yasmins Identität:** hält (E5, E11, E17, E19).
- **Meine frühere Empfehlung „E17/E19 so lassen“ war falsch.** E19 schneidet direkt auf E20. Ein Blickfehler zwischen direkt aufeinanderfolgenden Einstellungen wiegt nach der Achsenregel des Skills schwerer als alles, was nur über einen Zwischenschnitt auseinanderliegt (F7, L6). Spiegeln kostet keine Neuberechnung.

## Tor 3 (Sequenz), fertige Folge 06.12.2026

Selbstbewertung auf dem Schnittbogen (25 Schnitte, `scripts/schnittbogen.py`), Helligkeit je Einstellung und Tonbett an jedem Schnitt. Schwelle 85.

| # | Gewicht | Punkte | Begründung | Abzug |
|---|---|---|---|---|
| Q1 Anschlüsse | 25 | 21 | Kleidung, Requisiten (Terminal E16 = E20) und Licht halten an jedem Schnitt | −3: Selmas Gesicht in E20 (Halbnah) runder und weicher als in E18; erkennbar an Kopftuch, Mantel, Alter und grauen Augen, aber nicht das schmale Oval der Bibel. −1: E25 eigenes Schlüsselbild, an E18/E22 angeglichen |
| Q2 Rhythmus | 20 | 17 | ASL 2,6 s (1,1–3,8 s, Abstimmkarte 4,6 s). Szene 1 vom Dialog getragen, dann schneller zur Enthüllung (E9 2,0 s, E10 1,1 s). Szene 3: schneller Einstieg, längere Konfrontation, Stille, kurzer Schluss | −2: E3–E6 viermal 3,1–3,8 s, gleichförmiger Puls. −1: an keinem Zuschauer getestet |
| Q3 Achse | 15 | 13 | Szene 3 nach dem Spiegeln von E17/E19 durchgehend: Yasmin links, Selma rechts, Blicke passen zu E20 | −2: Telefonat in Szene 1 ohne entgegengesetzte Blickrichtungen, bewusst gelassen (siehe oben) |
| Q4 Bildlook | 15 | 13 | Szene 3 L 28,5–36,1 (E24 Sperrbildschirm ausgenommen), E20 von 41,3 auf 31,2, E23/E25 in der Lichtfarbe angeglichen | −2: E19 (L 36,1) heller als E18 (28,5), vom Fenster hinter Yasmin begründet, aber sichtbar |
| Q5 Ton | 15 | 13 | Musik läuft durch. Tonbett an den Schnitten in Szene 3 höchstens ±2,2 dB, im Telefonat höchstens ±3,3 dB. Sprünge über 4 dB nur durch Geräusche (Warnton E1, Mailbox-Piep E11/12, Laptop-Ton E16) und die gewollte Stille ab E24. Kein sichtbarer Mund spricht | −1: synthetische Stimmen. −1: die Stille ab E24 ist ein Tonwechsel am Schnitt (gewollt) |
| Q6 Geschichte | 10 | 8 | Geld weg, Frist und Drohung, Deniz' Gerät um 3:12 Uhr. Zu Hause: Beweis im Terminal, Selmas Lüge, ihr Blick verrät sie, allein am Ende, „Du weißt, warum.“ | −2: Die Verbindung Deniz → Selma schützt ihn hängt an zwei Inserts (E9, E16), die man auf dem Handy übersehen kann |
| **Summe** | 100 | **85** | Genau auf der Schwelle | Größte Unsicherheit: Selmas Gesicht in E20 |

**Blocker:** keiner offen. F1 E25, F7 E20, F9 E18 und F19 E20 sind behoben. F11: Schrift gibt es nur als gewollte Inserts und Untertitel, das Firmenschild in E14 ist übermalt.
