# Reverse-Analyse: KI-Videos auf TikTok

Stand: 30.11.2026 · Grundlage: 6 Video-Links, davon 4 heruntergeladen und technisch analysiert, 2 nur über Seitendaten

## Kurzfassung

Die 6 Links zeigen **4 verschiedene Produktionsarten** aus 5 Kanälen.

| # | Kanal | Typ | Aufrufe | Kern der Produktion |
|---|---|---|---|---|
| A | @destiny_valley_eg (2 Links) | Chinesische Short-Drama-Serie, arabisch lokalisiert, über TikToks eigene Drama-Funktion | 4,8 Mio. / 987K | Vertrieb und Lokalisierung, nicht Eigenproduktion |
| B1 | @liebmanfrutch | KI-Obst-Drama, Deutsch | 85,9K | KI-Video mit gesprochenem Dialog, Clips bis 8 s, CapCut-Schnitt |
| B2 | @obstherz.geschichten | KI-Obst-Soap, Deutsch, „Teil 3" | 10,4K (am Upload-Tag) | KI-Video in Blöcken von etwa 15 s mit mehreren Einstellungen und Dialog |
| C | @craziest_a44 | KI-Cartoon-Zusammenschnitt, Englisch | 4,1 Mio. | Clips à 10 s, ein Abschnitt nachweislich aus **Dreamina** (ByteDance) |
| D | @informatik.quiz | Erklärvideo, Deutsch | 268,6K | **Keine Video-KI**: programmierte 3D-Animation plus Sprecherstimme |

---

## A · Destiny Valley (@destiny_valley_eg)

**FAKT** (aus den TikTok-Seitendaten, `webapp.video-detail`):
- Profil: „DESTINY VALLEY LLC", 17,7K Follower, 389,2K Likes, Bio: „We create and release original short drama works for viewers worldwide."
- Beide Videos sind Folgen einer TikTok-Drama-Serie (`dramaInfo`):
  - Originaltitel auf Chinesisch: **„F级觉醒者从零逆袭成超级英雄"** („Ein F-Rang-Erwachter steigt aus dem Nichts zum Superhelden auf")
  - Beschreibung ebenfalls auf Chinesisch
  - 50 Folgen, Gesamtlänge 4.678 s (78 Min.), **15,3 Mio. Aufrufe der Serie**
  - Genres: Fantasy, Lost Child, Action
  - Status „isLimitedFree" (nur begrenzt kostenlos)
- Hochgeladen aus Ägypten (`locationCreated: EG`). Die Videotitel sind arabisch, z. B. „Folge 9 der Serie …".
- Keine KI-Kennzeichnung (`IsAigc: false`).
- Das Video selbst liefert TikTok im Web ohne Login nicht aus (`playAddr` leer). Den Inhalt konnte ich deshalb **nicht sehen**.

**SCHLUSSFOLGERUNG:**
- Das Studio produziert nicht selbst. Es nimmt eine chinesische Serie und lokalisiert sie für den arabischen Markt.
- „isLimitedFree" heißt: Die ersten Folgen sind gratis, der Rest kostet. TikTok verkauft die Folgen direkt.
- Auf DramaBox gibt es eine Serie mit gleichem Inhalt und ebenfalls 50 Folgen: „F-Rank Awakening: Zero to Superhero".

**OFFEN:** Ob die Serie mit echten Schauspielern gedreht oder KI-generiert ist, lässt sich ohne das Videobild nicht sagen. Die DramaBox-Seite blockiert automatische Abrufe.

---

## B · KI-Obst-Dramen (@liebmanfrutch, @obstherz.geschichten)

