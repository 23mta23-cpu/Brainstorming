# Review-Rubrik (Freigabe einer Folge)

Angelehnt an `rubric.md` aus mg-styles-15 (github.com/Vincentwei1021/mg-styles-15, MIT, © 2026 Vincentwei1021).
Hier für Drama-Folgen im 9:16-Format umgeschrieben.

**Grundsatz:** Streng bewerten, konkret begründen. Freundlichkeit hilft nicht.
- Am besten bewertet eine zweite, unabhängige Instanz (neue Sitzung, die die Folge nicht gemacht hat).
- Sonst prüft Claude selbst, mit derselben Strenge.

## 1. Ansehen

- Kontaktbogen alle 0,5 s:
  `ffmpeg -i final.mp4 -vf "fps=2,scale=270:-1,tile=8x6" -frames:v 1 kontakt.jpg`
- Bildstreifen um die schnellste Bewegung, die Wendung und den Cliffhanger.
- Dazu 5–8 Einzelbilder in voller Auflösung: Hände, Gesichter, Hintergrund (Halal!), Schrift im Bild, Kanten.
- Ton messen:
  `ffmpeg -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12`

## 2. Technische Pflicht (bestanden / nicht bestanden)

- 1080×1920, 30 fps, länger als 60 s.
- Lautheit −14 LUFS ±1, True Peak ≤ −1 dBTP, kein Clipping.
- Musik unter Dialog 12–15 dB leiser.
- Keine ungewollten Schwarzbilder oder Standbilder.
- **Untertitel:**
  - Timing synchron, Rechtschreibung korrekt, Schrift ist Rubik (keine Ersatzschrift).
  - Außerhalb der TikTok-UI-Zonen: nicht im unteren Fünftel, nicht ganz rechts.

## 3. Bewertung 1–10

Skala:
- 5 = solide Studentenarbeit
- 6 = ordentliches Template-Niveau
- 7 = professionell
- 8 = High-End
- 9 = Preis-Shortlist

Die meisten ersten Fassungen verdienen 5–7. Nicht schönrechnen.

| Dimension | Prüffrage |
|---|---|
| `hook` | Hält das erste Bild und der erste Satz (0–2 s) den Daumen an? |
| `story` | Versteht man die Folge beim ersten Sehen? Gibt es Entscheidung, Wendung und Cliffhanger nach `story-standard.md`? Untertext statt Erklär-Dialog? |
| `spannung` | Steigt die Kurve? Macht die Abstimmung Lust, zu kommentieren? |
| `schauspiel` | Mimik passend zur Zeile, Lippen synchron, Figuren konsistent (Gesicht, Outfit-Sperrtext) |
| `bild` | Komposition, Licht, Kontinuität zwischen Einstellungen. Keine KI-Artefakte (Hände, Augen, Schrift, verschmelzende Objekte) |
| `ton` | Stimmen klar und konsistent, Musik trägt die Emotion, Geräusche glaubwürdig, Mischung |
| `schnitt` | Rhythmus, Übergänge, Karten (Ergebnis/Frage) sauber eingebunden |

**Halal:** nicht bewertet, sondern bestanden / nicht bestanden nach `halal-richtlinie.md`. Ein Verstoß bedeutet keine Freigabe.

## 4. Ergebnis

- **Tabelle** der Werte, dazu kritische Punkte: Technik-Pflicht verletzt, Halal-Verstoß, Ersatzschrift, wirkt wie KI-Template.
- **5–10 Korrekturen, nach Wirkung sortiert.** Jede mit:
  - Zeitcode
  - was zu sehen ist
  - warum es stört
  - wie konkret (Einstellung neu erzeugen mit Prompt-Änderung X, Schnitt um N Frames, Pegel ±dB)
- **Mindestens eine Korrektur hebt den Wow-Faktor,** nicht nur Politur.

**Freigabe:** Technik bestanden, Halal bestanden, keine kritischen Punkte, jede Dimension mindestens 7. Ziel ist 8+.

Nach der Überarbeitung: alte Fassung als `final/vN.mp4` behalten, neu rendern, erneut prüfen.
