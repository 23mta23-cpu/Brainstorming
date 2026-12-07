"""Folge 1, Fassung 3 (realistischer Film-Look, umgebaut: kein sichtbares Sprechen, 26 Einstellungen), echtes Video, 24 fps.

  python3 folge_f1.py bilder <auftrag.json> [k02 …]   # Auftrag für bild.py: Schlüsselbilder mit Figuren-Anker als Referenz

  python3 folge_f1.py manifest     # Zeitplan nach den Stimmen in pilot/voices; prüft, ob jede Zeile in ihren Rohclip passt
  python3 folge_f1.py einpassen    # zu lange Zeilen: Pausen kürzen, höchstens 8 % schneller (vor manifest)
  python3 folge_f1.py musik        # Filmmusik als Noten, gespielt mit FluidR3 (MIT) -> R/musik.wav
  python3 folge_f1.py ton          # Dialog + Musik (musik.wav) + Geräusche, Stereo -> out/f1_mix.wav
  python3 folge_f1.py untertitel   # Wortuntertitel aller Zeilen -> out/f1_untertitel.ass
  python3 folge_f1.py clips <auftrag.json> id[:versuch] …   # Auftrag für video.py
  $SP/fluxenv/bin/python -I folge_f1.py einstellungen [ids]   # Farbe, Hochrechnen mit langsamem Schub, Einblendungen -> R/s<id>.mp4 (braucht cv2, im System-python3 fehlt es)
  python3 folge_f1.py ende         # Schnitt aller Einstellungen, Ton, Untertitel, Lautheit -> out/folge_f1.mp4
Arbeitsordner (Schlüsselbilder, Clips, Stimm-Versuche) liegt außerhalb des Repos: SP.
"""
import json, math, os, subprocess, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.join(HIER, 'pilot')
SKILL = os.path.normpath(os.path.join(HIER, '../../../../.claude/skills/halal-serie'))
SP = os.environ.get('SP', '/tmp/claude-0/-home-user-Brainstorming/9564b1e8-effd-5be8-84ce-dedd2dc0aea2/scratchpad')
R = SP + '/v2'   # Arbeitsordner Fassung 2
PY = SP + '/fluxenv/bin/python'
SCR = os.path.join(SKILL, 'scripts')   # angleichen.py, hochrechnen.py (Modellpfade relativ zu SP)
OUT = os.path.join(PILOT, 'out')
FPS, SR = 24, 44100
FONT = os.path.join(SKILL, 'assets/fonts/Rubik-700.ttf')
TEXT = {'y1': 'Das kann nicht sein.', 'b1': 'Guten Morgen, Frau Kaya. Ich habe es schon gehört.', 'y2': 'Woher? Ich weiß es seit zwei Minuten.',
        'b2': 'Meine Bank überwacht Ihr Konto. Steht im Vertrag.', 'b3': 'Sie haben sieben Tage. Dann gehört Fernweg mir.',
        'y3': 'Ich finde das Geld.', 'b4': 'Das hoffe ich. Für Ihre Familie.',
        'd1': 'Hier ist Deniz. Sprich nach dem Piep. Oder lass es.', 'y4': 'Deniz. Ruf mich an. Sofort.', 'y5': 'Deniz…?',
        's1': 'Was machst du in seinem Zimmer?', 'y6': 'Wo war Deniz heute Nacht, Mama?', 's2': 'Bei mir. In der Klinik. Die ganze Nacht.',
        'y7': 'Sein Laptop war um 3:12 Uhr hier online.', 's3': 'Dann irrt sich der Laptop.', 'y8': 'Mama. Sieh mich an.',
        's4': 'Ich hatte eine lange Nacht. Lass mich.'}
# Fassung 2 (03.12.2026, Nutzer: „verwerf das Ganze“): realistischer Film-Look, Kaltstart, 26 Einstellungen. Fassung 1 steht in der Git-Geschichte.
# Fassung 3 (03.12.2026, Nutzer nach Test-Clip: „Mund sieht komisch aus, im Hintergrund passiert nichts“, Wahl „kostenlos hier, umgebaut“):
# gleiche Zeilen und Zeiten, aber nie ein sichtbar sprechender Mund. Während einer Zeile sieht man den Zuhörer, den Sprecher von hinten,
# nur Augen oder ein Detail. Kein MuseTalk mehr. Jede Einstellung mit Kamerabewegung und Leben im Hintergrund.
# (id, Szene, Sprecher, Stimme, geplante Dauer, Vorlauf, Nachlauf) – aus script.json
SHOTS = [(1, 'insert', 'yasmin', 'y1', 1.8, .5, .3), (2, 'loft', None, None, 2.2, 0, 0), (3, 'office', 'behr', 'b1', 3.6, .3, .4),
         (4, 'office', 'yasmin', 'y2', 3.0, .2, .35), (5, 'loft', 'behr', 'b2', 3.4, .2, .35), (6, 'loft', 'behr', 'b3', 3.6, .15, .35),
         (7, 'office', 'yasmin', 'y3', 1.8, .2, .45), (8, 'loft', 'behr', 'b4', 3.0, .2, .6), (9, 'insert', None, None, 2.0, 0, 0),
         (10, 'loft', 'yasmin', 'y5', 1.1, .45, .2), (11, 'loft', 'deniz', 'd1', 3.6, .3, .4), (12, 'loft', 'yasmin', 'y4', 2.6, .2, .35),
         (13, 'ident', None, None, 1.6, 0, 0), (14, 'stadt', None, None, 2.0, 0, 0), (15, 'wohnung', None, None, 2.0, 0, 0),
         (16, 'insert', None, None, 1.5, 0, 0), (17, 'wohnung', 'selma', 's1', 1.6, -1.0, .35), (18, 'wohnung', 'yasmin', 'y6', 2.6, .2, .35),
         (19, 'wohnung', 'selma', 's2', 3.4, .2, .35), (20, 'wohnung', 'yasmin', 'y7', 3.2, .2, .35), (21, 'wohnung', 'selma', 's3', 2.4, .3, .45),
         (22, 'wohnung', 'yasmin', 'y8', 2.2, .2, .45), (23, 'wohnung', 'selma', 's4', 3.0, .2, .45), (24, 'insert', None, None, 2.0, 0, 0),
         (25, 'wohnung', None, None, 1.6, 0, 0), (26, 'ende', None, None, 4.6, 0, 0)]
# Videoclip, Schlüsselbild (Fassung 3). Während einer Zeile ist der Mund des Sprechers nie lesbar:
# 3 Behr von hinten | 4 Behr hört Yasmin | 5, 6 Yasmin hört Behr | 7 Behr hört Yasmin | 8 Yasmin von hinten | 10 Hand vor dem Mund (Flüstern)
# 11 Yasmin hört die Mailbox | 12 Yasmin von hinten | 19 Yasmin hört Selma | 18, 22 Selma hört Yasmin | 20 Yasmin von hinten
# 17 J-Cut (vor = -1,0): Selmas Frage beginnt schon über dem Terminal (16) und endet 0,11 s nach dem Schnitt; Yasmin erschrickt danach
#    (w17, w17_v1, w17_v2 öffnen alle ab Rohbild ~18 den Mund vor Schreck, v1 dreht am natürlichsten; Untertitel endet vorher, 03.12.2026)
# 21 Selmas Hand | 23 Selma von hinten. Gleiches Schlüsselbild für Schuss/Gegenschuss, Bewegung und Seed je Einstellung eigen.
CLIP = {2: ('w02h', 'k02h'), 3: ('w03', 'k03b'), 4: ('w04', 'k03c'), 5: ('w05_v1', 'k04c'), 6: ('w06', 'k07'), 7: ('w07t', 'k07s'), 8: ('w08_v1m', 'k08m'),
        10: ('w10', 'k10c'), 11: ('w11', 'k11'), 12: ('w12', 'k12'), 14: ('w14', 'k14'), 15: ('w15', 'k15'), 17: ('w17_v1', 'k18'),
        18: ('w18_v1', 'k17'), 19: ('w19', 'k18'), 20: ('w20e_v7', 'k20e'), 21: ('w21', 'k21'), 22: ('w22', 'k19'), 23: ('w23', 'k23'), 25: ('w25', 'k25')}
TELEFON = {4, 5, 6, 7, 8, 11}   # Stimme durchs Telefon (300–3400 Hz): Kamera ist beim Zuhörer

# Schlüsselbilder (FLUX.2 klein) im realistischen Film-Look; Anker je Figur als Referenz (serien/null/figuren/*_anker_real.jpg)
FOTO = ('Photorealistic cinematic film still, shot on ARRI Alexa with a 35mm lens, natural skin texture, subtle film grain, realistic lighting, '
        'shallow depth of field, teal and amber color grade, vertical 9:16.')
# Wo Leben im Hintergrund sichtbar sein soll: keine Unschärfe dahinter (Brei bewegt sich nicht sichtbar)
FOTO_TIEF = FOTO.replace('shallow depth of field', 'deep focus, the background sharp and detailed')
Y_REF = ('The woman from the reference image (Yasmin): same face, same dark brown eyes, same low bun, same camel wool coat over cream turtleneck, '
         'small gold stud earrings.')
S_REF = ('The woman from the reference image (Selma): same face, same black hijab covering her hair, neck and chest, same long dark-green wool coat '
         'over a high-necked navy top.')
