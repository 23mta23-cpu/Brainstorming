# Halal-Richtlinie

Gilt für Drehbuch, Bild, Clip, Ton, Karte, Thumbnail, Beschreibung und Hashtags. Sprache: nur Deutsch (Nutzerentscheidung 01.12.2026).

**Strenge:** Mainstream-familienfreundlich (Standard).
- Gelehrte sind sich nicht in allem einig, etwa bei Musik, bei der Darstellung von Frauen und bei Animation von Lebewesen.
- Die gewählte Stufe steht in der `bibel.md` jeder Serie.
- Wird sie strenger, wird diese Liste strenger. Sie wird nie lockerer.

## 1. Nicht erlaubt

| Bereich | Nicht erlaubt |
|---|---|
| Rauschmittel | Alkohol, Bars, Clubs, Weingläser oder Flaschen im Bild (auch Hintergrund), Zigaretten, Shisha, Drogen |
| Glücksspiel | Wetten, Casino, Lotto als Erfolgsweg |
| Intimität | Sex, Küsse, Andeutungen, Bettszenen, Umarmung oder Händchenhalten zwischen nicht verheirateten Figuren, Flirt-Posen |
| Kleidung | Enge, kurze oder durchsichtige Kleidung, tiefe Ausschnitte, Badekleidung. Gilt für Frauen **und** Männer |
| Posen | Aufreizende Posen, Kamera, die auf Körper zoomt |
| Übersinnliches | Magie, Flüche, Wahrsagerei, Horoskope, Talismane als wirksam dargestellt |
| Religion | Spott über Religion; Darstellung von Propheten; Koranverse als Deko; religiöse Symbole beliebig im Bild |
| Sprache | Fluchen, Beleidigungen unter der Gürtellinie, Gotteslästerung |
| Gewalt | Blut, Folter, Gewalt als Spaß |
| Werte | Respektlosigkeit gegenüber Eltern als Gewinnerstrategie, Rache als Happy End, Lüge oder Betrug, die belohnt werden |
| Geld | Zinsgeschäfte als Weg zum Erfolg (Schulden als Problem sind erlaubt) |
| Musik | Songs mit Gesang/Texten, Chart-Titel, Musik ohne kommerzielle Nutzungsrechte. **Erlaubt (Nutzerentscheidung 01.12.2026):** instrumentale Hintergrundmusik, unter Dialog abgesenkt |

## 2. Erlaubt, aber nur mit Folgen

Lüge, Betrug, Neid, Intrige und Hochmut beim Gegenspieler sind der Motor der Spannung.
- Die Geschichte belohnt sie nie: Es folgen Konsequenzen, Reue oder Vergebung.
- Streit zwischen Familienmitgliedern ist erlaubt, ohne Demütigung der Eltern.

## 3. Gefühle und Beziehungen (moderne Welt)

- Romantik ist Nebenstrang, nie Hauptmotor. Kein Körperkontakt zwischen Nicht-Verheirateten.
- Keine Abgeschiedenheit: Nicht-Verheiratete nie allein in geschlossenen Räumen (Archiv, leeres Büro bei Nacht, Auto). Offene, einsehbare Orte sind erlaubt.
- Ehepaare dürfen sich die Hand halten.
- Spannung durch Zurückhaltung: ein Blick, ein Zögern, ein Gespräch im Beisein anderer.
- Nicht erzählen: Verwandten-/Cousin-Ehe, arrangierte Ehe, Brautwerbung über die Familien.
  Weitere Story-Ausschlüsse stehen in `story-standard.md` §1.

## 4. Getränke, Orte, Kleidung (Standardbild)

- **Getränke:** Tee, Kaffee, Wasser, Saft, Ayran.
- **Orte:** moderne Großstadt; Wohnung, Büro, Startup-Loft, Klinik, Kanzlei, Café (ohne Alkohol), Uni, Park, Auto, Tiefgarage.
- **Kleidung:** locker, lange Ärmel und Hosen bzw. Röcke, für alle Figuren.
  - Kopftuch oder Abaya sind **keine Pflicht** (Nutzerentscheidung 01.12.2026).
  - Wer eines trägt, legt die Bibel pro Figur fest, und dann konsequent in jedem Bild.

## 5. Prompt-Bausteine (in jedem Bild- und Videoprompt)

**Halal-Baustein (positiv, immer anhängen):**
```
modest clothing, loose fit, long sleeves, long trousers or long skirts; beverages only tea, coffee, water or juice; family-friendly scene; respectful distance between men and women
```

**Ausschluss-Baustein** (als Negativ-Prompt, sonst wörtlich anhängen):
```
no alcohol, no wine glass, no bottles, no bar, no club, no cigarettes, no kissing, no hugging between man and woman, no hand holding, no revealing or tight clothing, no cleavage, no bare shoulders, no religious symbols, no text artifacts
```

**Outfit-Sperrtext je Figur** (aus `bibel.md`), wörtlich, z. B.:
```
Emre: navy wool overshirt over white crew-neck tee, dark straight trousers, white sneakers
```

## 6. Prüfablauf

| Wann | Wer | Was |
|---|---|---|
| Drehbuch | Claude | Liste 1–3 Zeile für Zeile; Ergebnis kurz in `qa.md` |
| Drehbuch, Folgen 1–10 | religiös kundige Person | Gegenlesen, Freigabe in `qa.md` vermerken |
| Jeder Clip | Claude | Mittel-Frame und 4 weitere Frames als Kontaktbogen ansehen (`ffmpeg … tile`); Liste 1 + 4 |
| Fertige Folge | Claude + Nutzer | Gesamtvideo, Beschreibung, Hashtags, Thumbnail |

Ein durchgefallener Clip wird **neu erzeugt**. Nicht wegschneiden, nicht verpixeln.

Zweifelsfall: weglassen und in `qa.md` als offene Frage an den Nutzer notieren.
