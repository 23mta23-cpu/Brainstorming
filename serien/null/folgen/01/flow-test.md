# Flow-Test Folge 1 (Weg A-frei: Nutzer erzeugt auf dem Handy)

Ziel: 2 Anker-Bilder und 4 Clips (E1, E4, E5, E7) für eine Probe von 15–20 s. Claude ergänzt das Bank-Insert (E2), Musik, Geräusche, Untertitel und Lautheit.

## Einstellungen in Google Flow

- Modell **Veo 3.1 Lite**, **9:16**, **8 s**, Modus **Ingredients** (Anker-Bild als Zutat). Kostet 10 Credits pro Clip.
- Gratis: 50 Credits pro Tag, sie verfallen täglich. Das reicht für 4 Clips plus 1 Neuversuch.
- Nicht zwischen 15 und 18 Uhr (Winterzeit; 14–17 UTC). Dann kann Flow ohne Abo gesperrt sein.
- Sichtbares Wasserzeichen ausschalten, falls angeboten: Profilbild → „Visible watermarking".
- **Anzahl Ausgaben bei Videos immer 1.** Jede Ausgabe kostet Credits.
- **Bilder kosten keine Credits** (Nano Banana Pro bis 20 pro Tag, Nano Banana 2.x bis 400 pro Tag).
- App: Typ unten rechts (Standard „Image“, für Clips „Video“); Zutat über „Add“ → „Library“ (Bild aus dem Projekt).
- Ob Veo 3.1 Lite im Gratis-Tarif Zutaten annimmt, sagt Google nicht. Sonst Omni Flash 1.2, 720p, 5 s = 15 Credits.
- Lässt Flow das Anker-Bild als Figur speichern: Namen „Yasmin" und „Behr" geben.
- Prompts auf Englisch, weil die Modelle Englisch am zuverlässigsten umsetzen. Gesprochen wird Deutsch.

## Anker-Bilder (Bild statt Video; kostet es Credits, dann in der Gemini-App erzeugen und in Flow hochladen)

A1 Yasmin:
```
Character reference image, cinematic stylized 3D animation, realistic proportions, subtle painterly texture. Yasmin Kaya, a 29-year-old German-Turkish woman, founder of a logistics startup. Warm olive skin, dark brown eyes, defined dark eyebrows, dark brown hair pulled back in a low bun, small gold stud earrings, natural look. Camel wool coat over a cream turtleneck sweater. Waist-up portrait, three-quarter view, calm and focused expression, faint confident smile. Plain light-grey background, soft even daylight, face clearly visible. Vertical 9:16. Modest clothing, loose fit, long sleeves. No text, no logos.
```

A2 Behr:
```
Character reference image, cinematic stylized 3D animation, realistic proportions, subtle painterly texture. Dr. Konstantin Behr, a 58-year-old German investor. Silver hair neatly combed back, clean-shaven, pale blue eyes, lean face, calm confident expression with a faint polite smile. Navy three-piece suit, white shirt, no tie, silver watch. Waist-up portrait, three-quarter view, plain light-grey background, soft even daylight, face clearly visible. Vertical 9:16. No text, no logos.
```

## Clips (Zutat: A1 für Yasmin, A2 für Behr)

K1 = E1 (Zutat A1):
```
Cinematic stylized 3D animation, mature thriller tone, realistic proportions, subtle painterly texture, moody teal-and-amber lighting, vertical 9:16. Before dawn in a dark modern startup loft in Frankfurt. City lights glow through a large glass wall behind her; a cup of tea stands beside her laptop. Close-up of Yasmin, the woman from the reference image, dark hair in a low bun, camel coat over a cream turtleneck, looking at her laptop screen. The cool screen light falls softly on her face from the front at eye level; a warm desk lamp glows in the background. Slow push-in toward her eyes. Her eyes widen in shock, she holds her breath, then says quietly in German: "Das kann nicht sein." Ambient sound: soft hum of servers, a distant train. No music. Natural, sympathetic face, not a horror look. Modest clothing, long sleeves. No subtitles, no on-screen text.
```

K2 = E4 (Zutat A2):
```
Cinematic stylized 3D animation, mature thriller tone, realistic proportions, subtle painterly texture, moody teal-and-amber lighting, vertical 9:16. Sunrise over the Frankfurt skyline, seen through the glass wall of a top-floor office. Behr, the man from the reference image, silver hair, navy three-piece suit, white shirt, no tie, stands at the glass wall with a phone at his ear, calm and almost amused. On his desk: a water carafe and a glass of water only. Medium shot, slow drift toward him. He says in German, smooth and unhurried: "Guten Morgen, Frau Kaya. Ich habe es schon gehört." Ambient sound: quiet office, faint city. No music. No decanter, no bottles, no bar cart. No subtitles, no on-screen text.
```

K3 = E5 (Zutat A1):
```
Cinematic stylized 3D animation, mature thriller tone, realistic proportions, subtle painterly texture, moody teal-and-amber lighting, vertical 9:16. Before dawn in a dark modern startup loft in Frankfurt, city lights through a glass wall behind her. Close-up of Yasmin, the woman from the reference image, dark hair in a low bun, camel coat over a cream turtleneck, phone at her ear. Soft cool light from her laptop on her face at eye level. Her eyes narrow with suspicion. She says in German, low and sharp: "Woher? Ich weiß es seit zwei Minuten." Ambient sound: soft hum of servers. No music. Natural, sympathetic face, not a horror look. Modest clothing, long sleeves. No subtitles, no on-screen text.
```

K4 = E7 (Zutat A2):
```
Cinematic stylized 3D animation, mature thriller tone, realistic proportions, subtle painterly texture, moody teal-and-amber lighting, vertical 9:16. Top-floor glass office at sunrise, warm side light. Close-up of Behr, the man from the reference image, silver hair, navy three-piece suit, white shirt, no tie, phone at his ear. He leans slightly closer to the phone, polite and ice-cold, a faint smile. He says in German, slowly: "Sie haben sieben Tage. Dann gehört Fernweg mir." Ambient sound: quiet office. No music. No decanter, no bottles. No subtitles, no on-screen text.
```

## Übergabe an Claude

- Clips aus Flow aufs Handy laden, in einen Google-Drive-Ordner „NULL Clips F01" hochladen.
- Ordner freigeben: „Jeder mit dem Link", Rolle „Betrachter". Den Link einmal an Claude schicken.
- Grund: Der Drive-Connector liefert Dateien als Base64 in den Chat, für Videos zu groß. Über den Link lädt Claude per `curl`.
- Nach der Übergabe kann die Freigabe wieder aus.

## Was der Test klären soll

1. Bleiben Yasmin und Behr über die Clips erkennbar gleich?
2. Klingt das Deutsch der Figuren gut, und klingt dieselbe Figur in zwei Clips gleich? Sonst Plan B: Zeilen aus dem Off mit fester TTS-Stimme, Gesichter dann ohne sichtbares Sprechen.
3. Halal-Ausreißer (Flaschen, Kleidung, Schrift)?
4. Wirkt nichts gruselig?