B_REF = 'The man from the reference image (Behr): same face, same silver hair combed back, same navy suit and open white shirt.'
REST = ' Modest clothing, long sleeves. No text, no logos.'
# Identitäts-Strings wortgleich aus der Serienbibel (Regie 06.12.2026), nie abtippen: ID['SELMA'] usw.
ID = {z.split(',')[0]: z for z in open(os.path.join(HIER, '../../bibel.md'), encoding='utf-8').read().split('```text')[1].split('```')[0].split('\n') if z}
BILD = {   # Schlüssel: (Figur für den Anker oder None, Prompt)
    'k02': ('yasmin', f'{Y_REF} Medium close-up before dawn: she sits at a desk in a dark loft office and stares at her laptop, frozen in quiet '
            'disbelief, restrained expression, smooth forehead, her face lit '
            'by the cold glow of the screen from the front at eye level, a warm desk lamp behind her. Exactly one smartphone lies flat on the desk '
            'to the left of the laptop, screen up, lighting up with an incoming call. The laptop is seen from the side, its plain dark lid without '
            f'any logo. Rain drops on the glass wall behind her; through it the city with streets, car lights and lit windows. {FOTO_TIEF} Natural '
            f'face.{REST} No apple logo, no brand marks.'),
    'k03': ('behr', f'{B_REF} Medium close-up, three-quarter view facing the camera: he stands at the floor-to-ceiling window of a top-floor office '
            'at sunrise and holds a smartphone to his ear, calm, a faint polite smile, mouth closed. Golden sunrise light, blurred Frankfurt '
            f'skyline behind him. {FOTO}{REST}'),
    'k03b': ('behr', f'{B_REF} Seen from behind: he stands at the floor-to-ceiling window of a top-floor office at sunrise and holds a smartphone '
             'to his right ear; we see the back of his head, his shoulders and the phone, not his face. Below him the city wakes up: streets with '
             f'car headlights, lit office windows, a golden sky, no aircraft. Warm sunrise light. {FOTO_TIEF}{REST} Exactly one phone.'),
    'k04': ('yasmin', f'{Y_REF} Medium close-up: she stands in a dark loft office before dawn and holds a smartphone to her right ear with her right '
            'hand, listening, tense, mouth closed, looking slightly off-camera. Behind her a large glass wall with the blurred city lights of '
            f'Frankfurt. Soft cool light from the window on one side of her face, warm desk-lamp light on the other. {FOTO}{REST} Exactly one phone.'),
    'k05': ('behr', f'{B_REF} Close-up, three-quarter view facing the camera: he holds a smartphone to his ear, unbothered, cold pale blue eyes, '
            f'mouth closed. Warm golden side light on half of his face, dark blurred office background. {FOTO}{REST}'),
    'k07': ('yasmin', f'{Y_REF} Close-up: she holds a smartphone to her right ear in the dark loft office before dawn, jaw set, determined, mouth '
            'closed, looking slightly off-camera. Soft cool window light on one side of her face, warm lamp light on the other, city-light bokeh. '
            f'{FOTO}{REST} Exactly one phone.'),
    'k08': ('yasmin', f'{Y_REF} Seen from behind over her left shoulder: she stands close to the large glass wall of a dark loft office before '
            'dawn and holds a smartphone to her right ear; her face is turned away toward the city, only her ear, cheek line and low bun are '
            'visible. Rain drops on the glass in focus; behind them the city at night with streets, moving car lights and lit windows. Cool blue '
            f'light. {FOTO_TIEF}{REST} Exactly one phone.'),
    # k10b (nur Augen, untere Gesichtshälfte im Schatten) verworfen: FLUX zeigte doch den Mund und Blick in die Kamera. Jetzt Hand vor dem Mund.
    'k02e': ('yasmin', f'{Y_REF} Close-up of her face and shoulders: she sits at her laptop in a dark loft office before dawn and stares at the '
             'screen, frozen in quiet disbelief, restrained expression, smooth forehead, eyes open looking down at the screen, not into the lens, '
             'lips closed; the cold glow of the screen lights her face from the front. In the lower foreground, slightly out of focus, exactly one '
             'smartphone lies flat on the desk, screen up, lighting up with an incoming call. Behind her a dark glass wall with rain drops and soft '
             f'blurred city lights. {FOTO}{REST} No apple logo, no brand marks.'),
    # k02h: ohne Gesicht. FastWan tauschte Yasmins Gesicht in Einstellung 2 viermal in den ersten Bildern aus (k02, k02e, k02f)
    'k02h': ('yasmin', 'The woman from the reference image (Yasmin), but only her hands and forearms are visible: same camel wool coat sleeves over '
             'cream turtleneck cuffs. Close-up on a desk in a dark loft office before dawn: her hands rest frozen on the keyboard of an open laptop '
             'whose screen casts a cold glow on them; beside the laptop exactly one smartphone lies flat on the desk, screen up, lighting up with an '
             'incoming call. Behind, out of focus, a dark glass wall with rain drops and soft blurred city lights. No face visible. '
             f'{FOTO}{REST} No apple logo, no brand marks, nothing readable on the screens.'),
    # k02f: Bildausschnitt und Licht von k10c (dort hielt FastWan das Gesicht), zweite Referenz = k10c
    'k02f': ('yasmin', Y_REF.replace('the reference image', 'the first reference image') + ' Same place, camera angle, framing and light as the '
             'second reference image. Close-up of her face: she sits at her laptop in a dark loft office before dawn, the cold glow of the screen '
             'lights her face from the front. Her hands rest on the keyboard below the frame, nothing touches her face. She stares at the screen, '
             'frozen in quiet disbelief, restrained expression, smooth forehead, eyes open looking down at the screen, not into the lens, lips '
             'closed. At the bottom right edge, out of focus, exactly one smartphone lies flat on the desk, its screen lighting up with an incoming '
             f'call. Dark glass wall behind her with rain drops and a few soft blurred city lights. {FOTO}{REST} No apple logo, no brand marks.', ['k10c']),
    # k07s: Behr als Silhouette im Profil (Augen und Mund nicht lesbar): in k05/k05c sah er in drei Durchläufen in die Linse und öffnete den Mund
    'k07s': ('behr', f'{B_REF} Medium close-up in silhouette: he stands in profile at the floor-to-ceiling window of a top-floor office at sunrise '
             'and holds a smartphone to his ear on the side facing the camera. The low golden sun is behind him: his face is in deep shadow, only a '
             'thin warm rim light outlines his silver hair, forehead, nose and shoulders; his eyes are not visible. Beyond the glass the city skyline '
             f'glows in the sunrise, tiny cars with headlights on the streets far below. Soft lens flare. {FOTO}{REST} No aircraft. Exactly one phone.'),
    'k05c': ('behr', f'{B_REF} Close-up, three-quarter view: he holds a smartphone to his right ear, unbothered, his cold pale blue eyes look to '
             'the side out of the window, past the camera, not into the lens, mouth closed. Warm golden sunrise light on half of his face, dark '
             f'blurred office background. {FOTO}{REST}'),
    'k10c': ('yasmin', f'{Y_REF} Close-up of her face: she sits at her laptop in a dark loft office before dawn, the cold glow of the screen lights '
             'her face; the fingertips of her right hand are pressed against her lips and her hand covers her mouth. Her wide dark eyes look down '
             f'at the screen in quiet disbelief, not into the lens, smooth forehead. Dark room behind her with a few soft blurred city lights. {FOTO}{REST}'),
    # k03c, k04c: wie k03, k04, aber Blick neben die Kamera (k03 und k04 sahen in die Linse)
    'k03c': ('behr', f'{B_REF} Medium close-up, three-quarter view: he stands at the floor-to-ceiling window of a top-floor office at sunrise and holds '
             'a smartphone to his ear, calm, a faint polite smile, mouth closed; his eyes look out of the window to the side, past the camera, not '
             f'into the lens. Golden sunrise light, blurred Frankfurt skyline behind him. {FOTO}{REST}'),
    'k04c': ('yasmin', f'{Y_REF} Medium close-up: she stands in a dark loft office before dawn and holds a smartphone to her right ear with her right '
             'hand, listening, tense, mouth closed; her eyes look sideways out of the window, past the camera, not into the lens. Behind her a large '
             'glass wall with the blurred city lights of Frankfurt. Soft cool light from the window on one side of her face, warm desk-lamp light '
             f'on the other. {FOTO}{REST} Exactly one phone.'),
    'k10': ('yasmin', f'{Y_REF} Extreme close-up of her face in three-quarter view: she looks down at a laptop screen just out of frame, the colour '
            'drained from her face, lips slightly parted in shock. Soft cool light from the screen falls on her face from the side at eye level, '
            f'warm lamp light behind her, dark background with city bokeh. {FOTO} Natural face, not scary, not looking into the camera.{REST}'),
    'k11': ('yasmin', f'{Y_REF} Medium shot: she walks slowly along the large glass wall of the dark loft office before dawn, holding a smartphone to '
            'her right ear with her right hand, her left arm relaxed at her side, listening, mouth closed, worried. City lights through the glass. '
            f'{FOTO}{REST} Exactly one phone.'),
    'k12': ('yasmin', f'{Y_REF} Seen from behind: she walks quickly away from the camera through the dark loft office toward the exit door, '
            'a smartphone at her right ear, her camel coat moving with her steps; her face is not visible. The large glass wall on the left with '
            f'city lights and rain drops, a desk lamp still on. {FOTO_TIEF}{REST} Exactly one phone.'),
    'k14': (None, 'Aerial view at dawn: exactly one dark car crosses a modern concrete bridge over the river Main with its headlights on; in the '
            'background the Frankfurt skyline of modern glass skyscrapers under a pale pink sunrise sky, mist over the water, street lights still on. '
            'Photorealistic cinematic drone shot, natural colors, vertical 9:16. No churches, no towers with spires, no other cars, '
            'no readable signs, no billboards, no text, no logos.'),
    'k15': ('yasmin', f'{Y_REF} She has just rushed through the open door into her younger brother\'s student room and stops, one hand on the door '
            'frame, breathing hard, lips slightly parted, her eyes searching the empty unmade bed. Plain light walls without posters or pictures, '
            'a plain black desk chair, a desk with an open laptop whose screen is black. Early morning: cool blue daylight from the window, a warm '
            f'ceiling light. Medium-wide shot from inside the room toward the door. {FOTO}{REST} No posters, nothing on the laptop screen.'),
    'k17': ('selma', f'{S_REF} Medium-long shot from inside a dim student room toward the open door: she stands in the doorway, keys in her right hand, '
            'just home from a night shift. Behind her a long narrow apartment hallway with a coat rack and closed doors on the side, lit by a warm '
            'ceiling lamp; no bed and no bedroom behind her. She looks into the room, surprised and alert, composed, mouth closed. Cool morning '
            f'light from the room\'s window on her face. {FOTO} Dignified, early fifties. No other people.{REST}'),
    'k18': ('yasmin', f'{Y_REF} Close-up in her brother\'s student room in the early morning: she looks toward the open door with quiet worry, mouth '
            'closed, eyebrows slightly drawn together. Warm amber light from the hallway on her face, soft cool daylight from the window on the '
            f'other side, plain light walls without posters. {FOTO}{REST}'),
    'k19': ('selma', f'{S_REF} Close-up in the doorway, behind her a narrow apartment hallway with a coat rack lit by a warm ceiling lamp (no bed, no '
            'bedroom): she looks calmly at someone in front of her, '
            f'perfectly composed, too calm, mouth closed. Cool daylight on her face. {FOTO} Dignified, early fifties, no sadness. No other people.{REST}'),
    # Regie 06.12.2026 (F7): Kamera steht im Zimmer und schaut hinaus, hinter Selma also der Flur aus E18/E21/E22, keine Zimmerwand. Referenz k17 = Selma im Flur
    'k20': ('k17', f'The woman from the reference image: same face, same eyes, same black hijab. {ID["SELMA"]}. Over-the-shoulder shot from inside a '
            'bright student bedroom toward its open white door: in the left foreground, out of focus and seen from behind, a young woman with dark '
            'brown hair in a low bun and a camel wool coat holds an open plain silver laptop in front of her, its screen facing the camera and showing '
            'a plain white page. In the open doorway on the right stands the older woman, facing the young woman, composed, mouth closed. Behind her '
            'the same narrow apartment hallway as in the reference image recedes into depth: cream walls, dark wooden door frames, a warm ceiling '
            f'lamp, soft early morning light. {FOTO}{REST}'),
    'k21': ('selma', 'Extreme close-up of the hand of the woman from the reference image, in the sleeve of her dark-green wool coat, gripping a '
            'small key ring so tightly that the knuckles turn pale; behind it, out of focus, a narrow apartment hallway lit by a warm ceiling lamp. '
            f'Early morning. Only the hand and sleeve are visible, no face. {FOTO}{REST}'),
    'k23': ('selma', f'{S_REF} Seen from behind: she walks slowly away down a narrow apartment hallway without turning around, her black hijab and '
            f'dark-green coat visible from behind. Dim early-morning light, a door at the end of the hallway. {FOTO}{REST}'),
    # k25 (Regie-QC F1, 06.12.2026): „fear and guilt“ in Extremnah machte Selma älter und fremd. Jetzt Verhalten statt Gefühl,
    # Referenz ist k19 (ihr Gesicht in E18/E22), nicht der Anker
    'k25': ('k19', f'The woman from the reference image: same face, same eyes, same black hijab. {ID["SELMA"]}. Close-up in a dim narrow '
            'apartment hallway in the early morning, a warm ceiling lamp far behind her out of focus: she stands alone, her gaze lowered to the floor, '
            'eyelids half closed, lips pressed together, forehead smooth, face still. Soft cool daylight on the left side of her face, the right side '
            f'in soft shadow. {FOTO}{REST}'),
}
# Von Hand nachbearbeitet (02./03.12.2026): k04 Laptop-Logo übermalt; k17 = k19 voll, k19 = Ausschnitt daraus (gleicher Flur in 17/19/21);
# k20 (06.12.2026): FLUX-Kandidat Seed 420 (k20_420.png), Bildschirm = inserts/terminal_1.png per scripts/schirm_einsetzen.py, Ecken an den
#   Rahmenlinien gemessen: --ecken 280.5,784 511.5,820 466.5,986.5 235.5,936.5 (unten links hinter Yasmins Schulter, aus den Kanten errechnet).
# k14 Firmenschild auf dem Hochhaus übermalt.
# k02: „in shock“ ergab eine Grimasse, FLUX-Bearbeitung half nicht -> neu erzeugt mit ruhigem Prompt (Seed 422, ohne Laptop-Logo).
# Fassung 3: k02 war halbnah, FastWan veränderte das kleine Gesicht in zwei Durchläufen (älter, runder) -> k02e als echte Nahaufnahme.
# k05 („facing the camera“): Behr sah in zwei Durchläufen immer wieder in die Linse -> k05c mit Blick zum Fenster.
# Fassung 3: k03b Flugzeug wegretuschiert (flog frontal aufs Hochhaus zu); k03b und k04c gespiegelt, damit das Telefon wie in den
# Nachbar-Einstellungen am rechten Ohr ist (FLUX hält sich nicht an „right ear“).
# Einstellung 8 (von hinten): Clip w08_v1 und k08 gespiegelt (w08_v1m, k08m), dort war es das linke Ohr.
# Einstellung 2: w02h ab Bild 21 unbrauchbar (sie reißt die Hand in die Luft) -> umbau2: Bilder 0–20 rückwärts gedehnt, Display an, Vibration.
# Einstellung 7: w07t ohne Schnur, Mund im Gegenlicht nicht zu sehen, Telefon am rechten Ohr.
# Einstellung 2: auch w02f (k02f) tauschte das Gesicht nach 4 Bildern -> ohne Gesicht: Hände und Handy (k02h).
# Einstellung 2: w02e verlor das Gesicht sofort (Blick nach unten, Licht von unten, Gesicht klein) -> k02f im Bildausschnitt von k10c.
# Einstellung 7: in k07s hing ein dünnes Kabel vom Handgelenk, FastWan machte eine gedrehte Schnur daraus -> k07s retuschiert, w07t.
# Einstellung 7: w07c sah ab Bild 20 in die Linse und öffnete den Mund (dritter Durchlauf so) -> Silhouette k07s.
# Einstellung 5: w05 öffnete am Ende die Lippen (Bild 69–84) -> neuer Seed w05_v1, Lippen über alle 93 Bilder geschlossen.
# Einstellung 6: w06 bleibt. Der zweite Durchlauf w06_v1 öffnete den Mund zweimal (Bild 32–40, 60–68), wirkte wie Sprechen.
ANKER = {f: os.path.join(HIER, f'../../figuren/{f}_anker_real.jpg') for f in ('yasmin', 'selma', 'behr')}

