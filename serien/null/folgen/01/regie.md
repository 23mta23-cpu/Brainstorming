# Regie F1 „Minus“ (cinematic-director, 06.12.2026)

Regie-Durchgang über Fassung 3 (67,3 s) mit dem Skill `cinematic-director`. Projektregeln aus `halal-serie` haben Vorrang.

## Grundlagen

- **Genre:** Psychothriller in der Hülle eines Familiendramas. Kamera driftet, Gesichter halb im Licht.
- **Format:** Social vertikal 9:16.
  - Sichere Zonen: oben etwa 12 %, unten etwa 20 %.
  - Kürzeste Einstellung 0,7 s.
- **Stillinse:** keine. Nur wenn der Nutzer einen Regisseur nennt.
- **Dialog:** nur Stufe 3–5. Das heißt: Zeile aus dem Off über einem Zuhörer, Stimme von hinten, oder nur Reaktion. Nie ein sichtbar sprechender Mund.
- **Identität:** Strings in `../../bibel.md`, wortgleich in jedem Schlüsselbild-Prompt (`ID['SELMA']` in `folge_f1.py`). Bewegungs-Prompts: Sperrsatz immer, Identitäts-String je nach Gesichtsgröße im Clip (Regel in der Bibel, Befund F1 E20).

## Szenen und Beats

| Szene | Einstellungen | Aufgabe in der Geschichte | Wendepunkt |
|---|---|---|---|
| 1 Kaltstart, Telefonat | 1–12 | Geld weg, Behr setzt sieben Tage Frist und droht der Familie | „Für Ihre Familie.“ Danach Deniz' Gerät im Protokoll, Mailbox |
| 2 Ident, Stadt | 13–14 | Atempause, Ortswechsel | – |
| 3 Wohnung | 15–25 | Selma deckt Deniz mit einer Lüge. Yasmin hat den Beweis (3:12 Uhr) | 18: Selmas Blick verrät sie, bevor sie lügt. 25: allein, Augen zu = der Preis |

**Subtext Szene 3:** Selma schützt Deniz, und damit ihr eigenes Schweigen seit 2007. Yasmin will Kontrolle und bekommt eine Wand.

## Achse Szene 3 (Wohnung)

