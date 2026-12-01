---
name: halal-serie
description: Produktionspipeline für fesselnde, halal-konforme KI-Kurzserien (Familiendrama, 9:16, TikTok) mit Zuschauer-Abstimmung am Folgenende, plus Erklärvideos (Format D). Nutze diesen Skill, sobald eine Serie, Folge, Figur, ein Drehbuch, eine Abstimmungskarte, ein Thumbnail oder ein Erklärvideo für dieses Projekt entstehen soll. Er verbindet die mitgelieferten Skills vox-explainer, bang-motion und claude-drawing und legt fest, wo deren Voreinstellungen überschrieben werden.
---

# Halal-Serie: Produktionspipeline

Ziel: Fortsetzungsserien von 60–90 s, die fesseln, ohne Freizügigkeit, Alkohol, Sex, Magie oder Ähnliches.
Jede Folge endet mit einer A/B-Frage. Die nächste Folge erscheint innerhalb von 24 h und beginnt mit dem Ergebnis.

**Pflicht vor jedem Schritt:** `references/halal-richtlinie.md`.
**Vorlagen** (Serienbibel, `script.json`, Folgenaufbau, Prompt-Bausteine, Messgrößen): `references/vorlagen.md`.

## Was welcher Baustein kann und was nicht

| Baustein | Einsatz hier | Grenze |
|---|---|---|
| **Claude** (dieser Skill) | Serienbibel, Drehbuch, Abstimmung, Halal-Prüfung, Schnittplan | – |
| **vox-explainer** | Erklärvideos (Format D) komplett. Für Drama: Prinzipien „Stimme zuerst", Stil-Anker, Projektordner, ffmpeg-Rezepte | Nur ein Erzähler, Bewegung bewusst minimal, 16:9-Voreinstellung |
| **bang-motion** | Serien-Intro, Ergebniskarte, Endkarte mit Frage, Rückblick, animierte Texte | Keine Dialogszenen mit Lippenbewegung |
| **claude-drawing** | Thumbnails, Titelkarten, Hintergründe | Keine konsistenten Figuren in Spielszenen |
| **Videomodell mit Ton** (extern, API-Key nötig) | **Die eigentlichen Szenen mit Dialog** | Kosten pro Sekunde; Stimm-Konsistenz muss getestet werden |

**Die Dialogszenen kommen nicht aus den drei Repos.** Ohne API-Key für ein Videomodell gibt es keine Drama-Folge, nur Karten, Thumbnails und Erklärvideos.

## Gesetzte Standards

Diese drei Punkte gelten, bis der Nutzer anders entscheidet. Abweichungen gehören in `bibel.md`.

1. **Musik:** keine Instrumentalmusik. Nur Atmosphäre, Geräusche, Percussion oder Gesang ohne Instrumente (Nasheed-Stil). Bei vox-explainer entfällt Stufe 5.
2. **Positionierung:** „Familienserie mit Werten", halal umgesetzt, aber ohne Halal-Etikett.
3. **Strenge:** Mainstream-familienfreundlich nach der Richtlinie. Die ersten 10 Drehbücher liest eine religiös kundige Person gegen.

## Überschreibungen der mitgelieferten Skills

- **Format:** immer 1080×1920, 30 fps. vox-explainer und bang-motion stehen sonst auf 1920×1080.
- **Export von bang-motion:** `scripts/export-mp4.cjs` nutzen (Playwright, 9:16). Nicht `bang-motion/scripts/export-frames.mjs`, das braucht puppeteer und ist fest auf 1920×1080.
- **Stimmen:** pro Figur und Sprache genau eine feste Stimme, eingetragen in `bibel.md`. vox-explainer kennt nur einen Erzähler.
- **Musik:** siehe Standard 1. Das Musik-Bett von vox-explainer nie verwenden.

## Ordnerstruktur pro Serie

```
serien/<serie>/
├── bibel.md                 # Figuren, Stimmen, Outfit-Text, Orte, Namen je Sprache, Strenge
├── figuren/<figur>.png      # Anker-Referenzbild je Figur (nicht im Git)
└── folgen/NN/
    ├── script.json          # Zeilen, Einstellungen, Abstimmung (Schema in vorlagen.md)
    ├── prompts.log          # jeder Prompt plus API-Antwort
    ├── qa.md                # Halal- und Technikprüfung je Clip
    ├── audio/vo/            # zeile_NN.mp3 + vo_durations.json   (nicht im Git)
    ├── frames/ clips/ karten/ subs/ final/                     (nicht im Git)
```