# Bewegungs-Prompts für FastWan: Figur, Handlung, Kamera, Stil (realistisch).
YAS = 'A woman with dark hair in a low bun, small gold stud earrings, camel wool coat over a cream turtleneck'
SEL = 'A woman in her early fifties wearing a black hijab that covers her hair, neck and chest and a long dark-green wool coat over a high-necked navy top'
BEH = 'A silver-haired man in a navy suit and an open white shirt, no tie,'
STIL = ('Photorealistic cinematic film, natural skin texture, realistic subtle facial expressions, realistic body movement, steady consistent '
        'lighting. Modest clothing, long sleeves.')
klein = lambda t: t[0].lower() + t[1:]
BEWEGUNG = {   # Fassung 3: Zuhörer mit geschlossenen Lippen, Sprecher nur von hinten. Bei Gesichtern bewegt FastWan weder Kamera noch Hintergrund
               # (Probe 03.12.): dort nur Schauspiel (Augen offen, Blick neben die Kamera), Kamera und Leben macht kamera.py (KAMERA)
    2: 'Close-up on a desk in a dark loft office before dawn: a woman\'s hands in camel coat sleeves rest frozen on a laptop keyboard; '
       'beside the laptop a smartphone lies on the desk, its screen lights up with an incoming call and it vibrates softly; after a moment '
       'her right hand slowly moves toward the phone and stops above it. Rain drops run down the dark glass in the background, blurred '
       f'city lights. Slow push-in. {STIL} No text, no logos. No face.',
    3: f'Seen from behind: {klein(BEH)} stands at the floor-to-ceiling window of a top-floor office at sunrise, holding a phone to his right ear; his '
       'face is never visible, he does not turn around. Below him the city wakes up: cars with headlights move along the streets, lights go on in '
       f'office windows, the rising sun glows behind the towers. Slow dolly toward the window. {STIL} No text, no logos, no aircraft.',
    4: f'{BEH} stands at the window of a top-floor office at sunrise, holding a phone to his ear. He listens in silence with a faint polite smile, '
       'lips closed, he does not speak; his eyes stay open and calm and rest on a point beside the camera, one slow blink, small natural head '
       f'movements. {STIL} No text, no logos.',
    5: f'{YAS} holds a smartphone to her right ear in a dark loft office before dawn. She listens in silence, tense and alert, lips pressed '
       'together, she does not speak; her eyes stay open the whole time and look to the side past the camera, never into the lens; one slow '
       f'blink. {STIL} No text, no logos. Exactly one phone.',
    6: f'Close-up of {klein(YAS)} holding a smartphone to her right ear in the dark loft office before dawn. She listens in silence to a threat, '
       'lips pressed together, jaw set, she does not speak; her eyes stay open and look past the camera, she swallows once, one slow blink. '
       f'{STIL} No text, no logos. Exactly one phone.',
    7: f'Silhouette of {klein(BEH)} in profile against the floor-to-ceiling window of a top-floor office at sunrise, holding a phone to his ear; '
       'his face stays in deep shadow, only a golden rim light on his hair and profile. He listens in silence, completely still and unbothered, '
       'he slowly lifts his chin. Beyond the glass the sun rises over the city, small cars move along the streets far below, a soft lens flare '
       f'drifts. Slow push-in. {STIL} No text, no logos, no aircraft.',
    8: f'Seen from behind over her shoulder: {klein(YAS)} stands at the large glass wall of a dark loft office before dawn, phone at her right ear, '
       'her face turned away toward the city and never visible. She stands motionless and listens, the phone stays at her ear the whole time. '
       'Rain drops run down the glass, car lights move along '
       f'the wet streets far below, lit office windows flicker. Slow push-in. {STIL} No text, no logos. Exactly one phone.',
    10: f'Close-up of {klein(YAS)} at her laptop in a dark loft office before dawn, lit by the cold glow of the screen; the fingertips of her right '
        'hand stay pressed against her lips, her hand covers her mouth the whole time. Her eyes stay open, slowly widen in quiet disbelief and move '
        f'across the screen; one blink. {STIL} No text.',
    11: f'{YAS} walks slowly along the large glass wall of a dark loft office before dawn, holding one phone to her right ear. She listens in '
        'silence, lips pressed together the whole time, worried, she does not speak. Through the glass the city lights flicker, car lights move '
        f'on the streets far below, rain drops on the glass. The camera tracks slowly alongside her. {STIL} No text, no logos.',
    12: f'Seen from behind: {klein(YAS)} walks quickly away from the camera through the dark loft office toward the exit door, phone at her right '
        'ear, her coat moving with her steps; her face is never visible, she does not turn around. City lights and rain drops on the glass wall '
        f'at the side. Handheld camera follows her. {STIL} No text, no logos. Exactly one phone.',
    14: 'Aerial drone shot at dawn: a single dark car drives across a bridge over the river Main in Frankfurt with its headlights on; mist drifts over '
        'the water, the skyline glows under a pale pink sunrise sky. The drone moves slowly forward and follows the car. Photorealistic cinematic '
        'film, natural colors. No readable signs, no text, no logos.',
    15: f'{YAS} rushes through the open door into a student room and stops abruptly, breathing hard, one hand on the door frame, her eyes searching '
        'the empty unmade bed. Plain light walls without posters, a desk with an open laptop with a black screen. Cool early-morning daylight, dust '
        f'floats in the light beam, a warm ceiling light. Handheld camera with a slight shake. {STIL} No posters, no text, no logos.',
    17: f'Close-up of {klein(YAS)} standing alone in her brother\'s student room in the early morning. Startled, she slowly turns her head over '
        'her shoulder toward the doorway, eyes wide open, lips pressed together the whole time, she does not speak. The doorway behind her stays '
        f'empty, nobody appears in it. {STIL} No text. Only one person in the shot.',
    # 18 (Regie-QC F2): vorher nur Pose. Jetzt der Moment, der die Lüge verrät: Blick kurz zu Boden und zurück
    18: f'{ID["SELMA"]}, stands in the doorway of an apartment hallway in the early morning, keys in her right hand. She listens in silence, her lips '
        'pressed together the whole time, her eyes on her daughter beside the camera; then her gaze drops briefly to the floor and comes back up. '
        f'{STIL} No text.',
    19: f'Close-up of {klein(YAS)} in her brother\'s student room in the early morning. She listens in silence, doubtful, lips pressed together, '
        'she does not speak; her eyes stay open and search her mother\'s face beside the camera, one slow breath, one slow blink. '
        f'{STIL} No text.',
    # Identitäts-String je nach Gesichtsgröße im Clip (07.12.2026, siehe bibel.md): bei 25 px Augenabstand machte er Selma jünger (w20_v1), ohne ihn
    # alterte sie bei 48 px um rund 15 Jahre, Lider zu, weißer Rand am Kopftuch (w20e_alt_v0 mit „the older woman“, w20e_v3 ohne Alterswort).
    # Wie E18 (52 px, hält): String vorne, Blick zur Tochter neben der Kamera. Von Yasmin nur Mantelrand und Hand im Bild, also nicht beschrieben (F9)
    20: f'{ID["SELMA"]}, stands in the doorway of an apartment hallway in the early morning. In the lower left foreground, out of focus, an open '
        'laptop is held still, its screen toward the camera. She listens in silence, her lips pressed together the whole time, eyes open, her eyes on '
        'her daughter beside the camera; she blinks once, slowly. The laptop, her hijab and coat and the hallway behind her do not change; the hallway '
        f'stays empty and no one else enters the frame. {STIL} No text.',
    21: 'Extreme close-up of a woman\'s hand in the sleeve of a dark-green wool coat, slowly closing tighter around a small key ring until the knuckles '
        'turn pale. Behind it, out of focus, a narrow apartment hallway with a warm ceiling lamp. Slow push-in. Photorealistic cinematic film, '
        'natural skin texture. No text, no logos.',
    22: f'Close-up of {klein(SEL)} in a doorway in the early morning. She avoids her daughter\'s gaze: lips closed, she does not speak, eyes open, '
        f'she slowly turns her head away toward the hallway. {STIL} No text.',
    23: f'{SEL} is seen from behind as she walks slowly away down a narrow apartment hallway and never turns around; her black hijab is visible from '
        'behind. Dim early-morning light, the warm ceiling lamp sways slightly, a door at the end of the hallway. Handheld camera follows slowly. '
        f'{STIL} No text.',
    # 25, 18 nach Regie-Skill (S1: Start, eine Handlung, Ende, Sperre; ohne CFG nur positive Fakten), Identitäts-String wortgleich
    25: f'Close-up of {ID["SELMA"]}, in a dim apartment hallway in the early morning. She stands still with her gaze lowered; she slowly closes her '
        f'eyes and lowers her head slightly, and her eyes stay closed until the end. Her lips stay pressed together the whole time. {STIL} No text.',
}
KAMERA = {   # kamera.py: Zoom des Vordergrunds (Hintergrund 40 %), Handkamera, vorbeiziehende Lichter je 100 Bilder; eben = ohne Parallaxe
               # Wo FastWan schon selbst heranfährt (6: Zoom 1,054 gemessen), nur wenig Zoom dazu
               # Heller Himmel hinter Hand am Bildrand (4): eben, die Tiefenmaske erfasst dünne Finger nicht, Parallaxe gäbe einen Schleier
               # eben: beide Ebenen gleiche Bewegung, Funkeln und vorbeiziehende Lichter trotzdem im Hintergrund (8: Autolichter in der nassen Stadt)
               # 3: FastWan fährt selbst heran (Zoom 1,049), die Stadt steht aber still (Änderung 0,98): nur Funkeln, eben wegen Haar vor hellem Himmel
               # punkt 40: nur kleine Lichter funkeln, nicht Sonne und Spiegelung (3, 7); sonst ein Loch im Lichthof
               # 2: eben, die Tiefenmaske zählte die hintere Hand zum Hintergrund, mit Parallaxe wurde sie ein Schleier
    2: {'zoom': .05, 'hand': .5, 'lichter': 3, 'eben': True}, 3: {'zoom': .01, 'hand': .3, 'lichter': 0, 'eben': True, 'punkt': 40},
    4: {'zoom': .05, 'hand': .5, 'lichter': 0, 'eben': True}, 5: {'zoom': .04, 'hand': 1, 'lichter': 3},
    6: {'zoom': .02, 'hand': .3, 'lichter': 2}, 7: {'zoom': .05, 'hand': .3, 'lichter': 2, 'eben': True, 'punkt': 40}, 8: {'zoom': .06, 'hand': .3, 'lichter': 3, 'eben': True}, 10: {'zoom': .04, 'hand': .3, 'lichter': 2},
    11: {'zoom': .03, 'hand': .3, 'lichter': 2, 'eben': True, 'punkt': 40},   # Zeitlupe: Stadt bewegt sich langsamer, Funkeln und Lichter laufen normal
    # Wohnung (15–25): punkt 1 = kein Funkeln, sonst flackern Deckenlampen, Türgriffe und Spiegelungen
    # 17–19 eben: vor dem scharfen Flur/Zimmer gab die Parallaxe einen verschmierten Rand um Schultern und Mantel (s18, 03.12.2026)
    # Leben (Regie 06.12.2026): Flurlampe setzt je Einstellung einmal kurz aus (lampe: 18, 20, 22, 23, 25), Astschatten im Wind im Fenster von Deniz' Zimmer (blaetter: 17, 19).
    # 15 ohne: Yasmin läuft selbst durchs Bild, und die Lampe dort ist die Zimmerlampe (die defekte ist die im Flur)
    17: {'zoom': .03, 'hand': 1, 'lichter': 0, 'eben': True, 'punkt': 1, 'blaetter': True},
    18: {'zoom': .05, 'hand': .5, 'lichter': 0, 'eben': True, 'punkt': 1, 'lampe': True},
    19: {'zoom': .04, 'hand': .5, 'lichter': 0, 'eben': True, 'punkt': 1, 'blaetter': True},
    22: {'zoom': .05, 'hand': .5, 'lichter': 0, 'eben': True, 'punkt': 1, 'lampe': True},   # eben: Selma dreht sich weg und geht, aus der festen Platte bliebe ein Fleck
    25: {'zoom': .05, 'hand': .3, 'lichter': 0, 'eben': True, 'punkt': 1, 'lampe': True},
    # Szene 2–3 ohne Gesicht im Vordergrund: Vorgaben, nach Messung der Rohclips (probe_qa: Zoom/Versatz) angepasst
    # 14: Laternen und Geländer dünn vor Wasser, 15: Hand am Türrahmen vor hellem Fenster -> eben; punkt 40, damit die Laternen nicht flackern
    14: {'zoom': .03, 'hand': .2, 'lichter': 0, 'eben': True, 'punkt': 40}, 15: {'zoom': .03, 'hand': .5, 'lichter': 0, 'eben': True, 'punkt': 1},
    # 20, 23: eben, sonst käme der Hintergrund aus einer festen Platte und Selma (Mitte des Bildes, im Flur weit weg) stünde darin still
    20: {'zoom': .04, 'hand': .5, 'lichter': 0, 'eben': True, 'punkt': 1, 'lampe': True},   # seit k20 neu (06.12.) Flurlampe hinter Selma im Bild
    21: {'zoom': .05, 'hand': .3, 'lichter': 0, 'eben': True, 'punkt': 1},   # ohne Lampe: hier zählt nur die Hand am Schlüssel
    23: {'zoom': .03, 'hand': .8, 'lichter': 0, 'eben': True, 'punkt': 1, 'lampe': True},
}
INS = SP + '/f1rest/inserts/'   # Code-Inserts (inserts.html), unverändert aus Fassung 1
os.environ.setdefault('ESRGAN', SP + '/models/realesrgan/realesr-general-x4v3.pth')   # Hochrechnen für realistischen Look

