# Regie F1 „Minus“ (cinematic-director, 06.12.2026)

Regie-Durchgang über Fassung 3 (67,3 s) mit dem Skill `cinematic-director`. Projektregeln aus `halal-serie` haben Vorrang.

## Grundlagen

- **Genre:** Psychothriller in der Hülle eines Familiendramas. Kamera driftet, Gesichter halb im Licht.
- **Format:** Social vertikal 9:16.
  - Sichere Zonen: oben etwa 12 %, unten etwa 20 %.
  - Kürzeste Einstellung 0,7 s.
- **Stillinse:** keine. Nur wenn der Nutzer einen Regisseur nennt.
- **Dialog:** nur Stufe 3–5. Das heißt: Zeile aus dem Off über einem Zuhörer, Stimme von hinten, oder nur Reaktion. Nie ein sichtbar sprechender Mund.
- **Identität:** Strings in `../../bibel.md`, wortgleich in jedem Prompt (`ID['SELMA']` in `folge_f1.py`).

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

**Bewusst gelassen:**
- **Szene 1, Telefon:** Blickrichtungen im Telefonat bleiben. Ein Spiegeln würde das Telefon in Nachbar-Einstellungen ans andere Ohr setzen.
- **Yasmins Identität:** hält (E5, E11, E17, E19).
- **Meine frühere Empfehlung „E17/E19 so lassen“ war falsch.** E19 schneidet direkt auf E20. Ein Blickfehler zwischen direkt aufeinanderfolgenden Einstellungen wiegt nach der Achsenregel des Skills schwerer als alles, was nur über einen Zwischenschnitt auseinanderliegt (F7, L6). Spiegeln kostet keine Neuberechnung.
