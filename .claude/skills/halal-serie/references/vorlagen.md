# Vorlagen

## 1. Serienbibel (`serien/<serie>/bibel.md`)

Das Beispiel ist ausgefüllt. Titel, Plot und Figuren sind Platzhalter, bis der Nutzer ein Konzept freigibt.

```markdown
# Das Konto (Arbeitstitel)

Logline: Am Morgen der großen Finanzierungsrunde fehlen 2,4 Mio. € auf dem Konto
von Yasmins Logistik-Startup. Der Zugriff kam vom Laptop ihres kleinen Bruders,
und ihre Mutter lügt, um ihn zu decken. Der Investor gibt ihr 7 Tage.
Staffelfrage: Wer hat das Geld genommen, und warum lügt Mama?
Welt: Frankfurt heute · Sprache: nur Deutsch · Zielgruppe: Familien, Schwerpunkt Frauen 35+
Strenge: Mainstream-familienfreundlich · Musik: instrumentale Hintergrundmusik · Positionierung: Familienserie mit Werten
Stil-Baustein: stylized 3D animated drama, cinematic lighting, modern German city, expressive faces,
9:16 vertical framing, consistent character design
Musik-Stil: pulsierende Thriller-Underscore (Synth-Bass, Streicher-Ostinato), ruhige Klavier-Momente für Familie

## Figuren
| ID | Name | Rolle · Ziel / Bedürfnis · Geheimnis · Schwäche | Stimme | Outfit-Sperrtext |
|---|---|---|---|---|
| yasmin | Yasmin (29) | Gründerin · will die Firma retten / muss lernen zu vertrauen · hat eine Zahl im Pitch geschönt · Kontrollzwang | <voice-id> | camel wool coat over cream turtleneck, wide black trousers, white sneakers, navy hijab |
| deniz | Deniz (22) | Bruder, Informatikstudent · will raus aus Yasmins Schatten · wird erpresst · Stolz | … | oversized grey hoodie, dark cargo trousers, black sneakers |
| selma | Selma (54) | Mutter, Oberärztin · will die Familie schützen · kennt den Erpresser · schweigt zu lange | … | long dark-green coat, cream blouse, wide trousers, black hijab |
| daniel | Daniel (36) | Mitgründer und Finanzchef, Gegenspieler · hält Yasmins Expansion für den Untergang und will die Firma „retten" · hat mit dem Investor einen Nebendeal · charmant, kalt | … | navy suit, white shirt, no tie, silver watch |

## Orte (Anker-Bilder in orte/)
startup_loft · glasbuero_daniel · wohnung_familie · klinik_flur · tiefgarage

## Saaten (offen → Folge der Ernte)
- Deniz' zweites Handy (F1 → F5)
- Selmas verpasster Anruf um 3:12 Uhr (F2 → F10)
```

## 2. `script.json`

```json
{
  "serie": "das-konto",
  "folge": 1,
  "ergebnis_vorher": null,
  "hook": "Yasmin starrt um 6 Uhr morgens auf das Firmenkonto: minus 2,4 Millionen.",
  "musik": "dunkler Synth-Puls, ab der Wendung Streicher-Ostinato",
  "einstellungen": [
    {
      "id": 1,
      "ort": "startup_loft",
      "figuren": ["yasmin"],
      "kamera": "extreme close-up on her eyes lit by laptop glow, slow push-in",
      "emotion": "Schock, dann eiskalte Konzentration",
      "zeile": {"figur": "yasmin", "text": "Das kann nicht sein. Nicht heute."},
      "visual": "empty startup loft before dawn, city lights through glass wall, coffee cup next to laptop",
      "sfx": "Server-Lüfter, entfernte S-Bahn"
    }
  ],
  "abstimmung": {
    "frage": "Was soll Yasmin tun?",
    "a": "Polizei rufen – auch wenn es Deniz trifft",
    "b": "Selbst ermitteln – 7 Tage, kein Wort zu niemandem"
  },
  "halal_check": {"drehbuch": null, "gegengelesen_von": null}
}
```

Regeln:
- **`zeile.text`:** höchstens ~12 Wörter, 2–6 s gesprochen. Untertext statt Erklärung (`story-standard.md`).
- **`visual` und `kamera`:** englisch, weil Bildmodelle Englisch am besten verstehen.
- **`abstimmung`:** beide Optionen vertretbar. Ein echtes Dilemma, nicht „gut gegen böse".
  Die Abstimmung entscheidet den Weg, nicht den nächsten großen Wendepunkt.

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