# Ausschnitt aus einem fertigen Schlüsselbild (x, y, B, H). k20e (Regie-QC F1, 07.12.2026): in k20 hatte Selma im Clip nur 25 px Augenabstand,
# FastWan malte ihr Gesicht bei jedem Seed runder. Hier 48 px (E18: 52 px); Laptop mit Terminal bleibt unten links, die Lampe oben im Flur.
TEILBILD = {'k20e': ('k20', (236, 300, 400, 693))}

def kbild(k):
    if k in TEILBILD:   # bei jedem Aufruf neu geschnitten: billig, und nie veraltet
        import cv2; q, (x, y, w, h) = TEILBILD[k]; cv2.imwrite(f'{R}/{k}.png', cv2.imread(kbild(q))[y:y + h, x:x + w])
    return f'{R}/{k}.png'

def rohclip(sid):
    return f'{R}/clips/{CLIP[sid][0]}.mp4'

def bilder(p):   # Anzahl Bilder eines Videos
    return int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets',
                               '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip() or 0)

def lade(p, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

def run(*a):
    r = subprocess.run(a, capture_output=True, text=True, cwd=SP)
    if r.returncode: print(r.stdout[-600:], r.stderr[-900:]); raise SystemExit(f'Fehler: {a[:3]}')
    return r.stdout

# ---------------- Zeitplan ----------------
def manifest():
    shots, t = [], 0.0
    for sid, szene, sprecher, stimme, plan, vor, nach in SHOTS:
        e = {'id': sid, 'szene': szene, 'start': round(t, 4)}
        dauer = plan
        if stimme:
            d = len(lade(os.path.join(PILOT, 'voices', f'{stimme}.wav'))) / SR
            e.update(sprecher=sprecher, stimme={'datei': f'voices/{stimme}.wav', 'start': round(t + vor, 4), 'dauer': round(d, 3), 'text': TEXT[stimme]})
            dauer = max(plan, vor + d + nach)
        n = round(dauer * FPS)
        if sid in CLIP and os.path.exists(rohclip(sid)):   # Rohclip begrenzt die Länge (die ersten 8 Bilder fallen weg)
            kap = bilder(rohclip(sid)) - 8
            ueber = (vor + e['stimme']['dauer'] - kap / FPS) if stimme else 0
            if n > kap: print(f'  Einstellung {sid}: {n} -> {kap} Bilder (Rohclip)' + (f', STIMME {ueber:.2f} s ZU LANG (einpassen)' if ueber > 0 else ', nur kürzerer Nachlauf'))
            n = min(n, kap)
        dauer = n / FPS
        e['dauer'] = round(dauer, 4); shots.append(e); t += dauer
    m = {'fps': FPS, 'breite': 1080, 'hoehe': 1920, 'dauer': round(t, 4), 'shots': shots}
    json.dump(m, open(os.path.join(HIER, 'manifest_f1.json'), 'w'), ensure_ascii=False, indent=1)
    print(f'manifest_f1: {len(shots)} Einstellungen, {t:.2f} s')
    return m

def einpassen(nach_min=.15, pause_max=.2, tempo_max=1.08):
    """Zeilen, die nicht in ihren Rohclip passen: lange Pausen in der Zeile auf pause_max kürzen, dann höchstens 8 % schneller (Tonhöhe bleibt).
    Ändert pilot/voices/<zeile>.wav (Original bleibt als <zeile>_lang.wav). Danach: manifest."""
    for sid, _, _, stimme, _, vor, nach in SHOTS:
        if not stimme or sid not in CLIP or not os.path.exists(rohclip(sid)): continue
        p = os.path.join(PILOT, 'voices', f'{stimme}.wav'); a = lade(p); d = len(a) / SR
        platz = (bilder(rohclip(sid)) - 8) / FPS - vor - nach_min
        if d <= platz: continue
        if not os.path.exists(p.replace('.wav', '_lang.wav')): os.replace(p, p.replace('.wav', '_lang.wav'))
        a = lade(p.replace('.wav', '_lang.wav'))
        f = int(.02 * SR); e = np.array([np.sqrt((a[i:i + f] ** 2).mean()) for i in range(0, len(a) - f, f)])
        still = e < np.max(e) * 10 ** (-40 / 20); teile, i = [], 0; k = 0
        while k < len(still):   # Pausen in der Zeile (nicht am Rand) kürzen
            if still[k]:
                j = k
                while j < len(still) and still[j]: j += 1
                if k > 0 and j < len(still) and (j - k) * f > pause_max * SR:
                    teile.append(a[i:k * f + int(pause_max * SR / 2)]); i = j * f - int(pause_max * SR / 2)
                k = j
            else: k += 1
        a = np.concatenate(teile + [a[i:]]); d2 = len(a) / SR
        tempo = max(1.0, d2 / platz)
        roh = (np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={min(tempo, tempo_max):.4f}', p],
                       input=roh, check=True)
        print(f'  {stimme} (Einstellung {sid}): {d:.2f} s -> Pausen {d2:.2f} s -> Tempo {min(tempo, tempo_max):.3f} -> {len(lade(p)) / SR:.2f} s '
              f'(Platz {platz:.2f} s){"  ZU LANG: Clip neu rechnen" if tempo > tempo_max else ""}')

def grenzen(m):
    return [round(s['start'] * FPS) for s in m['shots']] + [round(m['dauer'] * FPS)]

# ---------------- Musik (Noten -> echte Instrumentenklänge) ----------------
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'   # FluidR3 GM (MIT), apt-Paket fluid-soundfont-gm; Wiedergabe mit fluidsynth

def midi_schreiben(pfad, noten, programme, tempo_s=.625, tpb=480):
    """Minimaler MIDI-Schreiber (Typ 0). noten: (start_s, dauer_s, kanal, tonhöhe, lautstärke); programme: {kanal: GM-Programm}."""
    ev = [(0, bytes([0xC0 | k, p])) for k, p in programme.items()] + [(0, bytes([0xB0 | k, 7, 100])) for k in programme]
    t = lambda sek: int(round(sek / tempo_s * tpb))
    for st, d, k, n, v in noten:
        ev += [(t(st), bytes([0x90 | k, n, v])), (t(st + d), bytes([0x80 | k, n, 0]))]
    ev.sort(key=lambda e: (e[0], e[1][0] & 0xF0 != 0x80))   # gleiche Zeit: erst Note aus
    def vlq(x):
        out = [x & 0x7F]; x >>= 7
        while x: out.insert(0, (x & 0x7F) | 0x80); x >>= 7
        return bytes(out)
    spur, alt = b'\x00\xff\x51\x03' + int(tempo_s * 1e6).to_bytes(3, 'big'), 0
    for tick, daten in ev: spur += vlq(tick - alt) + daten; alt = tick
    spur += b'\x00\xff\x2f\x00'
    open(pfad, 'wb').write(b'MThd' + (6).to_bytes(4, 'big') + bytes([0, 0, 0, 1]) + tpb.to_bytes(2, 'big')
                          + b'MTrk' + len(spur).to_bytes(4, 'big') + spur)

def musik(m=None):
    """Filmmusik nach den Drehbuch-Hinweisen als Noten, gespielt mit FluidR3 -> R/musik.wav (Stereo)."""
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json'))); S = {s['id']: s['start'] for s in m['shots']}
    ende = m['dauer']; N = []   # (start, dauer, kanal, note, lautstärke)
    STR, BASS, OST, KLAV, PAUK, CELLO, HIT = 0, 1, 2, 3, 4, 5, 6
    prog = {STR: 49, BASS: 38, OST: 48, KLAV: 0, PAUK: 47, CELLO: 42, HIT: 116}   # Streicher 2, Synth-Bass, Streicher, Flügel, Pauke, Cello, Taiko
    takt = 2.5   # 96 BPM, 4/4
    akk = {'Am': (57, 60, 64), 'F': (53, 57, 60), 'Dm': (50, 57, 62), 'E': (52, 56, 59), 'C': (48, 55, 60), 'G': (55, 59, 62)}
    def flaeche(a, b, folge, v=38):
        t, k = a, 0
        while t < b - .3:
            d = min(takt * 2, b - t)
            for n in akk[folge[k % len(folge)]]: N.append((t, d + .4, STR, n, v))
            t += d; k += 1
    # Fassung 2. E1 Kaltstart: tiefer Schlag. E2–E8: Fläche + dunkler Puls (Achtel A1), ab Behr (E3) kräftiger
    for k_, n, v in ((HIT, 36, 110), (KLAV, 21, 100), (KLAV, 33, 95)): N.append((S[1] + .02, 1.6, k_, n, v))
    flaeche(S[2], S[3], ['Am'], 30); flaeche(S[3], S[9], ['Am', 'F', 'Dm', 'E'], 36)
    t = S[2] + .1
    while t < S[13] - .05:
        N.append((t, .22, BASS, 33, 46 if t < S[3] else 56 if t < S[9] else 64)); t += .3125
    for a, b in ((S[3], S[9]), (S[9], S[13])): N.append((a, b - a, CELLO, 45, 40))
    # ab E9 (Protokoll, Deniz' Gerät): Streicher-Ostinato in Sechzehnteln, zum Ident hin lauter; Paukenwirbel davor
    folge, t, k = (57, 60, 64, 62), S[9], 0
    while t < S[13] - .1:
        N.append((t, .14, OST, folge[k % 4] + 12, int(48 + 40 * (t - S[9]) / (S[13] - S[9])))); t += .15625; k += 1
    t = S[13] - 1.2
    while t < S[13] - .02:
        N.append((t, .06, PAUK, 45, int(40 + 70 * (t - S[13] + 1.2) / 1.2))); t += .06
    # E13 Ident: Schlag (Taiko, Pauke, tiefer Flügel-Cluster)
    for k_, n, v in ((HIT, 36, 120), (PAUK, 33, 120), (KLAV, 21, 110), (KLAV, 33, 110), (KLAV, 40, 100)): N.append((S[13], 1.8, k_, n, v))
    # E14 Stadt: Ostinato + Fläche
    t, k = S[14], 0
    while t < S[15] - .1:
        N.append((t, .14, OST, folge[k % 4] + 12, 72)); t += .15625; k += 1
    flaeche(S[14], S[15], ['Am', 'F'], 46)
    # E15–E23 Wohnung: Klavier-Motiv (Familie) über weicher Fläche, Celli schwellen im Streit an
    flaeche(S[15], S[24], ['F', 'C', 'Dm', 'Am'], 30)
    motiv, t, k = (76, 74, 72, 69, 72, 74, 72, 69), S[15] + .2, 0
    while t < S[24] - .8:
        N.append((t, 1.4, KLAV, motiv[k % len(motiv)], 58 if t < S[17] else 36)); t += .75; k += 1
    for a, b, n, v in ((S[17], S[19], 41, 34), (S[19], S[21], 38, 42), (S[21], S[24], 40, 52)): N.append((a, b - a + .3, CELLO, n, v))
    # E24–E25 Stille (nur Herzschlag). E26 Endkarte: tiefer Grundton, ein Klavierton
    N += [(S[26], ende - S[26], CELLO, 33, 38), (S[26], ende - S[26], STR, 57, 26), (S[26] + .3, 3.0, KLAV, 69, 40)]
    mid, wav = f'{R}/musik.mid', f'{R}/musik.wav'
    midi_schreiben(mid, N, prog)
    run('fluidsynth', '-ni', '-g', '0.9', '-R', '1', '-C', '0', '-r', str(SR), '-F', wav, SF2, mid)
    print(f'musik: {len(N)} Noten -> {wav}')

# ---------------- Ton ----------------
def ton(m=None):
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json')))
    D = m['dauer'] + .5; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(5)
    S = {s['id']: s for s in m['shots']}
    dialog = np.zeros(N, np.float32)
    for s in m['shots']:
        if 'stimme' not in s: continue
        a = lade(os.path.join(PILOT, s['stimme']['datei']))
        tel = s['id'] in TELEFON
        if tel:   # durchs Telefon (300–3400 Hz): Kamera ist beim Zuhörer
            F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < 300) | (f > 3400)] = 0; a = np.fft.irfft(F, len(a))
        ziel = 10 ** ((-23 if tel else -20) / 20)      # gleich laute Zeilen (RMS), Spitze höchstens 0,95
        a = a * ziel / (np.sqrt((a ** 2).mean()) + 1e-9); a = a * min(1, .95 / (np.max(np.abs(a)) + 1e-9))
        i = int(s['stimme']['start'] * SR); dialog[i:i + len(a)] += a[:N - i]
    def huelle(n, at=.005, rel=.2):
        e = np.ones(n); na, nr = max(1, int(at * SR)), max(1, int(rel * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
    fx = np.zeros(N)
    stille_ab = S[24]['start']                                   # ab E24 (Nachricht von NULL) nur noch Herzschlag
    if not os.path.exists(f'{R}/musik.wav'): musik(m)
    roh = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/musik.wav', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    mus = np.zeros((2, N)); x = np.frombuffer(roh, np.float32).reshape(-1, 2).T[:, :N]; mus[:, :x.shape[1]] = x
    # Geräusche je Ort
    for s in m['shots']:
        a, b = int(s['start'] * SR), int((s['start'] + s['dauer']) * SR); b = min(b, N)
        if s['szene'] == 'loft':
            fx[a:b] += .05 * np.convolve(rng.normal(0, 1, b - a), np.ones(40) / 40, mode='same') + .012 * np.sin(2 * np.pi * 50 * t[a:b])
        elif s['szene'] == 'office':
            fx[a:b] += .14 * np.convolve(rng.normal(0, 1, b - a), np.ones(120) / 120, mode='same')
        elif s['szene'] in ('wohnung', 'insert') and s['start'] >= S[15]['start']:   # Raumton Wohnung; ab E24 fast still (nie digital still)
            fx[a:b] += (.08 if s['start'] < stille_ab else .025) * np.convolve(rng.normal(0, 1, b - a), np.ones(200) / 200, mode='same')
    def fx_an(sig, at, pegel=1.0):
        i = int(at * SR); sig = sig[:max(0, N - i)]; fx[i:i + len(sig)] += pegel * sig
    # E1 Warnton der Banking-App, E2 Vibration des Handys auf dem Tisch
    for k2, f in enumerate((880, 660, 880)):
        n = int(.11 * SR); fx_an(.22 * np.sin(2 * np.pi * f * np.arange(n) / SR) * huelle(n, .003, .03), S[1]['start'] + .1 + .16 * k2)
    for k2 in range(3):
        n = int(.32 * SR); tt = np.arange(n) / SR
        fx_an(.2 * np.sign(np.sin(2 * np.pi * 150 * tt)) * (.5 + .5 * np.sin(2 * np.pi * 30 * tt)) * huelle(n, .01, .04), S[2]['start'] + .9 + .45 * k2)
    # Mailbox-Piep nach Deniz' Ansage
    n = int(.4 * SR); fx_an(.2 * np.sin(2 * np.pi * 1000 * np.arange(n) / SR) * huelle(n, .005, .02), S[11]['stimme']['start'] + S[11]['stimme']['dauer'] + .12)
    # Klick bei der Markierung (E9), Tür (E15), Schlüssel (E17), Laptop-Ton (E16), Auto (E14), Vibration (E24), Herzschlag (E24)
    n = int(.03 * SR); fx_an(.4 * rng.normal(0, 1, n) * np.linspace(1, 0, n), S[9]['start'] + .6)
    n = int(.5 * SR); tt = np.arange(n) / SR; fx_an(.5 * np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 9) + .1 * rng.normal(0, 1, n) * np.exp(-tt * 14), S[15]['start'] + .05)
    for k2 in range(7):
        n = int(.06 * SR); tt = np.arange(n) / SR; fx_an(.05 * np.sin(2 * np.pi * rng.uniform(3000, 6000) * tt) * np.exp(-tt * 60), S[17]['start'] + .05 + rng.uniform(0, .5))
    n = int(.5 * SR); tt = np.arange(n) / SR; fx_an(.07 * (np.sin(2 * np.pi * 523 * tt) + np.sin(2 * np.pi * 784 * tt)) * np.exp(-tt * 5), S[16]['start'] + .25)
    n = int(1.6 * SR); tt = np.arange(n) / SR
    fx_an(.18 * np.convolve(rng.normal(0, 1, n), np.ones(30) / 30, mode='same') * np.sin(np.pi * tt / 1.6) ** 2, S[14]['start'] + .2)
    for k2 in range(2):
        n = int(.3 * SR); tt = np.arange(n) / SR; fx_an(.08 * np.sin(2 * np.pi * 110 * tt) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 25 * tt))) * huelle(n, .01, .05), S[24]['start'] + .05 + .45 * k2)
    for k2, dt in enumerate((0, .16)):
        n = int(.22 * SR); tt = np.arange(n) / SR; fx_an((.7 if k2 == 0 else .5) * np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 22), S[24]['start'] + 1.0 + dt)
    # Musik unter Dialog absenken (Sidechain)
    env = np.convolve(np.abs(dialog), np.ones(int(.05 * SR)) / int(.05 * SR), mode='same')
    duck = np.convolve(1 - .75 * np.clip(env / .05, 0, 1), np.ones(int(.12 * SR)) / int(.12 * SR), mode='same')
    mix = dialog[None] + (mus * duck + fx * (.6 + .4 * duck)) * .9          # Stereo: Musik breit, Dialog und Geräusche mittig
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * .89
    os.makedirs(OUT, exist_ok=True)
    for name, x in (('f1_dialog', dialog[None]), ('f1_mix', mix)):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', str(len(x)), '-i', '-', os.path.join(OUT, f'{name}.wav')],
                       input=(np.clip(x.T, -1, 1) * 32767).astype(np.int16).tobytes(), check=True)
    print(f'ton: out/f1_mix.wav ({D:.1f} s)')