**FAKT** (Einzelbilder, Schnitterkennung, Transkription):
- **Stil:** 3D im Pixar-Look, Figuren mit Obstköpfen bzw. Obstkörpern.
- **Status-Etiketten auf den Köpfen** (Liebman): „€1K", „€14K", „€300K", „€32M". Das Vermögen der Figur ist sofort lesbar.
- **Dialog:** Deutscher Dialog mit sichtbarer Lippenbewegung beim jeweiligen Sprecher, geprüft per Einzelbildfolge bei 5 Bildern/s. Die Tonspur ist durchgehend Sprache (Liebman 106 von 118 s, Obstherz 154 von 158 s).
- **Untertitel:** ein Wort pro Einblendung, Großbuchstaben, mittig. Das entspricht den automatischen Untertiteln von CapCut.
- **Übergänge und Texttafeln:** Wisch- und Zoom-Unschärfe als Übergang (Liebman bei 58 s, Obstherz bei 74 s). Texttafeln wie „am nächsten Morgen…", „Ein paar Tage später…", „Teil 3".
- **Clip-Struktur Liebman:** Die Schnitte liegen fast genau auf den Dialoggrenzen (5 · 11 · 25 · 33 · 40 · 48 · 55 · 61 · 71 · 80 · 88 · 92 · 96 s). Jeder Clip ist höchstens 8 s lang, mehrere genau 8,0 s. **Ein Clip entspricht einer Dialogzeile.**
- **Clip-Struktur Obstherz:** harte Blockwechsel etwa alle 15 s (15,9 · 14,4 · 16,3 · 16,9 · 13,2 · 15,8 · 14,1 · 14,0 s). Innerhalb eines Blocks wechseln die Kamerawinkel, und es fallen 5 bis 6 kurze Dialogzeilen von je 2 bis 3 s.
- **Technik:** 1080×1920. Obstherz mit 60 fps (nachträglich hochgerechnet bzw. so exportiert).
- In der Datei von Liebman steht keine KI-Kennzeichnung (`aigc_label_type: 0`).
- **Länge:** Beide Videos sind länger als 60 s (118 s / 158 s).
- **Dramaturgie Liebman:** Ein guter Mensch hilft, wird gefeuert und gedemütigt. Der vermeintlich Arme entpuppt sich als Multimillionär, kauft die Firma und belohnt ihn.
- **Dramaturgie Obstherz:** Familien-Seifenoper mit Fluch („Der Ton holt sich, wer lügt") und Cliffhanger. Am Ende die Aufforderung: „Like und schreib's mir für Teil 4: Verzeihen oder gehen?"

**SCHLUSSFOLGERUNG:**
- Das Bild wird zusammen mit der Sprache erzeugt, oder es läuft danach ein Lippensync-Durchgang. Ein reines Standbild mit Stimme darüber ist es nicht.
- Die Länge über 60 s zielt auf das TikTok Creator Rewards Program, das nur Videos ab einer Minute vergütet.
- Die Kommentar-Aufforderung soll Interaktion erzeugen und auf den nächsten Teil binden.

**ANNAHME** (zu den Werkzeugen; aus der Struktur abgeleitet, nicht bewiesen):
- **Liebman:** Clips bis 8 s mit je einer gesprochenen Zeile passen zu **Google Veo 3.x**. Dessen Standard-Cliplänge sind 8 s mit erzeugtem Ton.
- **Obstherz:** Blöcke von etwa 15 s mit mehreren Einstellungen und Dialog passen zu Generatoren mit Mehrfach-Einstellungen und Ton bis 15 s, also **Sora 2, Seedance 2.0 oder Kling 3.x**.
- **Konsistente Figuren** über alle Szenen: Referenzbilder bzw. Figurenblätter (Bildgenerator), dann Bild-zu-Video oder Referenz-Funktion.

### Nachbau-Pipeline (Format B)

1. **Drehbuch (Sprachmodell):**
   - Fester Plot: Ungerechtigkeit, Demütigung, Enthüllung bzw. Rache.
   - 15 bis 25 Dialogzeilen, jeweils 1 Zeile pro Clip von 8 s oder 5 bis 6 Zeilen pro Block von 15 s.
   - Am Ende ein Cliffhanger plus Frage an die Zuschauer.
2. **Figuren:**
   - Pro Figur ein Referenzbild: Obstsorte plus Kleidung, Namensschild, Vermögensetikett.
   - Den Stil-Prompt für alle Szenen gleich halten („Pixar-style 3D, warm cinematic lighting, 9:16").
3. **Szenen generieren:**
   - Pro Clip ein Prompt mit Ort, Figuren, Kameraeinstellung, Emotion und **wörtlicher Dialogzeile in Anführungszeichen**.
   - Ton und Lippensync kommen direkt vom Modell.
   - Pro Szene 2 bis 3 Versuche einplanen.
4. **Schnitt in CapCut:**
   - Clips aneinanderreihen.
   - Automatische Wort-für-Wort-Untertitel.
   - 1 bis 2 Unschärfe-Übergänge.
   - Texttafeln für Zeitsprünge, „Teil X" als Einblendung.
   - Export 1080×1920.
5. **Veröffentlichung:**
   - Länge über 60 s.
   - Serie in Teilen, 1 bis 3 Teile pro Tag.
   - Hashtags wie `#kifrüchte #früchte #drama #teilN`.

---

## C · Baby-Cartoon-Zusammenschnitt (@craziest_a44)

**FAKT:**
- 98 s, 720×1280, Englisch. Indische Familienszenen („Chai for you?", „Papa, I will pay").
- 4,1 Mio. Aufrufe, 212,7K Likes, 42K Shares.
- Die ersten drei Clips sind exakt 10,3 / 10,0 / 10,2 s lang, danach folgen schnelle Schnitte.
- **Von 0:29 bis 0:53 ist ein Wasserzeichen bzw. eine Werbeeinblendung „Dreamina AI – $1.5/month ONLY" zu sehen.**
- Figuren und Stil wechseln zwischen den Abschnitten (anderes Baby, andere Eltern).
- In der Datei steht keine KI-Kennzeichnung (`aigc_label_type: 0`).

**SCHLUSSFOLGERUNG:**
- Mindestens ein Abschnitt stammt aus **Dreamina**, der KI-Plattform von ByteDance/CapCut mit Seedance-Videomodellen.
- Das Video ist ein **Zusammenschnitt aus Clips verschiedener Herkunft**. Die fremde Werbeeinblendung spricht für zumindest teilweise wiederverwendetes Material.
- Die Clip-Länge von 10 s ist eine Standard-Generierungslänge.

**Risiko für Nachahmer:** Wiederverwendetes Material wird von TikTok als „nicht original" gewertet und aus der Vergütung ausgeschlossen. Dazu kommt das Urheberrechtsrisiko.

---

## D · Informatik Quiz (@informatik.quiz)

**FAKT:**
- 64 s, 1080×1920, 30 fps. Laut Schnitterkennung keine Schnitte, sondern eine durchgehende Kamerafahrt.
- Low-Poly-3D-Szene (Computer im Kreis, Switch, Router, Stadt, Globus, Seekabel).
- **Texte im Bild exakt lesbar** („45 Kabel bei nur 10 Computern", „142.250.185.78", „Alle anderen warten").
- Durchgehende Sprecherstimme auf Deutsch, Wort-für-Wort-Untertitel.
- Dramaturgie: Ein Problem führt zur Lösung, dazu der Fachbegriff („Das ist ein Switch / Router / DNS").
- Ende: „Glückwunsch, du hast das Internet gebaut."

**SCHLUSSFOLGERUNG:** Das ist **keine generative Video-KI**. Videomodelle können Zahlen und Text nicht so fehlerfrei darstellen und keine 64 s lange schnittfreie Kamerafahrt erzeugen. Gemacht ist es als **3D-Animation**, z. B. in Blender, Unity oder three.js, vermutlich per Code bzw. mit KI-Hilfe beim Programmieren.

**ANNAHME:** Die Stimme ist eine Text-to-Speech-Stimme, z. B. von ElevenLabs. Die Untertitel kommen aus CapCut. Das Skript hat ein Sprachmodell geschrieben.

---

## Geschäftsmodell und Einordnung

| Format | Erlösquelle | Eintrittshürde | Verteidigungsfähigkeit |
|---|---|---|---|
| A · Lizenz-Drama | TikTok-Drama-Bezahlfolgen, Lokalisierung | Lizenzzugang zu chinesischen Studios | Hoch (Verträge, Katalog) |
| B · KI-Obst-Drama | Creator Rewards (Videos über 60 s), Reichweite, später Produktplatzierung | Niedrig | Niedrig. Der Vorsprung liegt in Story, Serienbindung und Takt, nicht im Werkzeug. |
| C · Zusammenschnitt | Creator Rewards, Reichweite | Sehr niedrig | Keine; Plattform- und Rechte-Risiko |
| D · Erklär-3D | Creator Rewards, Expertenstatus, Kurse | Mittel (Animation und Fachwissen) | Mittel (Stil und Wissen schwer kopierbar) |

**Die ungemütliche Wahrheit:** Die Werkzeuge sind nicht der Vorsprung. Jeder hat Zugriff auf dieselben Modelle. Format B ist bereits gesättigt. Gewinner unterscheiden sich durch Plot-Formeln mit Suchtfaktor, Serienstruktur und Veröffentlichungstakt. Das reichweitenstärkste Format (C, 4,1 Mio.) ist zugleich das rechtlich riskanteste.

**Plattformrisiko:** Bei keinem der geprüften Videos ist eine KI-Kennzeichnung gesetzt. TikTok verlangt eine Kennzeichnung für KI-Inhalte. Fehlt sie, drohen Reichweitenverlust oder Löschung. Wer das nachbaut, sollte das Label setzen.

## Offene Punkte

- Destiny Valley: Inhalt nicht gesichtet, weil der Stream ohne Login gesperrt ist. Zur Klärung reicht eine Bildschirmaufnahme einer Folge.
- Exakte Modelle bei B: nur aus der Struktur abgeleitet. Zur Prüfung würde ich selbst je 1 Testszene in Veo 3.x und Seedance 2.0 erzeugen und vergleichen.
- Native Tonerzeugung oder Text-to-Speech mit Lippensync bei B: nicht gemessen, z. B. über einen Vergleich der Stimmlage derselben Figur über mehrere Clips.

## Methode

| Schritt | Werkzeug |
|---|---|
| Download und Metadaten | `yt-dlp` (keine Bot-Umgehung) |
| Seitendaten Destiny Valley | Headless-Chromium (Playwright) |
| Container-Metadaten | `ffprobe` |
| Suche nach Werkzeug-Spuren | `strings` |
| Schnitterkennung | `ffmpeg` scene detect, Schwellen 0,30 und 0,12 |
| Kontaktbögen | ein Bild alle 2 bis 5 s |
| Lippensync-Prüfung | Einzelbildfolgen mit 5 Bildern/s |
| Transkription | `faster-whisper` (small) |

REA (`rea-agents` 7.0.0) ist installiert, analysiert aber Programme und Apps, keine Videodateien. Für diese Analyse kam es deshalb nicht zum Einsatz.
