---
name: halal-serie
description: Produktionspipeline für fesselnde, halal-konforme Kurzserien auf Netflix-Niveau (modernes Deutschland, 9:16, TikTok, nur Deutsch) mit Zuschauer-Abstimmung am Folgenende, plus Erklärvideos. Nutze diesen Skill, sobald eine Serie, Folge, Figur, ein Drehbuch, eine Abstimmungskarte, ein Thumbnail oder ein Erklärvideo für dieses Projekt entstehen soll. Er verbindet die mitgelieferten Skills (vox-explainer, bang-motion, claude-drawing, code-animation, cinematic-director) und legt fest, wo deren Voreinstellungen überschrieben werden.
---

# Halal-Serie: Produktionspipeline

**Ziel:**
- Fortsetzungsserien von 60–90 s pro Folge, animiert (Bewegung, Mimik, Lippen, Ton), keine Standbilder mit Ton.
- Spannend wie eine gute Streaming-Serie, ohne Freizügigkeit, Alkohol, Sex, Magie oder Ähnliches.
- Jede Folge endet mit einer A/B-Frage. Die nächste Folge erscheint innerhalb von 24 h und beginnt mit dem Ergebnis.

**Pflichtlektüre vor jedem Schritt:**
- `references/halal-richtlinie.md`: was erlaubt ist
- `references/story-standard.md`: wie erzählt wird
- `references/review-rubrik.md`: wann eine Folge fertig ist
- `references/vorlagen.md`: Bibel, `script.json`, Folgenaufbau, Messgrößen

## Entscheidungen des Nutzers (01.12.2026) und Standards

| Punkt | Stand |
|---|---|
| Sprache | **Nur Deutsch** (Nutzer). Andere Sprachen erst nach ausdrücklichem Auftrag |
| Welt | **Modernes Deutschland** (Nutzer). Keine Cousin- oder arrangierten Ehen, keine Clan- oder Dorfklischees (`story-standard.md` §1) |
| Anspruch | **Plot auf Netflix-Niveau** (Nutzer). Freigabe erst ab Rubrik-Wert 7, Ziel 8+ |
| Kleidung | **Kopftuch oder Abaya keine Pflicht** (Nutzer). Pro Figur in der Bibel festgelegt; bescheidene Kleidung für alle |
| Kosten | **Keine bezahlten Dienste oder APIs** (Nutzer, 01.12.2026). Weg A nur auf ausdrücklichen Wunsch; kein Key-Formular ohne diesen Wunsch |
| Produktion | **Claude erzeugt die Bilder selbst** (Nutzer, 01.12.2026: „Einfach zu sagen, mach es mit einer anderen App, ist schwach“). Weg B4 mit FLUX.2 klein in dieser Cloud. Google Flow auf dem Handy (Weg A-frei) nur als Ausweichweg |
| Musik | **Hintergrundmusik erlaubt** (Nutzer). Instrumental, unter Dialog 12–15 dB leiser, nur mit kommerziellen Rechten |
| Positionierung | Standard: „Familienserie mit Werten", halal umgesetzt, ohne Halal-Etikett |
| Strenge | Standard: Mainstream-familienfreundlich. Die ersten 10 Drehbücher liest eine religiös kundige Person gegen |

## Zwei Produktionswege (beide sind Animation)

| | **Weg A: KI-Video (kostenpflichtig, nur auf ausdrücklichen Wunsch)** | **Weg B: Code-Animation (kostenlos)** |
|---|---|---|
| Look | stilisiertes 3D, filmisch, ausdrucksstarke Gesichter | handgemaltes 2D (p5.brush), einfachere Figuren |
| Lippen | vom Modell, synchron zum Ton | Mundbewegung aus dem Pegel der TTS-Stimme (noch zu bauen) |
| Kosten | Videomodell pro Sekunde (siehe unten) plus TTS | kein Videomodell; TTS trotzdem nötig |
| Risiko | KI-Fehler (Hände, Hintergrund, Halal-Ausreißer) → Prüfung je Clip | Renderzeit: hier gemessen **~10 s pro Bild** (4 CPU, ohne GPU), 90 s bei 24 fps ≈ 6 h mit einem Prozess |
| Skills | dieser Skill plus API-Key | `code-animation` (ANIMATION_GUIDE.md) |