# ---------------- Untertitel ----------------
def untertitel(m=None):
    sys.path.insert(0, os.path.join(SKILL, 'scripts'))
    from wortuntertitel import KOPF, phrasen
    from faster_whisper import WhisperModel
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json')))
    wm = WhisperModel('small', device='cpu', compute_type='int8'); woerter = []
    for s in m['shots']:
        if 'stimme' not in s: continue
        a = lade(os.path.join(PILOT, s['stimme']['datei']), 16000)
        ws = [(w.start, w.end, w.word.strip()) for g in wm.transcribe(a, language='de', word_timestamps=True)[0] for w in g.words]
        soll = s['stimme']['text'].split()
        if len(ws) == len(soll): ws = [(x, y, w) for (x, y, _), w in zip(ws, soll)]
        else:   # Drehbuchtext bleibt; Zeiten nach Wortlänge über die erkannte Sprechspanne verteilt
            print(f"  Einstellung {s['id']}: {len(ws)} erkannte vs. {len(soll)} Drehbuch-Wörter -> nach Länge verteilt")
            a0, a1 = ws[0][0], ws[-1][1]; g = np.cumsum([0] + [len(w) + 2 for w in soll]); g = a0 + (a1 - a0) * g / g[-1]
            ws = [(g[k], g[k + 1], w) for k, w in enumerate(soll)]
        woerter += [(s['stimme']['start'] + x, s['stimme']['start'] + y, w) for x, y, w in ws]
    # Telefonstimmen kursiv (Untertitel-Konvention): ohne sichtbaren Mund ist so klar, wer spricht
    tel = [(s['stimme']['start'] - .05, s['stimme']['start'] + s['stimme']['dauer'] + .05) for s in m['shots'] if 'stimme' in s and s['id'] in TELEFON]
    sek = lambda z: (lambda h, mi, se: 3600 * int(h) + 60 * int(mi) + float(se))(*z.split(',')[1].split(':'))
    zeilen = [z.replace(',,0,0,0,,', ',,0,0,0,,{\\i1}', 1) if any(a <= sek(z) <= b for a, b in tel) else z for z in phrasen(woerter)]
    open(os.path.join(OUT, 'f1_untertitel.ass'), 'w', encoding='utf-8').write(KOPF + '\n'.join(zeilen) + '\n')
    print(f'untertitel: {len(woerter)} Wörter')

