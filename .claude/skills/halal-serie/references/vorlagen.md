# Vorlagen

## 1. Serienbibel (`serien/<serie>/bibel.md`)

Das Beispiel ist ausgefüllt. Arbeitstitel und Figuren sind Platzhalter, bis der Nutzer ein Konzept freigibt.

```markdown
# Das Erbe (Arbeitstitel)

Logline: Der Vater stirbt. Der unterschätzte jüngste Sohn soll den verschuldeten
Familien-Großhandel retten. Der Onkel intrigiert, und die Verlobung der Schwester
droht zu platzen.
Zielgruppe: Familien, Schwerpunkt Frauen 35+ · Sprachen: de (Master), tr, ar
Strenge: Mainstream-familienfreundlich · Musik: keine Instrumente · Positionierung: Familienserie mit Werten
Stil-Baustein: stylized 3D animated family drama, warm cinematic lighting, soft shadows,
expressive faces, 9:16 vertical framing, consistent character design

## Figuren
| ID | de | tr | ar | Rolle / Ziel / Geheimnis | Stimme (je Sprache) | Outfit-Sperrtext |
|---|---|---|---|---|---|---|
| emre | Emre | Emre | Omar | jüngster Sohn, 24 · will den Laden retten · hat das Studium abgebrochen | de: <voice-id> · tr: … · ar: … | navy wool overshirt over white crew-neck tee, dark straight trousers, white sneakers |
| kemal | Onkel Kemal | Kemal Amca | العم خالد | Gegenspieler · will den Laden billig übernehmen · hat Schulden versteckt | … | charcoal three-piece suit, grey tie, silver watch |
| leyla | Leyla | Leyla | ليلى | Schwester, verlobt · will die Familie zusammenhalten | … | long dusty-rose dress, cream cardigan, beige hijab |
| ayse | Mutter Ayşe | Ayşe Anne | الأم أمينة | Witwe · Moral-Kompass | … | long olive dress, dark cardigan, black hijab |

## Orte (Anker-Bilder in figuren/ bzw. orte/)
laden_innen · buero_kemal · wohnzimmer_familie · hinterhof_lager

## Regeln der Welt
Kein Körperkontakt zwischen Nicht-Verheirateten · Lügen fliegen spätestens nach 3 Folgen auf.
```

## 2. `script.json`

```json
{
  "serie": "das-erbe",
  "folge": 1,
  "sprache": "de",
  "ergebnis_vorher": null,
  "hook": "Onkel Kemal legt Emre einen Kaufvertrag hin – einen Tag nach der Beerdigung.",
  "einstellungen": [
    {
      "id": 1,
      "ort": "buero_kemal",
      "figuren": ["kemal", "emre"],
      "kamera": "close-up on the contract sliding across the desk, then tilt up to Kemal",
      "emotion": "kühl, überlegen",
      "zeile": {"figur": "kemal", "text": "Unterschreib. Dein Vater hätte es so gewollt."},
      "visual": "dark wood office, tea glass steaming on the desk, contract in focus",
      "sfx": "Papier gleitet, Teeglas klirrt leise"
    }
  ],
  "abstimmung": {
    "frage": "Soll Emre unterschreiben?",
    "a": "Unterschreiben – die Familie braucht Geld",
    "b": "Ablehnen – erst die Bücher prüfen"
  },
  "halal_check": {"drehbuch": null, "gegengelesen_von": null}
}
```

Regeln:
- **`zeile.text`:** höchstens ~12 Wörter, 2–6 s gesprochen.
- **`visual` und `kamera`:** englisch, weil Bildmodelle Englisch am besten verstehen.
- **`abstimmung`:** beide Optionen müssen vertretbar sein. Ein echtes Dilemma, nicht „gut gegen böse".

## 3. Aufbau einer Folge (60–90 s)

| Zeit | Inhalt |
|---|---|
| 0–2 s | Mitten im Konflikt. Erster Satz = Hook, erstes Bild = stärkstes Bild (wirkt auch als Vorschaubild) |
| 0–3 s | Ab Folge 2 vorher **Ergebniskarte** (~3 s): „73 % von euch wollten …" |
| 2–10 s | Fallhöhe sichtbar: Status, Geld, Familie, Zeitdruck |
| 10–45 s | Eskalation, Schnitt alle 2–4 s, eine Zeile pro Einstellung |
| ~45 s | **Wendung** (zweiter Haken), z. B. der Verbündete ist der Verräter |
| 45–80 s | Teilweise Auflösung, kleiner Triumph (Ungerechtigkeit → Genugtuung) |
| 80–90 s | Neue offene Frage, dann **Endkarte** mit A/B-Abstimmung (~4 s) |

Spannung ohne Freizügigkeit kommt aus diesen Quellen:
- Ungerechtigkeit → Gerechtigkeit
- Verborgene Identität
- Familie und Ehre
- Verrat und Geheimnis
- Moralisches Dilemma
- Sehnsucht ohne Berührung
- Vergebung als Höhepunkt

## 4. Untertitel (ASS)

```
Style: Wort,Rubik,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,560,1
```
- Ein Wort pro Ereignis, Zeiten aus faster-whisper (`word_timestamps=True`).
- Schlüsselwörter (Namen, Geldbeträge) in der Akzentfarbe der Serie.
- Arabisch: eigene Stil-Zeile mit einer Schrift, die Arabisch kann (Rubik kann es), rechtsbündige Satzlogik prüfen.

## 5. Messgrößen pro Folge (in `folgen/NN/qa.md` notieren)

| Messgröße | Bedeutung | Erste Zielmarke (Annahme, nach 8 Folgen anpassen) |
|---|---|---|
| Aufrufe Teil N+1 / Teil N | Fesselt die Serie? | ≥ 30 % |
| Kommentare / Aufrufe | Funktioniert die Abstimmung? | ≥ 0,5 % |
| Neue Follower / Folge | Baut sich Publikum auf? | steigend |
| Durchschnittliche Wiedergabezeit | Hält der Aufbau? | ≥ 50 % der Länge |
| Verhältnis A zu B | Ist das Dilemma echt? | keine Seite über 85 % |