Das Repo ist **öffentlich**:
- Ins Git gehören nur Texte (Bibel, Skripte, QA-Notizen).
- Medien, API-Keys und fremdes Material bleiben draußen. `.gitignore` deckt die Medienordner ab.

## Ablauf einer Folge

**0. Serienbibel (einmal pro Serie).**
- Pro Figur festlegen: Rolle, Ziel, Geheimnis, Stimme je Sprache, **Outfit-Sperrtext** (wörtlich in jeden Prompt), Anker-Referenzbild.
- Orte als Anker-Bilder.
- Vorlage in `vorlagen.md`.

**1. Drehbuch (Claude, kostenlos).**
- `script.json` nach dem 90-Sekunden-Aufbau in `vorlagen.md`.
- Pro Einstellung eine Dialogzeile, 2–6 s.
- Am Ende eine Abstimmung mit zwei moralisch echten Optionen.
- **Halal-Prüfung des Drehbuchs, bevor ein bezahlter Aufruf läuft.**

**2. Stimmen zuerst** (Prinzip aus vox-explainer).
- Jede Zeile per TTS mit der festen Stimme der Figur erzeugen.
- Mit `ffprobe` die Dauer messen und in `vo_durations.json` eintragen.
- Die Sprachdauer ist der Takt für alles Weitere.

**3. Schlüsselbilder** (Stil-Anker aus vox-explainer Stufe 3).
- Pro Einstellung ein Bild mit Bild-Bearbeitung plus Referenzen: Figuren-Anker, Ort-Anker, vorheriges Bild.
- Jeder Prompt enthält den Stil-Baustein, den Halal-Baustein und die Outfit-Sperrtexte.
- Jedes Bild ansehen, bevor es weitergeht.

**4. Clips** (Videomodell mit Ton, 9:16).
- **Bevorzugt:** Referenz-zu-Video mit Schlüsselbild **und der TTS-Zeile als Audio-Referenz**. Dann bleibt die Stimme konsistent. Ob das Modell die Lippen sauber auf fremdes Audio synchronisiert, **im ersten Lauf an 3 Clips testen**.
- **Ausweichweg:** Bild-zu-Video mit eigenem Ton und der Dialogzeile wörtlich im Prompt. Stimmen können dann zwischen Clips schwanken.
- Clip-Länge = Zeilendauer + 0,3–0,5 s.
- Alle Aufträge gleichzeitig abschicken, dann abfragen. Etwa 30–50 % Neuversuche einplanen.

**5. Halal- und Sichtprüfung je Clip.**
- Ergebnis in `qa.md` eintragen.
- Typische Ausreißer: Weingläser, Bar im Hintergrund, enge oder kurze Kleidung, Körperkontakt, Kreuzzeichen oder andere Symbole, verzerrte Schrift.
- Durchgefallene Clips neu erzeugen. Kein Wegschneiden mit Tricks.

**6. Karten** (bang-motion).
- Vorlage `assets/abstimmung-9x16.html`, gesteuert über URL-Parameter:
  - Ergebniskarte: `?modus=ergebnis&frage=…&a=…&b=…&pa=73&teil=4`
  - Endkarte: `?modus=frage&frage=…&a=…&b=…&teil=4`
  - Sprache: `&lang=de|tr|ar` (`ar` = rechts nach links)
- Rendern mit `node scripts/export-mp4.cjs <html?params> karten/ergebnis.mp4`.
- Dauer: ca. 0,5 s pro Bild, eine 4-Sekunden-Karte also gut 1 Minute. Getestet in de und ar (rechts nach links).
- Ein Serien-Intro (2–3 s, in jeder Folge gleich) baust du nach `bang-motion/SKILL.md` als Opener-Variante, aber in 9:16.