# ---------------- Bilder je Einstellung ----------------
def schreibe(frames, ziel):
    h, w = frames[0].shape[:2]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
                    '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', ziel], input=np.stack(frames).tobytes(), check=True)

def umbau2(datei, n, an=19, summen=(.9, 1.35, 1.8)):
    """E2 aus w02h (480x832 nach angleichen): ab Bild 21 reißt sie die Hand in die Luft, also nur Bilder 0–20, rückwärts
    (das Display wird dabei hell) und auf n gedehnt. Display bis Bild `an` aus, dann in 3 Bildern an; das Handy zittert
    zu den drei Vibrationen im Ton (E2 + 0,9/1,35/1,8 s, je 0,32 s). Gesichtsrand oben links wegretuschiert."""
    import cv2
    c = cv2.VideoCapture(datei); fr = []
    while len(fr) < 21:
        ok, f = c.read()
        if not ok: break
        fr.append(f.astype(np.float32))
    r = fr[::-1]; last = len(r) - 1
    hsv = cv2.cvtColor(r[-1].astype(np.uint8), cv2.COLOR_BGR2HSV)   # Bild 0: Display hell türkis (Laptop grau, Tisch braun)
    m = ((hsv[..., 0] >= 75) & (hsv[..., 0] <= 110) & (hsv[..., 1] > 50) & (hsv[..., 2] > 110)).astype(np.uint8)
    m[:600] = 0; m[760:] = 0; m[:, :160] = 0; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    _, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    schirm = cv2.fillConvexPoly(np.zeros(m.shape, np.float32), cv2.convexHull(cv2.findNonZero((lab == k).astype(np.uint8))), 1)
    handy = cv2.dilate(schirm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))   # mit Rahmen und Kante
    schirm, handy = cv2.GaussianBlur(schirm, (0, 0), 1.2)[..., None], cv2.GaussianBlur(handy, (0, 0), 3)[..., None]
    rand = np.zeros(m.shape, np.uint8); rand[:135, :36] = 255   # Haar reicht oben bis x 28
    rng = np.random.default_rng(2); out = []
    for j in range(n):
        p = j * last / (n - 1); a = int(p); b = min(a + 1, last)
        f = r[a] * (1 - (p - a)) + r[b] * (p - a)
        f = f * (1 - schirm * (1 - min(1, .07 + .93 * max(0, j - an + 1) / 3)))
        if any(s <= j / FPS <= s + .32 for s in summen):   # Vibration: kleiner Versatz plus Bewegungsunschärfe
            dx, dy = rng.uniform(-.5, .5), rng.uniform(-.3, .3)
            g = sum(cv2.warpAffine(f, np.float32([[1, 0, dx + d], [0, 1, dy]]), f.shape[1::-1], flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for d in (-.7, 0, .7)) / 3
            f = f * (1 - handy) + g * handy
        out.append(cv2.inpaint(np.clip(f, 0, 255).astype(np.uint8), rand, 5, cv2.INPAINT_TELEA))
    schreibe(out, datei)
    print(f'umbau2: {len(r)} Bilder rückwärts auf {n}, Display {st[k, cv2.CC_STAT_AREA]} px an ab Bild {an}')

def nasenring_weg(datei, fenster=(335, 385, 235, 290)):
    """E25 (w25): FastWan machte aus dem Schatten am rechten Nasenflügel einen goldenen Nasenring, in jedem Bild, im Schlüsselbild nicht
    (Regie-QC 06.12.2026). Goldene Pixel im Fenster (y0, y1, x0, x1) über alle Bilder sammeln, größter Fleck + 3 px, in jedem Bild übermalen."""
    import cv2
    c = cv2.VideoCapture(datei); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        fr.append(f)
    y0, y1, x0, x1 = fenster
    hsv = np.array([cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2HSV) for f in fr]).astype(int)
    gold = ((hsv[..., 0] >= 10) & (hsv[..., 0] <= 28) & (hsv[..., 1] > 95) & (hsv[..., 2] > 110)).any(0).astype(np.uint8)
    anz, lab, st, _ = cv2.connectedComponentsWithStats(gold)
    if anz < 2: return print('nasenring_weg: kein Gold gefunden')
    m = np.zeros(fr[0].shape[:2], np.uint8)
    m[y0:y1, x0:x1] = cv2.dilate((lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    schreibe([cv2.inpaint(f, m, 5, cv2.INPAINT_TELEA) for f in fr], datei); print('nasenring_weg:', int(m.sum()), 'Pixel übermalt')

def augen_faerben(datei, ziel=(126, 121), weich=None):
    """E20 (w20_v2, F16, 06.12.2026): FastWan malt Selmas Augen verschieden, bildlinks blau-violett, bildrechts braun. In E18 und E22 sind beide
    kühl grau-grün (dunkle Iris-Hälfte gemessen: E18 a* ≈ +1, b* ≈ −10; E22 a* ≈ −5, b* ≈ −4; Bibel: pale grey-green eyes).
    Je Bild YuNet-Augenpunkte; in a*/b* auf `ziel` ziehen (OpenCV-Lab, 128 = neutral: a* −2, b* −7), Helligkeit bleibt: die dunklen Pixel
    (Iris, Pupille) bis 0,13 Augenabstände und alles Bläulich-Violette (b* < −4) bis 0,2 Augenabstände um den Augenpunkt.
    Verworfen: nur Bläuliches entfärben (danach beide Augen warm, also braun); nur die dunklen Pixel (heller Blaufleck blieb).
    weich: der Clip vor dem Hochrechnen. Die Augen (Ellipse 0,34 x 0,2 Augenabstände, weicher Rand) kommen dann aus der reinen Lanczos-Vergrößerung:
    Real-ESRGAN malt aus der rund 10 px großen Iris eckige weiße Formen, Dreiecke und Ringe (w20e_v7, 07.12.2026, F10). Geprüft an Bild 0 und 40:
    animevideov3 gemischt 0,5 (wie in der Pipeline) und general-x4v3 gemischt 0,5 und rein zeigen sie, Lanczos nicht; der Rohclip hat sie nicht."""
    import cv2
    det = cv2.FaceDetectorYN.create(SP + '/models/yunet/face_detection_yunet_2023mar.onnx', '', (1080, 1920), .5)
    c = cv2.VideoCapture(datei); q = cv2.VideoCapture(weich) if weich else None; fr = []; d = None
    while True:
        ok, f = c.read()
        if not ok: break
        _, n = det.detect(f); d = n[np.argmax(n[:, 2] * n[:, 3])] if n is not None else d   # ohne Treffer: Augen vom Bild davor
        ed = np.hypot(*(d[6:8] - d[4:6])); r = max(4, int(.2 * ed)); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; ab = np.hypot(xx, yy)
        if q is not None:   # gleiche Geometrie wie hochrechnen.py (abdecken, mittig zuschneiden)
            k = q.read()[1]; s = max(f.shape[1] / k.shape[1], f.shape[0] / k.shape[0])
            l = cv2.resize(k, (round(k.shape[1] * s), round(k.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
            y0, x0 = (l.shape[0] - f.shape[0]) // 2, (l.shape[1] - f.shape[1]) // 2; l = l[y0:y0 + f.shape[0], x0:x0 + f.shape[1]]
            a = int(.36 * ed) + 1; py, px = np.mgrid[-a:a + 1, -a:a + 1].astype(np.float32); u = (d[6:8] - d[4:6]) / ed
            for ex, ey in (d[4:6], d[6:8]):
                x0, y0 = int(round(ex)) - a, int(round(ey)) - a; vx, vy = px + x0 + a - ex, py + y0 + a - ey   # zum genauen Augenpunkt
                m = np.clip((1 - np.hypot((vx * u[0] + vy * u[1]) / (.34 * ed), (vy * u[0] - vx * u[1]) / (.2 * ed))) / .35, 0, 1)[..., None]
                b = np.s_[y0:y0 + 2 * a + 1, x0:x0 + 2 * a + 1]; f[b] = (f[b] * (1 - m) + l[b] * m + .5).astype(np.uint8)
        iris, blau = np.clip(.13 * ed + .5 - ab, 0, 1), np.clip(r + .5 - ab, 0, 1)   # weiche Ränder
        for ex, ey in (d[4:6], d[6:8]):
            x0, y0 = int(round(ex)) - r, int(round(ey)) - r; w = f[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1]
            lab = cv2.cvtColor(w, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]
            m = np.maximum(iris * np.clip((np.percentile(L, 85) - L) / 30, 0, 1),   # dunkel gegen Lid und Augenweiß
                           blau * np.clip((124 - lab[..., 2]) / 6, 0, 1))[..., None]
            lab[..., 1:] = lab[..., 1:] * (1 - m) + np.float32(ziel) * m
            w[:] = (w * (1 - m) + cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR) * m).astype(np.uint8)   # nur dort ändern
        fr.append(f)
    schreibe(fr, datei); print('augen_faerben:', len(fr), 'Bilder')

# Bild 0 der fertigen Einstellung (1080x1920): Innenkante des Laptop-Rahmens (ol, or, ur, ul) und je Kante (oben, rechts, unten, links) der
# sichtbare Teil, als Anteile von Ecke j nach Ecke j+1. Werte für w20e_v7 (07.12.2026, gemessen und auf sich selbst zurückgeprüft: 0,8 px):
# ur liegt unter dem Bildrand, ul links hinter Yasmins Mantel; unten nur zwischen Mantel und Bildrand, links nur über dem Mantel.
# (w20_v2, 06.12.: Ecken ((393.2, 1123.0), (779.9, 1182.0), (712.9, 1486.8), (316.1, 1398.8)), Teile ((.095, .949), (.092, .879), (.461, .726), (.735, .982)))
E20_ECKEN = ((102.7, 1348.4), (786.7, 1449.5), (641.5, 1985.0), (-15.4, 1837.8))
E20_TEILE = ((.08, .92), (.08, .85), (.48, .72), (.82, .97))

def rahmen_messen(f, ecken, teile, band=60):
    """Innenkante eines hellen Laptop-Rahmens um einen dunklen Schirm, Ecken (ol, or, ur, ul) nahe `ecken`. Je Kante 25 Helligkeitsprofile
    quer zur erwarteten Kante (±band px) im sichtbaren Teil, stärkster Sprung hell -> dunkel nach innen mit Subpixel, Gerade durch die
    Punkte (Huber), Ecken = Schnittpunkte. Eine verdeckte Ecke ergibt sich so aus ihren beiden Kanten."""
    import cv2
    g = cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.2)
    E = np.float32(ecken); s = np.arange(-band, band + 1, dtype=np.float32); L = []
    for j, (t0, t1) in enumerate(teile):
        a, b = E[j], E[(j + 1) % 4]; n = np.float32([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a)
        n *= np.sign(np.dot(E.mean(0) - a, n))   # nach innen
        P = a + np.linspace(t0, t1, 25, dtype=np.float32)[:, None] * (b - a); X = P[:, None] + s[:, None] * n
        d = -np.diff(cv2.remap(g, X[..., 0], X[..., 1], cv2.INTER_LINEAR), axis=1); i = d.argmax(1).astype(np.float32)
        k = np.arange(len(i)); c = np.clip(i.astype(int), 1, d.shape[1] - 2); d0, d1, d2 = d[k, c - 1], d[k, c], d[k, c + 1]
        i += np.where(c == i, .5 * (d0 - d2) / (d0 - 2 * d1 + d2 + 1e-9), 0)   # Subpixel, nicht am Rand des Profils
        L.append(cv2.fitLine(P + (s[0] + i + .5)[:, None] * n, cv2.DIST_HUBER, 0, .01, .01).ravel())
    def schnitt(l1, l2):
        (vx1, vy1, x1, y1), (vx2, vy2, x2, y2) = l1, l2
        t = np.linalg.solve(np.array([[vx1, -vx2], [vy1, -vy2]]), np.array([x2 - x1, y2 - y1]))[0]; return x1 + t * vx1, y1 + t * vy1
    return np.float32([schnitt(L[j - 1], L[j]) for j in range(4)])

def terminal_einsetzen(datei, ecken0=None):
    """E20: FastWan löscht die 1–2 px hohe Terminal-Schrift aus k20, der Bildschirm wird schwarz im hellen Rahmen (06.12.2026).
    ecken0 (ol, or, ur, ul): Innenkante des weißen Rahmens in Bild 0 der fertigen Einstellung (1080x1920), sonst `rahmen_messen` auf Bild 0
    (darf höchstens 40 px von E20_ECKEN abweichen, sonst passt der Clip nicht mehr zu den Suchbereichen).
    Je Bild affine ECC-Ausrichtung auf Bild 0, nur Laptop-Pixel ohne warme (Mantel, Hand), Ecken mitgeführt. Gegenprobe an den drei sichtbaren
    Kanten (w20_v2): im Mittel 0,8 px, höchstens 2,7 px; das Insert ist 1 % größer. Dann terminal_1.png scharf einsetzen (scripts/schirm_einsetzen.py).
    Der Bildschirm leuchtet selbst und dimmt nicht mit der Flurlampe. Verworfen: dunkle Fläche je Bild, lief links in den Mantel und unten
    unter die Scharnierkante."""
    import cv2; sys.path.insert(0, SCR); import schirm_einsetzen as se
    c = cv2.VideoCapture(datei); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        fr.append(f)
    E0 = np.float32(ecken0) if ecken0 is not None else rahmen_messen(fr[0], E20_ECKEN, E20_TEILE)
    assert np.abs(E0 - np.float32(E20_ECKEN)).max() < 40, f'Rahmen nicht gefunden: {np.round(E0, 1).tolist()}'
    x0, y0 = (E0.min(0) - 40).astype(int).clip(0); x1, y1 = np.minimum((E0.max(0) + 40).astype(int), fr[0].shape[1::-1])   # Ecke darf außen liegen
    roi = lambda f, code: cv2.cvtColor(f[y0:y1, x0:x1], code)
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillConvexPoly(m, np.round(E0 - (x0, y0)).astype(np.int32), 1)
    m = cv2.dilate(m, np.ones((31, 31), np.uint8))   # Rahmen mit drin
    warm = np.any([(h[..., 0] < 25) & (h[..., 1] > 45) & (h[..., 2] > 70) for h in (roi(f, cv2.COLOR_BGR2HSV) for f in fr)], 0)
    m[cv2.dilate(warm.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0] = 0
    I = roi(fr[0], cv2.COLOR_BGR2GRAY).astype(np.float32); W = np.eye(2, 3, dtype=np.float32); Q = []
    for f in fr:   # Vorlage = dieses Bild, Eingabe = Bild 0 mit Maske: W bildet dieses Bild auf Bild 0 ab
        r, W = cv2.findTransformECC(roi(f, cv2.COLOR_BGR2GRAY).astype(np.float32), I, W, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-7), m, 5)
        assert r > .9, f'ECC verliert den Laptop (Korrelation {r:.3f})'
        Q.append(cv2.perspectiveTransform(np.float32(E0 - (x0, y0))[None], np.linalg.inv(np.vstack([W, [0, 0, 1]])))[0] + (x0, y0))
    def vorne(f):   # was vor dem Schirm liegt (0..1): Mantel und Hand (warm), weißer Rahmen (alle Kanäle hell), blasser Daumen (Rot, nicht bläulich).
        b, g, r = (f[..., k].astype(np.float32) for k in range(3))   # Schirm, blauer Rand und FastWans türkise Schriftreste (w20e_v7: R bis 100, B > R)
        return cv2.GaussianBlur(np.maximum.reduce([np.clip((r - b - 20) / 30, 0, 1), np.clip((np.minimum(np.minimum(b, g), r) - 110) / 30, 0, 1),
                                                    np.clip((r - 6) / 54, 0, 1) * np.clip((r - b + 10) / 20, 0, 1)]), (0, 0), .7)   # werden ersetzt
    x, y, w, h = se.TERMINAL; t = cv2.imread(INS + 'terminal_1.png')[y:y + h, x:x + w]
    schreibe([se.einsetzen(f, t, q, 1.2, 1.01, vorne(f)) for f, q in zip(fr, Q)], datei)
    print('terminal_einsetzen:', len(fr), 'Bilder, Ecken Bild 0', np.round(E0, 1).tolist(), 'Ecke ol im letzten', np.round(Q[-1][0], 1).tolist())
    return Q   # für die Gegenprobe der Führung

def zeitlupe(datei, n, von, bis):
    """Bilder von..bis (nach angleichen) per optischem Fluss (DIS, vor- und rückwärts) auf n Bilder gedehnt, statt linear zu überblenden.
    E11: in w11 und w11_v1 öffnet Yasmin während der Mailbox-Ansage den Mund; in w11 ab Bild 62 bleibt er zu (03.12.2026)."""
    import cv2
    c = cv2.VideoCapture(datei); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        fr.append(f)
    fr = fr[von:bis + 1]; g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fl = [(dis.calc(g[k], g[k + 1], None), dis.calc(g[k + 1], g[k], None)) for k in range(len(fr) - 1)]
    yy, xx = np.mgrid[0:g[0].shape[0], 0:g[0].shape[1]].astype(np.float32); out = []
    for j in range(n):
        p = j * (len(fr) - 1) / (n - 1); a = min(int(p), len(fr) - 2); t = p - a; fab, fba = fl[a]
        wa = cv2.remap(fr[a], xx - t * fab[..., 0], yy - t * fab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        wb = cv2.remap(fr[a + 1], xx - (1 - t) * fba[..., 0], yy - (1 - t) * fba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out.append(np.clip(wa * (1 - t) + wb * t, 0, 255).astype(np.uint8))
    schreibe(out, datei)
    print(f'zeitlupe: Bilder {von}–{bis} auf {n}')

def standbild_film(bilder, n, ziel, wechsel=None, zoom=(1.0, 1.05), blende=0.0, flackern=None):
    """bilder: Liste PNG; wechsel: [(ab_s, index)] mit 0,15 s Überblendung; blende: Einblenden aus Schwarz (s)."""
    import cv2
    ims = [cv2.resize(cv2.imread(b), (1080, 1920), interpolation=cv2.INTER_AREA).astype(np.float32) for b in bilder]
    out = []
    for i in range(n):
        tt = i / FPS; u = i / max(1, n - 1); z = zoom[0] + (zoom[1] - zoom[0]) * (u * u * (3 - 2 * u))
        img = ims[0]
        if wechsel:
            for ab, k in wechsel:
                a = np.clip((tt - ab) / .15, 0, 1)
                if a > 0: img = img * (1 - a) + ims[k] * a
        if flackern and any(a <= tt < b for a, b in flackern): img = ims[-1]
        M = cv2.getRotationMatrix2D((540, 960), 0, z)
        f = cv2.warpAffine(img, M, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if blende: f = f * min(1, tt / blende)
        out.append(np.clip(f, 0, 255).astype(np.uint8))
    schreibe(out, ziel)

EINBLENDUNG = {2: 'TAG 1 · 05\\:58', 14: '06\\:20'}
AUSSCHNITT = {19: '376:668:104:30',   # crop=B:H:x:y nach angleichen, zurück auf 480x832: in w19 schiebt sich ab Bild 35 links ein zweites Gesicht (Selma ohne Hijab) ins Bild
              18: '440:763:40:34'}    # w18_v1 (und w18_v2): am linken Rand (< 25 px) blitzen ein Gesicht und etwas Blaues auf (Schlitzbild, 06.12.2026)
FARBE = {4: 'k03b', 23: 'k17', 25: 'k17', 20: 'k17'}   # Farbziel statt des eigenen Schlüsselbilds: E4 an E3 angleichen (Sonnenaufgang wie E3 und E7, sonst wirkt E4 wie Mittag)
NUR_FARBE = {23, 25}   # nur Lichtfarbe angleichen (25: gleicher Flur, gleiche Minute wie 23), Helligkeit bleibt: E23 war kalt-grün nach dem warmen Flur in E22 (Regie-QC F12, 06.12.2026), soll aber dunkel bleiben
SPIEGELN = {17, 19}   # Blickachse (Regie-QC F7, 06.12.2026): in E20 steht Yasmin links, Selma rechts, also muss Yasmin nach rechts schauen.
                      # w17 drehte den Kopf nach links, w19 schaute nach links (beide aus k18). Beide gespiegelt: gleiche Richtung, gleicher Raum

def einstellungen(m=None, nur=None):
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json'))); g = grenzen(m)
    I = INS; fehler = []
    for k, s in enumerate(m['shots']):
        sid = s['id']
        if nur and sid not in nur: continue
        n = g[k + 1] - g[k]; ziel = f'{R}/s{sid}.mp4'
        if sid == 1:   # Kaltstart: Bankkarte, langsamer Zoom 1,00 -> 1,05
            run('ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', SP + '/anim2/insert_bank.png', '-vf',
                f"scale=2160:3840,zoompan=z='1+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps={FPS}",
                '-frames:v', str(n), '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', ziel)
        elif sid == 9: standbild_film([I + 'protokoll_0.png', I + 'protokoll_1.png'], n, ziel, wechsel=[(.55, 1)], zoom=(1.0, 1.06))
        elif sid == 16: standbild_film([I + 'terminal_1.png'], n, ziel, zoom=(1.03, 1.0), blende=.35)
        elif sid == 24: standbild_film([I + 'sperr_0.png', I + 'sperr_1.png'], n, ziel, wechsel=[(.3, 1)], zoom=(1.0, 1.04))
        elif sid == 13: standbild_film([I + 'ident_0.png', I + 'ident_1.png'], n, ziel, zoom=(1.0, 1.08), blende=.12,
                                       flackern=[(.18, .26), (.7, .74), (1.35, 1.45)])
        elif sid == 26:
            from urllib.parse import quote
            a = json.load(open(os.path.join(HIER, 'script.json')))['abstimmung']
            url = (os.path.join(SKILL, 'assets/abstimmung-9x16.html') + f"?modus=frage&frage={quote(a['frage'])}&a={quote(a['a'])}&b={quote(a['b'])}&teil=1")
            roh = f'{R}/s29_roh.mp4'
            run('node', os.path.join(SKILL, 'scripts/export-mp4.cjs'), url, roh, str(FPS))
            run('ffmpeg', '-v', 'error', '-y', '-i', roh, '-vf', f'tpad=stop_mode=clone:stop_duration=10,trim=end_frame={n},setpts=PTS-STARTPTS',
                '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-an', ziel)
        else:
            e, key = CLIP[sid]; roh = rohclip(sid)
            if not os.path.exists(roh): print('fehlt', roh); fehler.append(sid); continue
            klein = f'{R}/{e}_k.mp4'
            run(PY, '-I', SCR + '/angleichen.py', roh, klein, '8', '--ref', kbild(FARBE.get(sid, key)), '--n', str(n), '--klein',
                *(['--nur-farbe'] if sid in NUR_FARBE else []))
            if sid == 2: umbau2(klein, n)
            if sid == 11: zeitlupe(klein, n, 62, 88)
            if sid == 25: nasenring_weg(klein)
            vf = ([f'crop={AUSSCHNITT[sid]}'] if sid in AUSSCHNITT else []) + (['hflip'] if sid in SPIEGELN else [])
            if vf:   # vor kamera.py, damit Tiefe und Drift auf dem fertigen Bildausschnitt rechnen
                tmp = klein.replace('.mp4', '_a.mp4')
                run('ffmpeg', '-v', 'error', '-y', '-i', klein, '-vf', ','.join(vf + ['scale=480:832:flags=lanczos']), '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', tmp)
                os.replace(tmp, klein)
            if sid in KAMERA:   # Kamerabewegung mit Parallaxe und Leben im Hintergrund (FastWan bewegt bei Gesichtern beides nicht)
                kam = f'{R}/{e}_kam.mp4'
                run(PY, '-I', SCR + '/kamera.py', klein, kam, '--seed', str(sid),
                    *[x for k, v in KAMERA[sid].items() for x in ((f'--{k}',) if v is True else (f'--{k}', str(v)))])
                klein = kam
            run(PY, '-I', SCR + '/hochrechnen.py', klein, ziel, '--mischen', '.5')   # Real-ESRGAN x4, halb mit Lanczos gemischt (Haut sonst wachsartig)
            if sid == 20: augen_faerben(ziel, weich=klein); terminal_einsetzen(ziel)   # nach dem Hochrechnen: Schrift bleibt scharf, Augen in Endgröße
            if sid in EINBLENDUNG:   # Zeiteinblendung oben links
                tmp = ziel.replace('.mp4', '_t.mp4')
                run('ffmpeg', '-v', 'error', '-y', '-i', ziel, '-vf', f"drawtext=fontfile={FONT}:text='{EINBLENDUNG[sid]}':fontsize=46:fontcolor=0xF2F5FF:x=72:y=250:"
                    "alpha='min(1,max(0,(t-0.2)/0.3))':shadowcolor=0x000000@0.6:shadowx=0:shadowy=2", '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', tmp)
                os.replace(tmp, ziel)
        print(f'Einstellung {sid}: {n} Bilder', flush=True)
    if fehler: raise SystemExit(f'Rohclips fehlen für Einstellung {fehler}')

def clips(ids, m=None, seed0=1000):   # ids: Einstellung oder "Einstellung:Versuch" (neuer Seed für Neuberechnung)
    """Auftrag für video.py: je Einstellung Bilder = Länge + 8 (Anfang wird verworfen) + 4 Reserve, aufgerundet auf 4k+1."""
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json'))); g = grenzen(m); ix = {s['id']: k for k, s in enumerate(m['shots'])}
    jobs = []
    for x in ids:
        sid, v = (int(y) for y in (str(x) + ':0').split(':')[:2])
        e, key = CLIP[sid]; n = g[ix[sid] + 1] - g[ix[sid]] + 8 + 4; n = n + (-(n - 1)) % 4   # +4 Reserve (Stimmen stehen vor den Clips fest)
        jobs.append({'bild': kbild(key), 'prompt': BEWEGUNG[sid], 'out': f'{R}/clips/{e}.mp4', 'w': 480, 'h': 832, 'frames': n, 'seed': seed0 + sid + 100 * v})
    return jobs

def vorschau():
    """Rohschnitt der ganzen Folge in 480x832 mit Ton und Untertiteln; fehlende Clips als Platzhalter."""
    m = json.load(open(os.path.join(HIER, 'manifest_f1.json'))); g = grenzen(m); teile = []
    for k, s in enumerate(m['shots']):
        sid, n = s['id'], g[k + 1] - g[k]; ziel = f'{R}/v{sid}.mp4'
        if sid in CLIP and os.path.exists(rohclip(sid)):
            run(PY, '-I', SCR + '/angleichen.py', rohclip(sid), ziel, '8', '--ref', kbild(CLIP[sid][1]), '--n', str(n), '--klein')
        elif os.path.exists(f'{R}/s{sid}.mp4'):
            run('ffmpeg', '-v', 'error', '-y', '-i', f'{R}/s{sid}.mp4', '-vf', f'scale=480:832,tpad=stop_mode=clone:stop_duration=5,trim=end_frame={n}',
                '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-an', ziel)
        else:
            run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x0b0f14:s=480x832:r={FPS}', '-frames:v', str(n), '-vf',
                f"drawtext=fontfile={FONT}:text='Einstellung {sid}  · in Arbeit':fontsize=26:fontcolor=0x9fb3ba:x=(w-tw)/2:y=(h-th)/2",
                '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', ziel)
        teile.append(ziel)
    liste = f'{R}/vliste.txt'; open(liste, 'w').write(''.join(f"file '{t}'\n" for t in teile))
    video = f'{R}/vorschau_video.mp4'
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), video)
    ziel = os.path.join(OUT, 'f1_vorschau.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-i', video, '-i', os.path.join(OUT, 'f1_mix.wav'),
        '-vf', f"subtitles={os.path.join(OUT, 'f1_untertitel.ass')}:fontsdir={os.path.join(SKILL, 'assets/fonts')}",
        '-af', 'loudnorm=I=-14:TP=-2:LRA=11', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
        '-ar', '44100', '-movflags', '+faststart', '-shortest', ziel)
    print('Vorschau:', ziel)

# ---------------- Schnitt ----------------
def ende(m=None, bis=None):   # bis: nur bis zu dieser Einstellung (eine Szene vorab), Bild und Ton am Schluss kurz ausgeblendet
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json')))
    shots = [s for s in m['shots'] if not bis or s['id'] <= bis]
    teile = [f'{R}/s{s["id"]}.mp4' for s in shots]
    fehlt = [t for t in teile if not os.path.exists(t)]
    if fehlt: raise SystemExit(f'fehlen: {fehlt}')
    liste = f'{R}/liste.txt'; open(liste, 'w').write(''.join(f"file '{t}'\n" for t in teile))
    video = os.path.join(OUT, f'f1_video{f"_bis{bis}" if bis else ""}.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), video)
    mix, blende = os.path.join(OUT, 'f1_mix.wav'), ''
    if bis:
        T = grenzen(m)[len(shots)] / FPS; kurz = f'{R}/mix_bis{bis}.wav'; blende = f',fade=t=out:st={T - .5:.3f}:d=0.5'
        run('ffmpeg', '-v', 'error', '-y', '-i', mix, '-t', f'{T:.3f}', '-af', f'afade=t=out:st={T - .6:.3f}:d=0.6', kurz); mix = kurz
    # TP -2,3: die AAC-Kodierung hebt Spitzen um ~0,6–0,7 dB (mit -1,5 maß die fertige Folge -0,8 dBTP, 03.12.; mit -2 noch -1,4 dBTP, 06.12.2026)
    mess = subprocess.run(['ffmpeg', '-hide_banner', '-i', mix, '-af', 'loudnorm=I=-14:TP=-2.3:LRA=11:print_format=json', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    j = json.loads(mess[mess.rindex('{'):mess.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-2.3:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run('ffmpeg', '-v', 'error', '-y', '-i', video, '-i', mix, '-vf', f"subtitles={os.path.join(OUT, 'f1_untertitel.ass')}:fontsdir={os.path.join(SKILL, 'assets/fonts')}{blende}",
        '-af', ln, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart',
        '-shortest', os.path.join(OUT, f'f1_bis{bis}.mp4' if bis else 'folge_f1.mp4'))
    print('fertig:', f'out/f1_bis{bis}.mp4' if bis else 'out/folge_f1.mp4')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['manifest']: manifest()
    elif a[:1] == ['bilder']:   # bilder <auftrag.json> [schlüssel …]
        os.makedirs(R, exist_ok=True); keys = a[2:] or list(BILD)
        jobs = [{'prompt': BILD[k][1], 'out': f'{R}/{k}.png', 'w': 768, 'h': 1344, 'seed': 400 + int(''.join(c for c in k if c.isdigit())),
                 **({'refs': [ANKER.get(BILD[k][0]) or kbild(BILD[k][0])] +[kbild(r) for r in (BILD[k][2] if len(BILD[k]) > 2 else [])]} if BILD[k][0] else {})} for k in keys]
        json.dump(jobs, open(a[1], 'w'), ensure_ascii=False, indent=1); print(a[1], len(jobs), 'Bilder')
    elif a[:1] == ['einpassen']: einpassen()
    elif a[:1] == ['musik']: musik()
    elif a[:1] == ['ton']: ton()
    elif a[:1] == ['untertitel']: untertitel()
    elif a[:1] == ['einstellungen']: einstellungen(nur=[int(x) for x in a[1:]] or None)
    elif a[:1] == ['clips']:   # clips <auftrag.json> id … : schreibt Auftrag, Prompts aller Einstellungen werden mitkodiert
        os.makedirs(R + '/clips', exist_ok=True)
        json.dump({'jobs': clips(a[2:]), 'prompts': list(BEWEGUNG.values())}, open(a[1], 'w'), ensure_ascii=False, indent=1)
        print(a[1])
    elif a[:1] == ['vorschau']: vorschau()
    elif a[:1] == ['ende']: ende(bis=int(a[1]) if a[1:] else None)   # ende [bis_einstellung]
    else: print(__doc__)
