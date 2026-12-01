# Vorlagen

## 1. Serienbibel (`serien/<serie>/bibel.md`)

Muster: `serien/null/bibel.md`. Pflichtteile:
- Logline, Staffelfrage, Genre-Begründung
- Ton, Look (Stil-Baustein), Musik
- Figuren (höchstens 6 Sprechrollen): will/braucht, Geheimnis, Schwäche, Stimme, Outfit-Sperrtext
- Gäste
- Orte (höchstens 6) mit Halal-Risiko pro Ort
- Die Wahrheit (nur für Autoren), Enthüllungsleiter
- Romanze-Regeln
- Saaten und Ernte
- Stereotypen-Check
- Regeln der Welt

Dazu `beatsheet.md` (Muster: `serien/null/beatsheet.md`), pro Folge:
- Ereignis, Entscheidung, Wendung
- Cliffhanger mit Typ
- Abstimmung A/B mit Wirkung und Fixpunkt
- Am Ende: Selbstprüfung

## 2. `script.json`

Muster: `serien/null/folgen/01/script.json`.

**Felder pro Einstellung:**

| Feld | Inhalt |
|---|---|
| `id` | fortlaufend; in `eroeffnung` `A1`, `B1` … |
| `quelle` | `ki` (Videomodell), `code` (Insert aus Code: Bildschirme, Nachrichten, Karten, Ident) oder `ki+code` (KI-Bild mit Code-UI darüber, z. B. Handy mit Video einer Figur). **Text im Bild nie `ki`** |
| `ort`, `figuren` | IDs aus der Bibel; `stadt` = Establishing ohne Figuren, `null` = Karte oder Ident |
| `kamera`, `visual` | englisch, für das Bild-/Videomodell (nur bei `ki`) |
| `insert` | Inhalt des Code-Inserts, deutsch (nur bei `code`) |
| `emotion` | Spielanweisung, deutsch |
| `zeile` | `{figur, text, vo?}`; höchstens ~12 Wörter; `vo` = Stimme aus dem Off (Telefon, Mailbox, Lautsprecher) |
| `sfx`, `overlay`, `dauer_s` | Geräusch; Text-Einblendung in der Postproduktion (z. B. „TAG 1 · 05:58"); geplante Dauer |

**Felder pro Folge:**
- `eroeffnung`: `null` oder `{A: [...], B: [...]}`. Nur die ersten 5–10 s hängen von der letzten Abstimmung ab, der Rest ist fest.
- `abstimmung`: `{frage, a, b, wirkung_a, wirkung_b, fixpunkt}`. Beide Optionen sind vertretbar; die Abstimmung entscheidet den Weg, nicht den nächsten Fixpunkt.
- `saaten`
- `pruefung`: `{woerter, dauer_s, halal_drehbuch, gegengelesen_von}`

**Budget:**
- Deutsche Sprache läuft mit ca. 2,5 Wörtern pro Sekunde. Pro Folge höchstens ~130–170 gesprochene Wörter.
- Gesamtdauer 60–90 s. Ist sie zu lang, werden Zeilen gestrichen, keine Pausen.

## 3. Aufbau einer Folge (60–90 s)

| Zeit | Inhalt |
|---|---|
| 0–2 s | Kaltstart mitten im Konflikt. Erster Satz = Haken, erstes Bild = stärkstes Bild (wirkt auch als Vorschaubild) |
| 0–3 s | Ab Folge 2 vorher die **Ergebniskarte** (~4 s): „73 % von euch wollten …" |
| 2–10 s | Fallhöhe sichtbar: Geld, Ruf, Familie, tickende Uhr |
| 10–45 s | Eskalation durch eine Entscheidung. Schnitt alle 2–4 s, eine Zeile pro Einstellung |
| ~45 s | **Wendung** (zweiter Haken) |
| 45–80 s | Teilweise Auflösung, kleiner Sieg oder bittere Erkenntnis |
| 80–90 s | Cliffhanger (Typ wechseln, siehe `story-standard.md`), dann **Endkarte** mit A/B-Abstimmung (~4–5 s) |

## 4. Untertitel

- Erzeugen mit `scripts/wortuntertitel.py`. Stil steht im Skript: Rubik 96, weiß, schwarzer Rand, unteres Drittel.
- Einbrennen mit `fontsdir` auf `assets/fonts`, sonst ersetzt libass die Schrift ohne Warnung.
- Schlüsselwörter (Namen, Beträge) mit `--akzent` in der Akzentfarbe der Serie.
- Erkannte Wörter gegen `script.json` prüfen, vor allem Namen.

## 5. Messgrößen pro Folge (in `folgen/NN/qa.md` notieren)

| Messgröße | Bedeutung | Erste Zielmarke (Annahme, nach 8 Folgen anpassen) |
|---|---|---|
| Aufrufe Teil N+1 / Teil N | Fesselt die Serie? | ≥ 30 % |
| Kommentare / Aufrufe | Funktioniert die Abstimmung? | ≥ 0,5 % |
| Neue Follower / Folge | Baut sich Publikum auf? | steigend |
| Durchschnittliche Wiedergabezeit | Hält der Aufbau? | ≥ 50 % der Länge |
| Verhältnis A zu B | Ist das Dilemma echt? | keine Seite über 85 % |