**7. Schnitt** (ffmpeg; Rezepte in `vox-explainer/references/ffmpeg-assembly.md`, auf 1080×1920 umgestellt).
- **Reihenfolge:** Ergebniskarte (nicht in Folge 1) → Szenen → Endkarte.
- **Ton:**
  - Dialogspur plus Atmosphäre und Geräusche, keine Musik.
  - Lautheit `loudnorm=I=-14:TP=-1.5:LRA=11`.
- **Untertitel:**
  - Ein Wort pro Einblendung, groß, fett, Mitte des unteren Drittels.
  - Wortzeiten mit `faster-whisper` (`word_timestamps=True`) aus der fertigen Dialogspur.
  - Daraus eine `.ass`-Datei machen und per libass einbrennen.
  - Lässt sich der Text nicht lesen, mit dem Original aus `script.json` korrigieren.
- **Einblendung** „Teil N" in den ersten 3 s.
- **Ausgabe:** H.264, CRF 18, AAC 192k, `-movflags +faststart`.

**8. Endprüfung.** Lippensynchronität, Untertitel-Timing, Lautheit, Halal-Liste noch einmal über das fertige Video, Länge über 60 s.

**9. Lokalisierung** (TR, AR).
- Namen und Texte nach der Tabelle in `bibel.md`, neue TTS-Zeilen, neue Untertitel, Karten mit `lang=`.
- Clips entweder **neu erzeugen** (lippensynchron, Kosten ×1 je Sprache) oder **nur den Ton tauschen** (billig, Lippen passen nicht).
- Welche Variante, entscheidet ein Test an Folge 1.

**10. Veröffentlichen und auswerten.**
- Kommentare zählen (A/B) und das Ergebnis in die nächste `script.json` übernehmen.
- Messgrößen siehe `vorlagen.md`.

## Erklärvideos (Format D)

Pipeline von `vox-explainer` mit diesen Änderungen:
- 1080×1920.
- Stufe 5 (Musik) entfällt.
- Eine feste Erzählstimme.
- Halal-Richtlinie gilt.
- Das Drehbuch folgt der Logik Problem → Lösung → Fachbegriff.

## API und Kosten

- **Anbieter:** Ein Atlas-Cloud-Key (`ATLASCLOUD_API_KEY`) deckt Bild, Video, TTS und Spracherkennung ab.
- **Key in Cloud-Sitzungen:**
  - Per `request_credential` für den Host `api.atlascloud.ai` anfordern.
  - Den Key nie in Dateien schreiben oder committen.
  - Er wird erst gebraucht, wenn wirklich generiert wird.
- **Vor dem ersten bezahlten Aufruf jeder Sitzung** Modell-IDs, Preise, Längen und 9:16-Support auf atlascloud.ai/models prüfen. Die Liste unten ist nur ein Ausgangspunkt.
- **Stand Dez. 2026, laut Modellseite** (Seite 1 von 12; Sprachunterstützung für DE/TR/AR noch nicht bestätigt):

| Zweck | Kandidat | Angabe auf der Seite |
|---|---|---|
| Clip mit Ton, günstig | Seedance 2.5 Flash I2V / Reference-to-Video | 4–30 s mit synchronem Ton, 480p/720p, ca. 0,08 $/s; Referenz bis 10 Bilder und 5 Audios |
| Clip mit Ton | Wan 3.0 Prime I2V / Reference-to-Video | eigener Ton, bis 30 s, ca. 0,06 $/s |
| Clip mit Ton | Gemini Omni 1.1 Flash I2V | eigener Ton, ca. 0,10 $/s |
| Clip mit Ton, 9:16 bestätigt | MiniMax H3-Developer | mit Ton, 16:9 / 9:16 / 1:1, ca. 0,12 $/s |
| Schlüsselbilder | Seedream 5.0 Pro text-to-image / edit | ca. 0,05–0,09 $/Bild |
| TTS | Seed Audio 1.0 (Stimmklon aus Referenzen), ElevenLabs, MiniMax Speech, Gemini TTS, xAI TTS | Sprachen je Modell prüfen |

- **Kostenschätzung pro Folge (Annahme, nicht gemessen):** 15–20 Clips à ~5 s mal 2–2,5 Versuche ergeben 150–250 s, also ca. 12–35 $. Dazu kommen ca. 1–2 $ für Bilder.
- **Vor Stufe 3 dem Nutzer die Kosten nennen.**