- Yasmin steht im Zimmer links, Selma in der Tür rechts. E20 zeigt Selma nah, vorne links unscharf Yasmins Laptop, Hand und Mantelrand. Selma schaut nach bildlinks zu ihr (bis 06.12. über die Schulter, siehe F1 E20).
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
| Regel | 15–25 | Leben im Hintergrund fehlt in der Wohnung (Nutzerregel 03.12.) | Flurlampe setzt je Einstellung einmal kurz aus (`kamera.py --lampe`: 18, 20, 22, 23, 25), wie im Drehbuch für E18 vorgesehen. Astschatten im Wind im Fenster von Deniz' Zimmer (`--blaetter`: 17, 19). Ohne: 15 (Yasmin läuft selbst durchs Bild), 21 (Einschub, die Hand ist die Handlung) | erledigt, geprüft: Lampe 2–3 Bilder dunkler (oben 18 −8 %, 20 −20 %, 22 −16 %, 23 −4 %, 25 −19 %), ohne Hof; Astschatten bleiben nach dem Hochrechnen weich |
| F12 | 23 → 25 | 25 kälter als der Flur in 22/23 | 25 wie 23 nur in der Lichtfarbe an k17 angeglichen | erledigt, geprüft |
| F7 (Ort) | 20 ↔ 18, 21, 22 | Schnittbogen der fertigen Folge: In E20 steht Selma in einer weißen Tür vor einer beigen Wand, in E18, E21 und E22 vor dem langen Flur mit Deckenlampen. E20 schneidet direkt auf E21. Ursache: Der Prompt k20 beschrieb das Zimmer („plain walls“), nicht das, was die Kamera hinter Selma sieht. Zugleich Q4: E20 war die hellste Einstellung der Szene (L 41 gegen 26–36) | Neues Schlüsselbild k20 (Referenz k17 = Selma in der Tür vor dem Flur, Identitäts-String), 1 Kandidat gerechnet (Seed 420), die zwei weiteren nach bestandener Prüfung abgebrochen. Clip v1 verworfen (F1: Identitäts-String im Bewegungs-Prompt, Selma rund 15 Jahre jünger), v2 mit S1-Prompt (nur Bewegung plus Sperrsatz) genommen. Nach der Gegenprüfung zwei weitere Seeds (1320, 1420) gegen das Schlüsselbild gemessen (Korrelation der Gesichtspartie in Endgröße, Median): v2 0,665, v3 0,606 mit Bildsprung in Bild 20–22, v4 0,666. v2 bleibt (geprüft, mit Blinzeln). Bei jedem Seed wird Selmas Gesicht runder: Im Clip hat es nur etwa 25 px Augenabstand (E18: 52 px) | erledigt, geprüft, am 07.12. mit der engen E20 erneut: Schnittbogen 19→20→21 durchgehend Flur, Achse hält, L 28,3 (Nachbarn 28,5–36,1), Lampe setzt in Bild 52–53 aus |
| F19 | 20 | FastWan löscht die Terminal-Schrift (der Beweis, 3:12 Uhr), der Bildschirm wird schwarz | Terminal je Bild eingesetzt: Ecken einmal an den Rahmenkanten gemessen, dann per ECC-Ausrichtung durch alle 77 Bilder geführt. Mantel und Daumen bleiben vorne, weiche Kante herausgerechnet. Erster Versuch (dunkle Fläche je Bild suchen) lief in den Mantel aus, verworfen. Für die enge E20 (07.12.) neu: `rahmen_messen` aus Startecken und sichtbaren Kantenteilen, denn die Ecke unten rechts liegt unter dem Bildrand und die Ecke unten links hinter dem Mantel. Neue Maske für den Vordergrund: Mantel, Hand, weißer Rahmen und blasser Daumen bleiben vorne, FastWans türkise Schriftreste werden ersetzt | erledigt, geprüft: Gegenprobe an den Kanten oben 0,97, rechts 1,69, links 2,09 px. Die Unterkante ist nicht messbar, sie liegt am Bildrand, und die Probe findet dort den Rand. Bild 0, 5, 38, 50, 70, 76 in 1:1 |
| F16 | 20 | Selmas bildlinkes Auge blau-violett, das andere braun (Bibel: pale grey-green eyes). In E18 und E22 sind beide Augen kühl grau-grün (dunkle Iris-Hälfte: E18 b* ≈ −10, E22 a* ≈ −5, b* ≈ −4) | `augen_faerben`: in Endgröße je Bild Iris und alles Bläulich-Violette um die Augenpunkte auf a* −2, b* −7 gezogen, Helligkeit bleibt. Erster Versuch (nur Bläuliches entfärben) verworfen: danach waren beide Augen warm, also braun, gegen E18/E22 (Hinweis aus der Gegenprüfung) | erledigt, geprüft: beide Augen b* −5 bis −7, kein Violett mehr |
| F1 (Blocker) | 20 | Vergleichsstreifen bei gleichem Augenabstand (Schlüsselbild k20, E18, E20, E22): In E20 ist Selmas Gesicht runder, mit weicherem Kinn und vollerer Kieferpartie. Es liest sich wie eine Schwester, nicht wie dieselbe Frau. Der Skill nennt genau das F1 („a sibling rather than the same person“), und F1 blockiert unabhängig von der Punktzahl. Ursache 3 aus dem Skill: Das Gesicht ist zu klein im Bild, im Clip nur etwa 25 px Augenabstand (E18: 52 px). Drei Seeds ohne Besserung | Fix L4 des Skills, Ausschnitt statt neuem Bild: `k20e` = Ausschnitt aus k20 (x 236, y 300, 400×693), Augenabstand im Clip 48 px. Laptop mit Terminal bleibt vorne links, die Flurlampe oben. Der Bewegungs-Prompt beschreibt Yasmin nicht mehr, denn von ihr sind nur Mantelrand und Hand im Bild (F9-Gefahr). Vier Clips: v0 (Seed 1020, „the older woman“) und v3 (1320, ohne Alterswort, ohne String) machten Selma rund 15 Jahre älter, mit fallenden Lidern und weißem Rand am Kopftuch. v6 (1620) und v7 (1720) mit Identitäts-String vorne wie bei E18 halten. v7 genommen: Gesichtskorrelation zu E18 0,758, zu E22 0,742 (alt 0,592 und 0,603; E18 zu E22 0,813). Zum Schlüsselbild k20 nur 0,618, gewollt: k20 hat selbst das rundere Gesicht, Maßstab ist nach der Bibel E18/E22. Regel in der Bibel neu: String je nach Gesichtsgröße | erledigt, geprüft: Vergleichsstreifen, schmales Oval wie E18; Lippen durchgehend zu, Blinzeln in Bild 16 und 64, Blick nach bildlinks zu Yasmin; L 28,3, Lampe setzt in Bild 52–53 aus (oben −20 %) |
| F10 | 20 | In Endgröße zeigen Selmas Augen eckige weiße Formen in der Iris (Dreieck, Ringe), am stärksten in Bild 0. Der Rohclip hat sie nicht. Real-ESRGAN malt sie aus der etwa 10 px großen Iris. Geprüft: animevideov3 gemischt 0,5 (wie in der Pipeline), general-x4v3 gemischt 0,5 und rein. Nur Lanczos bleibt sauber | Augenpartie (Ellipse um jeden Augenpunkt, weicher Rand) aus der reinen Lanczos-Vergrößerung, der Rest bleibt wie E18/E22 (`augen_faerben(weich=…)`, Fix L6: Maske) | erledigt, geprüft: Bild 0, 16, 40, 52, 64, 76 vorher/nachher 2,5-fach und 1:1, keine Naht, auch in den Augenwinkeln nur Lanczos (Bild 0, 4-fach). Die Bild-zu-Bild-Änderung der Augenpartie sinkt von 4,6 auf 4,2, es kommt also kein Flimmern dazu |
| F18 (Prüfung) | 17 | Liest sich Yasmins offener Mund als Sprechen? | Selmas Frage und ihr Untertitel enden 0,1 s nach dem Schnitt, Yasmins Mund öffnet sich erst ab Bild 12 (0,5 s): Schreck, kein Sprechen | geprüft, bleibt |
| Ton | ganze Folge | −14,6 LUFS, Spitze −1,4 dBTP, Ziel ≤ −1,5 dBTP knapp verfehlt | Spitzenziel im Lautheitsdurchgang von −2 auf −2,3 | erledigt, geprüft: −14,7 LUFS, −1,7 dBTP |