**Stand 01.12.2026: Der Nutzer will nichts bezahlen.**
- Kostenlos in dieser Cloud: Weg B (2D, einfachere Gesichter, Renderzeit in Stunden).
- Kostenlos und näher am Kino-Look: nur mit offenen KI-Modellen auf einem eigenen PC des Nutzers mit NVIDIA-Grafikkarte (Weg C, steuerbar per Remote Control).
- **Geklärt 01.12.2026: Der Nutzer hat nur ein Handy.** Weg C (eigener PC) entfällt; alles in der Cloud, kostenlos.
- Lizenzen jedes Modells vor Nutzung auf der Modellkarte prüfen (siehe „Kostenlose Werkzeuge").

## Kostenlose Werkzeuge (getestet am 01.12.2026 in dieser Cloud, nur CPU)

| Zweck | Werkzeug | Lizenz | Messung / Hinweis |
|---|---|---|---|
| Stimme, männlich | Piper `de_DE-thorsten-high` | CC0 (Modellkarte) | verständlich; Firmenname als „Fern-Weg" schreiben (sonst „verwegt") |
| **Stimme (Standard ab 02.12.2026)** | **Qwen3-TTS** 1.7B (`qwen-tts`, eigenes venv mit CPU-torch, transformers 4.57.3): je Figur einmal **VoiceDesign** (Beschreibung in Worten + Referenzsatz) → Referenz-WAV, dann jede Zeile mit dem **Basismodell** als Klon dieser eigenen Referenz („Voice Design then Clone“, Qwen-README). Muster: `serien/null/folgen/01/stimmen_qwen.py`, Auswahl `stimmen_pruefen.py` | Apache 2.0 | Gemessen 02.12.2026 (CPU, bf16): Laden 7–8 s, Referenz 22–64 s, Zeile 7–23 s. Whisper-Prüfung: 16 von 17 Zeilen mit fehlerfreiem Versuch (Chatterbox: 4 von 10 im ersten Anlauf). Schwach bei „irrt“ (ehrt); „Kaya“ meist richtig. Niemals echte Personen klonen. Download je Modell 4,3 GB |
| Stimme (alt) | Chatterbox Multilingual (`chatterbox-tts` 0.1.7, eigenes venv mit CPU-torch 2.6.0) | MIT; seit Aug. 2026 ohne Wartung | ~10–17 s Rechenzeit pro Zeile. Ohne Referenz klingt die Standardstimme tief (F0 ~110 Hz), für Frauen also eine **CC0-Referenz** nutzen (Piper `kerstin`, F0 ~158 Hz). Wiederholungs-Fehler kommen vor: jede Zeile per Whisper gegen das Skript prüfen und neu erzeugen |
| Stimme, weiblich (Piper) | Piper `de_DE-kerstin-low` | CC0 | schwach: Zeile 2 unverständlich. Nur als Klon-Referenz nutzen |
| Musik und Geräusche | numpy-Synthese (Bass-Puls, Fläche, Warnton, Vibration, Schlag); Musik per Sidechain unter Dialog | eigener Code | gebaut im Piloten: `serien/null/folgen/01/pilot/bauen.py` (`ton`) |
| Animation (Weg B2) | **Für Figuren vom Nutzer abgelehnt (01.12.2026: „sehr schlechte Animation und Skizzierung").** Nicht mehr für Gesichter/Figuren verwenden; nur noch für Karten, Inserts, Bildschirme. SVG-Figuren in HTML, eine Figur = ein Rig, jede Einstellung = Kamera-Kadrierung; Export mit `scripts/export-mp4.cjs` | eigener Code | Muster: `serien/null/folgen/01/pilot/scene.html`. Gemessen: ~0,23 s/Bild (27 s Video in 3 min, 90-s-Folge ≈ 10 min); p5.brush lag bei ~10 s/Bild. Noir-Licht (Silhouetten, Kantenlicht, Laptop-Licht) verdeckt die Grenzen gezeichneter Gesichter |
| Lippensynchronität | Mundöffnung = RMS der Stimmzeile pro Bild (1 Bild Vorlauf), ein Manifest steuert Bild **und** Ton | eigener Code | im Piloten rechnerisch geprüft: Korrelation Mund/Ton 0,76–0,93, Versatz wie geplant |
| Bilder per KI, kostenlos aus dieser Cloud (Test 01.12.2026) | Hugging-Face-Space FLUX.1-schnell (Apache-2.0) | Modell kommerziell ok | anonym gesperrt („ZeroGPU runs limit"); mit kostenlosem HF-Konto/Token gibt es ein kleines Tageskontingent (Menge nicht geprüft) |
| – nicht nutzen | pollinations.ai (ohne Key) | Modell laut EXIF „sana", Lizenz ungeklärt | Wasserzeichen, ignorierte Kleidungsvorgaben (nackte Schultern) → ungeeignet |
| Geräusche (besser als eigene numpy-Synthese) | earshot (github.com/Leonxlnx/earshot, MIT): 922 Designs aus Public-Domain-Aufnahmen, als Code gerendert, nur CPU | MIT, Ausgaben frei nutzbar | getestet 01.12.2026: Handy-Vibration, Serverraum, Warnton, tiefer Schlag. Installation in eigenem venv: `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`, dann `earshot make "<Beschreibung>" -o x.wav` |
| **Bilder selbst erzeugen (Weg B4)** | **FLUX.2 [klein] 4B** (black-forest-labs, nicht gated) auf CPU: `scripts/bild.py auftrag.json`, Auftrag = Liste `{prompt, out, w, h, seed, refs?}`. Lädt Text-Encoder (Qwen3-4B) und Transformer nacheinander, passt in 14 GB RAM. Eigene venv: `pip install torch --index-url https://download.pytorch.org/whl/cpu` plus `diffusers==0.43.0 transformers accelerate safetensors pillow`. Download ohne Duplikat: `snapshot_download('black-forest-labs/FLUX.2-klein-4B', allow_patterns=['model_index.json','LICENSE.md','scheduler/*','text_encoder/*','tokenizer/*','transformer/*','vae/*'])`, 15 GB, rund 2 Minuten. Pfad per `FLUX2_DIR` | Apache 2.0 | Gemessen 01.12.2026 (4 CPU mit AMX, bf16 1,3 TFLOPS): 576×1024 in 60 s, 768×1344 in 96 s, mit 1 Referenzbild 576×1024 in 115 s; Prompt-Kodierung 6–10 s. 4 Schritte, guidance 1.0. Erster Test: Yasmin-Porträt und Loft-Szene mit Porträt als Referenz; Kleidung, Dutt und Ohrstecker bleiben gleich, Gesicht ähnlich. Unter kühlem Licht wurden die braunen Augen grünlich |
| **Echtes Video (Weg B5, Test)** | **FastWan2.2-TI2V-5B** (FastVideo, DMD-Destillat von Wan2.2-TI2V-5B, nicht gated) auf CPU: `scripts/video.py auftrag.json` (Liste `{bild, prompt, out, w, h, frames, seed}`; Schlüsselbild aus Weg B4 als erstes Bild). DMD-Schritte 1000/757/522 wie im FastVideo-Code (x0 schätzen, neu verrauschen). Braucht `pip install ftfy`. Aus dem Ordner starten, der `models/` enthält, denn die Modellpfade sind relativ. Sonst sucht es auf Hugging Face und bricht mit 401 ab. Danach `scripts/angleichen.py` (Farbe jedes Bilds an Bild 0, 1080×1920): das Modell hellt die ersten 6 Bilder auf. Download 23 GB | Apache 2.0 | Gemessen 02.12.2026: 480×832, 49 Bilder (2 s) in 580 s (3 Schritte 177 s, Entschlüsseln ≈ 400 s). Echte Bewegung (Kopf, Augen, Mund, Blick), Gesicht bleibt erkennbar. Lippen nicht synchron zur Stimme. **Erste ganze Szene (F1, Einstellungen 1–9, 26,8 s, 02.12.2026):** 8 Clips, Bewegung je Clip 172–496 s (45–105 Bilder), Entschlüsseln mit TAEHV ohne Konkurrenz 0,2 s/Bild, Lippen (`lipsync.py`) 1–2 min je Einstellung, Schnitt `pilot/schnitt_echt.py`. Ohne Neuberechnungen ≈ 1 h. 4 von 8 Clips mussten neu (Apple-Logo, Dampf aus dem Handy, Comic-Grinsen und braun gefärbter Anzug, Handy zu früh vom Ohr), ein Logo blieb trotz Prompt und wurde mit `logo_weg.py` entfernt. Ergebnis `pilot/out/pilot_f1_echt.mp4`, −14,9 LUFS, Spitze −1,4 dB. Schwäche: in extremen Nahaufnahmen ist der Mund weicher als die Augen (MuseTalk arbeitet mit 256 px). **Entschlüsseln:** `dekodieren.py --tae` mit dem Mini-Decoder TAEHV (MIT, github.com/madebyollin/taehv, `taew2_2.pth`, 23 MB): gemessen 0,8 s/Bild statt 8,9 s/Bild (voller VAE, bf16; fp32 20,7 s/Bild), Bild kaum unterscheidbar. **Nie zwei schwere Prozesse gleichzeitig** (OOM am 02.12.2026); Hintergrundaufträge enden nach 2 h ab dem Einreihen, auch beim Warten, und **ohne Zeitangabe schon nach 30 min** (02.12.2026: Clip-Runde abgebrochen): immer das Höchstlimit (2 h) setzen und Runden so schneiden, dass sie darin fertig werden (≈ 4–7 s je Clip-Bild bei 480×832, ohne Konkurrenz). **Andere offene Videomodelle (geprüft 02.12.2026):** Wan 2.2 A14B (Apache 2.0) passt nicht in 15 GB RAM; HunyuanVideo 1.5: Lizenz gilt nicht in der EU; LTX-Video, Wan 2.1 1.3B schwächer. **Prüfpflicht je Clip (nach Nutzerfund 02.12.2026: Hand tauchte auf und verschwand):** 1. die ersten 8 Bilder verwerfen (Übergang vom Schlüsselbild: Licht springt, Hände tauchen auf; `angleichen.py … 8`), 2. `scripts/sprungcheck.py clip.mp4 3` über alle Bilder (meldet Zellen mit plötzlicher Änderung), 3. jede gemeldete Stelle Bild für Bild vergrößert ansehen, dazu ein Kontaktbogen aller Bilder, 4. bei Fehlern (Hand zuckt, Dinge tauchen auf oder verschwinden, Gesicht driftet) neu mit anderem Seed rechnen. 5. In Endgröße die Augenfarbe beider Augen messen und mit den Nachbar-Einstellungen vergleichen, nicht nur untereinander (E20: ein Auge blau-violett, das andere braun; beide auf das Grau-Grün aus E18/E22 gezogen, 06.12.2026). Kein Clip geht ungeprüft an den Nutzer. **Prüfpflicht je Schlüsselbild (F1, Einstellungen 10–29, 02.12.2026):** jedes Bild ganz und vergrößert (Hände, Bildschirme, Hintergrund, Ausschnitt) ansehen. 9 von 16 Bildern hatten Fehler: zwei Handys gleichzeitig, Windows-Logo und Markenschrift auf Laptop-Bildschirm und -Rahmen, Werbetafel mit Person im Stadtbild, fremde Person im Vordergrund (las sich wie Deniz), falsche Raumlogik (Selma im Zimmer statt in der Tür), warmes Nachmittagslicht in der kühlen Morgenszene, Comic-Gesicht, Blick mit Unterlicht direkt in die Kamera (wirkt unheimlich), Hautdreieck im V-Ausschnitt unter dem Kopftuch. Billige Reparaturen vor Neuberechnung: Ausschnitt statt neuem Bild, kleine Störer mit Nachbarpixeln übermalen, Bildschirm per Perspektive mit eigenem Insert belegen (zeigt zugleich den Beweis), Umfärben. Prompts für Selma: „hijab covers her hair, neck and chest“, „high-necked top“. **Fassung 2 (03.12.2026):** „in shock“ im Prompt ergibt eine Grimasse (tiefe Stirnfalten, verzogener Mund); eine FLUX-Bearbeitung mit dem Bild als Referenz ändert die Mimik kaum. Besser gleich „quiet disbelief, restrained expression, smooth forehead“ und neu erzeugen. Hochhäuser tragen oft Firmenschilder auf dem Dach: vergrößert prüfen, Fassade von direkt darunter hochkopieren. Laptop-Bildschirm: Ecken an den Hell-Dunkel-Kanten messen (nicht schätzen), Rahmen-Schriftzug vor dem Einsetzen übermalen, Insert so weich zeichnen wie die Tiefenschärfe. Werkzeug: `scripts/schirm_einsetzen.py` (Prompt „screen showing a plain white page“ macht die Fläche messbar; ist eine Kante verdeckt, Ecken per `--ecken` aus einem Rasterzoom messen; Hand und Mantel davor bleiben vorne, weiche Kanten werden herausgerechnet). **Im Clip** löscht FastWan feine Bildschirmschrift (E20, 06.12.2026): nach dem Hochrechnen je Bild neu einsetzen wie `folge_f1.terminal_einsetzen`: Ecken einmal an den Rahmenkanten messen, per ECC durch alle Bilder führen, die Vordergrund-Maske zum Schirm passend wählen (schwarzer Schirm: alles mit Rot liegt davor). **Endfertigung (F1, 02.12.2026):** Zuhör-Einstellungen mit stiller Tonspur durch `lipsync.py` schicken (Mund bleibt zu; das Videomodell bewegt sonst die Lippen). Hochrechnen mit `scripts/hochrechnen.py` (Real-ESRGAN animevideov3, BSD-3, x4): deutlich sauberer als Lanczos, 2,5–4,7 s/Bild auf CPU. Augen danach 2,5-fach prüfen: Aus einer Iris von etwa 10 px im Clip malt Real-ESRGAN eckige weiße Formen (animevideov3 wie general-x4v3). Abhilfe: Augenpartie aus der reinen Lanczos-Vergrößerung (`folge_f1.augen_faerben(…, weich=klein)`, E20, 07.12.2026). Musik als Noten (`folge_f1.py musik`) mit FluidSynth und FluidR3_GM (MIT, apt `fluid-soundfont-gm`) statt Sinus-/Sägezahn-Code. Untertitel als Satzteile (`wortuntertitel.phrasen`). **Nutzerurteil 02.12.2026: Rohschnitt ohne Lippen und mit Platzhaltern = 0/10** (Look, Bewegung, Ton, Schnitt): nur fertige Fassungen zeigen. Freigabe durch Nutzer offen |
| **Animation aus Standbildern (Weg B4)** | Pro Einstellung ein FLUX-Schlüsselbild (768×1344, Figuren-Anker als Referenz: `serien/null/figuren/*_anker.jpg`). Mund- und Blinzel-Varianten per FLUX-Bearbeitung auf einem Gesichtsausschnitt (768×768, Prompts `pilot/flux/edit_prompts.json`), per ECC ausgerichtet (`scripts/varianten.py`, Versatz gemessen 0,1–1,9 px). Tiefenkarte `scripts/tiefe.py` (Depth Anything V2 Small, Apache 2.0). `scripts/szene.py konfig.json`: Kamerafahrt mit Tiefen-Parallaxe, Mund nach Manifest-Kurve (3 Stufen, auf Zweiern), Blinzeln, Flackern, Vibration, Einblendung. Ton, Untertitel, Lautheit wie Weg B (`bauen.py ende video_flux.mp4 pilot_f1_flux.mp4`). Muster: `pilot/flux/konfig.py`; Bildschirm-Inserts als eigenes HTML-Standbild (Muster `pilot/flux/insert_bank.html`, prüft, dass der Betrag in die Karte passt) | Apache 2.0 (Modelle), eigener Code | Gemessen 02.12.2026 (Pilot F1, Einstellungen 1–9, 26,8 s): Schlüsselbild mit 1 Referenz 182–189 s, Variante 117–145 s, 6 Schlüsselbilder + 1 Anker + 10 Varianten ≈ 51 min (davon ≈ 10 min Laden von der Platte); 803 Bilder rendern 72 s, Endmischung 39 s; −14,9 LUFS, Spitze −1,4 dB. Frischer Container: Modell von Platte mit ~33 MB/s (≈ 8 min), deshalb `bild.py --warte` (bleibt geladen) und Prompt-Zwischenspeicher. Grenzen: keine Ganzkörperbewegung; Mund nur in 3 Stufen |
| Figuren (Weg B3, Stiltest) | 80er-Cel-Anime-Engine von lemo-opuscar, angepasst: `serien/null/anime/kopf.js` (Optionen `bun`, `ear`, `goggles:false`, `body`/`collar` als Funktion, `P.hair.halo`), Szene `stiltest.html` (F1 E1: Yasmin, Loft, Laptop-Licht). Ohne VHS/CRT-Pass | Code MIT (`serien/null/anime/LICENSE`) | Stand 01.12.2026: im Vergleich gleichauf mit der Lemo-Vorlage (Nightbird). Gemessen: Zeichnen ~30 ms pro 1080×1920-Bild (ohne Export). Grenzen: nur Kopf/Büste in 3 Ansichten, jede neue Pose (Hände, Ganzkörper) ist Zeichenarbeit. **Nachtbild vom Nutzer abgelehnt (01.12.2026: „man kriegt einfach Angst davor“).** Vermutliche Ursache (Claudes Lichtwahl): Licht von unten, lila Gesichtshälfte, blasses Augenweiß, also klassisches Horrorlicht. Halbrealistische Anime-Gesichter pausiert, bis der Nutzer entscheidet |
| Figuren-Stile aus Code (Referenz) | lemo-opuscar: `cel-anime-80s` (bester Code-Figurenstil, alles Canvas/WebGL), `scifi-toon`, `midcentury-toon`, `silent-film`, `spy-titles` (Silhouetten), `rubber-hose` | Code MIT, Doku CC BY-NC, eigene Filme kommerziell frei | **Nicht** kostenlos nachbaubar: `manga-panels`, `text-flash-cuts`, `comic-history` (Figuren per Codex-Bildgenerierung, nicht im Git) |
| Untertitel | Wortzeiten per faster-whisper je Zeile, Schreibweise aus dem Drehbuch | – | `bauen.py untertitel`: korrigiert z. B. „ihr" → „Ihr" |

**Nicht verwenden:**
- XTTS v2 (CPML, nicht kommerziell), F5-TTS-Gewichte mit CC-BY-NC, MusicGen-Gewichte (nicht kommerziell)
- Piper `mls`: liefert Unsinn
- edge-tts: inoffizieller Microsoft-Zugang, rechtlich unsicher für monetarisierte Videos
- Gratis-Stufen von Kling, Dreamina u. Ä.: Wasserzeichen, kommerzielle Nutzung eingeschränkt
- Keine echte Stimme klonen (auch keine Common-Voice-Spender), nur CC0-Synthetik-Stimmen als Referenz.

## Bausteine

| Baustein | Einsatz | Grenze |
|---|---|---|
| **Claude** (dieser Skill) | Bibel, Drehbuch, Abstimmung, Halal-Prüfung, Schnitt, Review | – |
| **Videomodell mit Ton** (Weg A, API-Key) | Dialogszenen | Kosten; Stimm-Konsistenz testen |
| **vox-explainer** | Erklärvideos komplett. Für Drama die Prinzipien: Stimme zuerst, Stil-Anker, Projektordner, Musik-Bett (MiniMax), ffmpeg-Rezepte | Nur ein Erzähler, 16:9-Voreinstellung |
| **bang-motion** | Serien-Intro, Ergebnis- und Endkarte, Rückblick, animierte Texte | Keine Dialogszenen |
| **code-animation** | Weg B | Renderzeit, einfacher Look; Clawd darf nicht vorkommen |
| **claude-drawing** | Thumbnails, Titelkarten, Hintergründe | Keine Spielszenen mit Figuren |
| **cinematic-director** | Regie für jede Folge: Subtext, Beats, Regiebuch, Blocking, Auflösung, Bewegungs-Prompts, Schnitt, QC (Tore, Fehlercodes F1–F19, Kostenleiter) | Englische Vorlagen; Werkzeug-Adapter nennen bezahlte Modelle (hier nicht genutzt) |
| **lemo-opuscar** (Plugin, siehe CLAUDE.md) | 99 Code-Filmstile für Intros oder Erklärvideos | Dokumente CC BY-NC, deshalb nicht ins Repo kopiert |

## Überschreibungen der mitgelieferten Skills

- **Format:** immer 1080×1920, 30 fps. vox-explainer, bang-motion und code-animation stehen sonst auf 1920×1080.
- **Export von bang-motion:** `scripts/export-mp4.cjs` (Playwright). Nicht `bang-motion/scripts/export-frames.mjs` (puppeteer, fest 16:9).
- **Stimmen:** pro Figur genau eine feste Stimme, eingetragen in `bibel.md`. vox-explainer kennt nur einen Erzähler.
- **Musik:** vox-explainer Stufe 5 (`is_instrumental: true`) ist erlaubt. Alternativ Musik als Code synthetisiert. Nie Chart-Titel.

### Regie mit `cinematic-director` (seit 06.12.2026)

Vorrang: Entscheidungen des Nutzers und `halal-richtlinie.md` > dieser Skill > Regie-Skill (dort: Stil-Linse > Genre > Ton > Vorgaben).

- **Dialog:** Nur die Stufen 3–5 der Dialog-Leiter (`references/sound-and-dialogue.md`): Stimme aus dem Off über einer Zuhörer-Einstellung, Erzählstimme über Inserts, nur Reaktion. Stufe 2 (sichtbar sprechender Mund) ist verboten. Überlappungen und Antworten entstehen im Schnitt (J-Cut), nie im Clip.
- **Werkzeug:** Der kostenlose CPU-Weg ist die Klasse „Open-source (Wan)“. FLUX.2 klein macht die Schlüsselbilder, FastWan2.2-TI2V-5B macht Bild-zu-Video. Prompt-Form S1 (nur Bewegung) mit Endzustand.
  - FastWan läuft ohne CFG (`guidance_scale=1`), also gibt es kein Negativ-Feld. Verbote werden als positive Fakten geschrieben, zum Beispiel „the doorway behind her stays empty“ statt „no one appears“.
  - Die Kamerabewegung kommt nachträglich aus `kamera.py`. Das ist die vom Skill genannte Abhilfe für Mikro-Drift.
- **Genre:** Psychothriller in Familiendrama-Hülle. Format: Social Vertical. Das Format setzt 9:16, die Schutzzonen (oben ~12 %, unten ~20 %) und die Untergrenze für die Schnittlänge (0,7 s). Keine Stil-Linse, solange der Nutzer keinen Regisseur nennt.
- **Achse:** Pro Szene die 180°-Linie festlegen, danach Blickrichtung und Bildseite in jedem Schlüsselbild-Prompt ausdrücklich nennen. Ein Blickachsenfehler wiegt schwerer als ein Hintergrund, der sich über einen Zwischenschnitt hinweg ändert (F7, L6).
- **Identität:** Jede Figur bekommt einen Identitäts-String nach `references/continuity-bible.md` (30–50 Wörter, ein Prüfmerkmal, Kleidung zuletzt). Er steht in `serien/<serie>/bibel.md` und wird wörtlich in jeden Schlüsselbild-Prompt kopiert.
  - Bewegungs-Prompts (Bild-zu-Video) folgen S1 aus `references/ai-video-tool-adapters.md`: Veränderung plus Sperrsatz („her face, hijab and coat do not change“). Der Regie-Skill widerspricht sich beim String (`continuity-bible.md`: auch in jeden Video-Prompt). Bei FastWan hängt es von der Gesichtsgröße im Clip ab. Bei etwa 25 px Augenabstand (480 px breit) machte der String Selma jünger, ab etwa 48 px hält er sie, und ohne ihn alterte sie (E20, 07.12.2026). Regel und Belege stehen in der Bibel. Alterswörter („older“) nie in den Bewegungs-Prompt, sie altern das Gesicht.
  - In Skripten nie abtippen, sondern aus der Bibel lesen (wie `ID` in `folge_f1.py`).
  - Referenzbild für ein neues Schlüsselbild ist das Gesicht, das schon im Film zu sehen ist, nicht der alte Anker.
  - Gefühle als Verhalten schreiben („gaze lowered, lips pressed together, forehead smooth“). „fear and guilt“ in Extremnah ergab eine ältere, fremde Selma (F1, 06.12.2026).
- **Leben im Hintergrund in Innenräumen** (FastWan bewegt dort nichts):
  - `kamera.py --lampe`: die Deckenlampe setzt kurz aus.
  - `kamera.py --blaetter`: unscharfe Astschatten im Wind auf einem hellen Fenster.
  - Nur dort, wo die Lampe oder das Fenster im Bild ist; vorher an einem Bildpaar prüfen.
- **Ort hinter der Figur:** Der Schlüsselbild-Prompt beschreibt, was die Kamera hinter der Figur sieht, nicht den Raum, in dem die Kamera steht. E20 („Student room with plain walls“) stellte Selma vor eine Zimmerwand statt in den Flur aus E18, E21 und E22 (F7, 06.12.2026). Referenzbild ist das Schlüsselbild, das den Ort schon zeigt.
- **Schnittbogen vor jeder Abgabe:** `scripts/schnittbogen.py` auf die fertige Folge. Einzelne Clips verraten keine Ortswechsel; E20 fiel erst im Bogen auf.
- **Spiegeln** (`SPIEGELN` in `folge_f1.py`) ist die billigste Reparatur für Blickachse und Telefonohr. Alle Nahaufnahmen aus demselben Schlüsselbild gemeinsam spiegeln, sonst wechseln Tür und Fenster die Seite.
- **Bezahlte Modelle** in den Adaptern (Runway, Veo, Kling usw.) werden nur auf ausdrücklichen Wunsch des Nutzers genutzt.

## Ordnerstruktur pro Serie

```
serien/<serie>/
├── bibel.md                 # Figuren, Stimmen, Outfit-Sperrtexte, Orte, Saaten, Staffelfrage
├── beatsheet.md             # eine Zeile pro Folge (story-standard.md §4)
├── figuren/<figur>.png      # Anker-Referenzbilder (im Git: klein halten)
├── orte/<ort>.png
└── folgen/NN/
    ├── script.json          # Schema in vorlagen.md
    ├── prompts.log          # jeder Prompt plus API-Antwort
    ├── qa.md                # Halal, Technik, Rubrik, Messgrößen
    ├── audio/ frames/ clips/ karten/ subs/ final/    (nicht im Git)
```

**Das Repo ist öffentlich.**
- Ins Git kommen nur Texte und Anker-Bilder.
- Große Medien nach jeder Folge auf Google Drive sichern (Drive-Connector). Der Cloud-Container ist vergänglich.

## Weg A-frei: Google Flow auf dem Handy des Nutzers

Quelle: Google-Flow-Hilfe (support.google.com/flow und /labs), gelesen am 01.12.2026. Vor jeder Staffel neu prüfen.

- **Kontingent:** ohne Abo 50 Credits pro Tag, verfallen täglich. Zwischen 14 und 17 Uhr UTC kann Video ohne Abo gesperrt sein.
- **Veo 3.1 Lite:** 4, 6 oder 8 s, 720p, 10 Credits pro Clip. Mit Ingredients (Figuren-Referenz) nur 8 s. Also 5 Clips pro Tag.
- **Omni Flash 1.2:** 3–10 s, 360p 1 Credit/s, 720p 3 Credits/s. Text-, Frames-, Ingredients- und Video-zu-Video. Nur hier sind Zutaten im Gratis-Tarif ausdrücklich genannt.
- **Bilder (Nano Banana):** kosten keine Credits; Pro bis 20 pro Tag, 2.x bis 400 pro Tag. Anker-Bilder also gratis.
- **Kosten je Ausgabe:** Flow berechnet jede erzeugte Variante. Anzahl Ausgaben bei Videos auf 1.
- **Figuren:** „Characters“ (Web) speichert 1–2 Bilder plus Name und Stimme; im Prompt `@Name`. Ob die Stimme so über Clips gleich bleibt, testen.
- **Eingestellt am 05.12.2026:** Veo 3.1 Fast, Veo 3.1 Quality, Omni Flash 1.1. Verlängern (Extend) seit 05.11.2026 nur mit Abo.
- **App und Web:** Deutschland unterstützt, ab 18. Frames-to-Video nur im Web. Im EWR keine Bearbeitung hochgeladener Videos und keine Avatare.
- **Wasserzeichen:** unsichtbares SynthID immer. Sichtbares per Schalter „Visible watermarking" (Pflicht nur in Indien, Südkorea, Vietnam).
- **Rechte:** laut Hilfe gelten die Google-Nutzungsbedingungen; Google beansprucht kein Eigentum. Vor einer Monetarisierung die Bedingungen selbst lesen. TikTok verlangt ein KI-Label.
- **Übergabe:** Drive-Ordner per Link freigeben (Betrachter); Claude lädt per `curl`. Der Drive-Connector liefert Base64 in den Chat, für Videos zu groß.
- **Stimmen:** Veo spricht die Zeile im Clip. Ob dieselbe Figur in mehreren Clips gleich klingt, klärt der Test. Stimm-Referenzen gibt es nur mit Ingredients.
- **Muster und offene Fragen:** `serien/null/folgen/01/flow-test.md`.
- **Danach:** Schritte 5–9 aus „Ablauf einer Folge" gelten unverändert. Pro Folge die KI-Einstellungen auf das Tageskontingent planen (Bildschirm-Inserts aus Code sparen Credits).

## Ablauf einer Folge (Weg A)

**0. Bibel und Beatsheet (einmal pro Staffel).**
- Nach `story-standard.md`; Vorlage in `vorlagen.md`.
- Pro Figur ein Anker-Bild: Text-zu-Bild, dann Bild-Bearbeitung für Varianten.
- Der Nutzer gibt Logline, Figuren und Beatsheet frei.

**1. Drehbuch (Claude, kostenlos).**
- `script.json` nach dem Folgenaufbau.
- Selbstprüfung gegen Story-Standard und Rubrik-Dimension `story`. Unter 8 wird überarbeitet.
- **Halal-Prüfung, bevor ein bezahlter Aufruf läuft.**

**2. Stimmen zuerst** (Prinzip aus vox-explainer).
- Jede Zeile per TTS mit der festen Stimme der Figur erzeugen.
- Dauer mit `ffprobe` messen und in `vo_durations.json` eintragen. Die Sprachdauer ist der Takt.

**3. Schlüsselbilder** (Stil-Anker aus vox-explainer Stufe 3).
- Pro Einstellung Bild-Bearbeitung mit Figuren-Anker, Ort-Anker und vorherigem Bild.
- In jeden Prompt: Stil-Baustein, Halal-Baustein, Outfit-Sperrtexte.
- Jedes Bild ansehen, bevor es weitergeht.

**4. Clips** (9:16).
- **Bevorzugt:** Referenz-zu-Video mit Schlüsselbild und der TTS-Zeile als Audio-Referenz, damit die Stimme konsistent bleibt.
  - Ob das Modell die Lippen sauber auf fremdes Audio legt, im Piloten an 3 Clips testen.
- **Ausweichweg:** Bild-zu-Video mit eigenem Ton, die Dialogzeile wörtlich im Prompt.
- **Länge:** Zeilendauer + 0,3–0,5 s.
- Alle Aufträge gleichzeitig abschicken, 30–50 % Neuversuche einplanen.

**5. Halal- und Sichtprüfung je Clip.**
- Kontaktbogen ansehen, Ergebnis in `qa.md`.
- Typische Ausreißer: Weingläser, Bar im Hintergrund, enge Kleidung, Körperkontakt, Symbole, verzerrte Schrift, Hände.
- Durchgefallene Clips neu erzeugen.

**6. Karten** (bang-motion).
- Vorlage `assets/abstimmung-9x16.html`:
  - Ergebniskarte: `?modus=ergebnis&a=…&b=…&pa=73&teil=4`
  - Endkarte: `?modus=frage&frage=…&a=…&b=…&teil=4`
  - Akzentfarbe: `&akzent=e8a33d`
- Rendern: `node scripts/export-mp4.cjs "<html?params>" karten/x.mp4`. Etwa 0,5 s pro Bild, eine Karte also gut 1 Minute.
- Ein Serien-Intro (2–3 s, in jeder Folge gleich) nach `bang-motion/SKILL.md`, in 9:16.

**7. Schnitt** (ffmpeg; Rezepte in `vox-explainer/references/ffmpeg-assembly.md`, auf 1080×1920 umgestellt).
- **Reihenfolge:** Ergebniskarte (ab Folge 2) → Szenen → Endkarte.
- **Ton:**
  - Dialog plus Geräusche plus Musik-Bett.
  - Musik unter Dialog 12–15 dB leiser (Sidechain).
  - Lautheit `loudnorm=I=-14:TP=-1.5:LRA=11`.
- **Untertitel:**
  - Erzeugen: `python3 scripts/wortuntertitel.py final/dialog.wav subs/folge.ass --akzent Yasmin,Deniz`. Erst `pip install faster-whisper`. Das Skript dekodiert per ffmpeg, weil PyAV hier bricht.
  - Einbrennen: `subtitles=subs/folge.ass:fontsdir=<dieser Skill>/assets/fonts`. Ohne `fontsdir` ersetzt libass Rubik ohne Warnung.
- **Einblendung** „Teil N" in den ersten 3 s.
- **Ausgabe:** H.264, CRF 18, AAC 192k, `+faststart`.

**8. Review** nach `review-rubrik.md`.
- Freigabe: Technik und Halal bestanden, jede Dimension mindestens 7.
- Sonst Korrekturliste umsetzen und neu prüfen.

**9. Veröffentlichen, auswerten, sichern.**
- Kommentare zählen (A/B) und das Ergebnis in die nächste `script.json` übernehmen.
- Messgrößen in `qa.md`.
- Medien auf Google Drive sichern.

**Weg B (Code-Animation):**
- Schritte 0–2 und 6–9 gleich.
- Statt 3–5: Szenen nach `code-animation/ANIMATION_GUIDE.md` bauen, eigene Figuren, auf 9:16 umstellen (siehe dortige SKILL.md).
- Mundbewegung aus dem Pegelverlauf jeder TTS-Zeile; dieses Hilfsmittel wird im Piloten gebaut.
- Bilder parallel rendern (`--frames --workers=4`), dann Schnitt wie Schritt 7.

## Erklärvideos (Format D)

Pipeline von `vox-explainer` mit diesen Änderungen:
- 1080×1920.
- Eine feste Erzählstimme.
- Musik-Bett erlaubt.
- Halal-Richtlinie gilt.
- Drehbuch nach Problem → Lösung → Fachbegriff.

## API, Kosten, Werkzeuge (nur Weg A: kostenpflichtig, nur auf ausdrücklichen Wunsch des Nutzers)

- **Anbieter:** Ein Atlas-Cloud-Key (`ATLASCLOUD_API_KEY`) deckt Bild, Video, TTS, Musik und Spracherkennung ab.
- **Key in Cloud-Sitzungen:**
  - Per `request_credential` für `api.atlascloud.ai` anfordern, aber erst nach Zustimmung des Nutzers zu Kosten und Budget.
  - Nie in Dateien schreiben.
- **Vor dem ersten bezahlten Aufruf jeder Sitzung** Modell-IDs, Preise, Längen und 9:16-Support auf atlascloud.ai/models prüfen.
- **Kandidaten** (Stand 01.12.2026, nur Seite 1 von 12 der Modellliste gelesen):

| Zweck | Kandidat | Angabe auf der Seite |
|---|---|---|
| Clip mit Ton, günstig | Seedance 2.5 Flash I2V / Reference-to-Video | 4–30 s mit synchronem Ton, 480p/720p, ca. 0,08 $/s; Referenz bis 10 Bilder und 5 Audios |
| Clip mit Ton | Wan 3.0 Prime I2V / Reference-to-Video | eigener Ton, bis 30 s, ca. 0,06 $/s |
| Clip mit Ton | Gemini Omni 1.1 Flash I2V | eigener Ton, ca. 0,10 $/s |
| Clip mit Ton, 9:16 bestätigt | MiniMax H3-Developer | mit Ton, 16:9 / 9:16 / 1:1, ca. 0,12 $/s |
| Schlüsselbilder | Seedream 5.0 Pro text-to-image / edit | ca. 0,05–0,09 $/Bild |
| TTS | Seed Audio 1.0 (Stimmklon), ElevenLabs, MiniMax Speech, Gemini TTS, xAI TTS | deutsche Stimmen im Piloten anhören |
| Musik | MiniMax Music (vox-explainer Stufe 5) | instrumental |

- **Kostenschätzung pro Folge (Annahme, nicht gemessen):** 15–20 Clips à ~5 s mal 2–2,5 Versuche ergeben 150–250 s, also ca. 12–35 $. Dazu ca. 1–3 $ für Bilder, TTS und Musik.
- **Vor Schritt 3 dem Nutzer die Kosten nennen.**
- **Andere Werkzeuge:**
  - **Open Higgsfield:** kostenlose Oberfläche, aber nur für einen bezahlten Plattform-Key. Gut für manuelle Tests, nicht für die Pipeline.
  - **VoiceStudio** (AGPL): kostenlose lokale TTS, aber nur auf dem eigenen PC des Nutzers. Diese Cloud-Sitzung erreicht dessen localhost nicht.
- **Offen für später:** Arabische Untertitel über libass zeigen hier Kästchen statt Schrift (Stand 01.12.2026). Erst relevant, wenn andere Sprachen beauftragt werden.