**Bewusst gelassen:**
- **Szene 1, Telefon:** Blickrichtungen im Telefonat bleiben. Ein Spiegeln würde das Telefon in Nachbar-Einstellungen ans andere Ohr setzen.
- **Yasmins Identität:** hält (E5, E11, E17, E19).
- **Meine frühere Empfehlung „E17/E19 so lassen“ war falsch.** E19 schneidet direkt auf E20. Ein Blickfehler zwischen direkt aufeinanderfolgenden Einstellungen wiegt nach der Achsenregel des Skills schwerer als alles, was nur über einen Zwischenschnitt auseinanderliegt (F7, L6). Spiegeln kostet keine Neuberechnung.

## Tor 3 (Sequenz), fertige Folge 07.12.2026

Selbstbewertung auf dem Schnittbogen (25 Schnitte, `scripts/schnittbogen.py`), Helligkeit je Einstellung und Tonbett an jedem Schnitt. Schwelle 85.

| # | Gewicht | Punkte | Begründung | Abzug |
|---|---|---|---|---|
| Q1 Anschlüsse | 25 | 23 | Kleidung, Requisiten (Terminal E16 = E20), Licht und Augenfarbe (F16) halten an jedem Schnitt. Selma ist in E18, E20 und E22 dieselbe Frau (Vergleichsstreifen) | −1: E20 liegt in der Gesichtskorrelation zu E18/E22 (0,74–0,76) etwas unter E18 zu E22 (0,81). Die Augen sind heller und weicher als in E22. −1: E25 hat ein eigenes Schlüsselbild, an E18/E22 angeglichen |
| Q2 Rhythmus | 20 | 17 | ASL 2,6 s (1,1–3,8 s, Abstimmkarte 4,6 s). Szene 1 vom Dialog getragen, dann schneller zur Enthüllung (E9 2,0 s, E10 1,1 s). Szene 3: schneller Einstieg, längere Konfrontation, Stille, kurzer Schluss | −2: E3–E6 viermal 3,1–3,8 s, gleichförmiger Puls. −1: an keinem Zuschauer getestet |
| Q3 Achse | 15 | 13 | Szene 3 nach dem Spiegeln von E17/E19 durchgehend: Yasmin links, Selma rechts, Blicke passen zu E20 | −2: Telefonat in Szene 1 ohne entgegengesetzte Blickrichtungen, bewusst gelassen (siehe oben) |
| Q4 Bildlook | 15 | 12 | Szene 3 L 28,3–36,1 (E24 Sperrbildschirm ausgenommen), E20 von 41,3 auf 28,3, E23/E25 in der Lichtfarbe angeglichen | −2: E19 (L 36,1) heller als E18 (28,5), vom Fenster hinter Yasmin begründet, aber sichtbar. −1: In der engen E20 liegt die Terminalzeile „Übertragung abgeschlossen · 03:12“ bei 81–86 % Bildhöhe, also in der unteren Schutzzone. Auf TikTok kann die Beschreibung sie verdecken. Der Beweis steht mittig in E16 (37–51 %), und in E20 trägt ihn der Untertitel „3:12 Uhr hier online.“ (71 %) |
| Q5 Ton | 15 | 13 | Musik läuft durch. Tonbett an den Schnitten in Szene 3 höchstens ±2,2 dB, im Telefonat höchstens ±3,3 dB. Sprünge über 4 dB nur, wo Geräusch oder Sprache das Messfenster füllen (Warnton E1, Mailbox-Piep und Yasmins Einsatz bei 11/12, Selmas Frage endet 0,1 s nach dem Schnitt 16/17), und die gewollte Stille ab E24. Kein sichtbarer Mund spricht | −1: synthetische Stimmen. −1: die Stille ab E24 ist ein Tonwechsel am Schnitt (gewollt) |
| Q6 Geschichte | 10 | 8 | Geld weg, Frist und Drohung, Deniz' Gerät um 3:12 Uhr. Zu Hause: Beweis im Terminal, Selmas Lüge, ihr Blick verrät sie, allein am Ende, „Du weißt, warum.“ | −2: Die Verbindung Deniz → Selma schützt ihn hängt an zwei Inserts (E9, E16), die man auf dem Handy übersehen kann |
| **Summe** | 100 | **86** | Über der Schwelle, kein Blocker offen | Größte Unsicherheit: synthetische Stimmen, an keinem Zuschauer getestet (Q2, Q5) |

**Tor 3 bestanden (07.12.2026): 86 Punkte, kein Blocker offen.**

Verlauf: Am 06.12. stand die Bewertung auf 85, mit −3 für Selmas Gesicht in E20. Das war zu mild. Der Vergleichsstreifen zeigte eine andere Frau, und das ist F1, ein Blocker, kein Abzug in Q1. Tor 3 war damit nicht bestanden. Behoben wurde es durch die enge E20 (siehe F1 und F10 E20). Ein neuer Seed allein hätte nicht geholfen (siehe F7).

**Blocker:** keiner offen. Behoben: F1 E20, F1 E25, F7 E20, F9 E18, F10 E20 und F19 E20. F11: Schrift gibt es nur als gewollte Inserts und Untertitel, das Firmenschild in E14 ist übermalt.
