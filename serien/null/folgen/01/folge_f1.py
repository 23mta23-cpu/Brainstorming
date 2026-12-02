"""Folge 1 komplett (Einstellungen 1–29), echtes Video, 24 fps. Löst pilot/schnitt_echt.py ab (gleiche Clips 1–9).

  python3 folge_f1.py manifest     # Zeitplan 1–29 nach den Stimmen in pilot/voices; prüft, ob jede Zeile in ihren Rohclip passt
  python3 folge_f1.py einpassen    # zu lange Zeilen: Pausen kürzen, höchstens 8 % schneller (vor manifest)
  python3 folge_f1.py musik        # Filmmusik als Noten, gespielt mit FluidR3 (MIT) -> SP/f1rest/musik.wav
  python3 folge_f1.py ton          # Dialog + Musik (musik.wav) + Geräusche, Stereo -> out/f1_mix.wav
  python3 folge_f1.py untertitel   # Wortuntertitel aller Zeilen -> out/f1_untertitel.ass
  python3 folge_f1.py einstellungen [ids]   # alle Einstellungen (Farbe, Lippen, Einblendungen) nach SP/f1rest/s<id>.mp4
  python3 folge_f1.py ende         # Schnitt aller 29 Einstellungen, Ton, Untertitel, Lautheit -> out/folge_f1.mp4
Arbeitsordner (Schlüsselbilder, Clips, Stimm-Versuche) liegt außerhalb des Repos: SP.
"""
import json, math, os, subprocess, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.join(HIER, 'pilot')
SKILL = os.path.normpath(os.path.join(HIER, '../../../../.claude/skills/halal-serie'))
SP = os.environ.get('SP', '/tmp/claude-0/-home-user-Brainstorming/9564b1e8-effd-5be8-84ce-dedd2dc0aea2/scratchpad')
R = SP + '/f1rest'
PY = SP + '/fluxenv/bin/python'
SCR = os.path.join(SKILL, 'scripts')   # angleichen.py, lipsync.py (Modellpfade relativ zu SP)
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
# (id, Szene, Sprecher, Stimme, geplante Dauer, Vorlauf, Nachlauf) – aus script.json, 1–9 wie pilot/bauen.py
SHOTS = [(1, 'loft', 'yasmin', 'y1', 2.5, .7, .5), (2, 'insert', None, None, 2.0, 0, 0), (3, 'loft', None, None, 1.5, 0, 0),
         (4, 'office', 'behr', 'b1', 4.0, .3, .4), (5, 'loft', 'yasmin', 'y2', 3.2, .2, .35), (6, 'office', 'behr', 'b2', 3.4, .2, .35),
         (7, 'office', 'behr', 'b3', 3.6, .15, .35), (8, 'loft', 'yasmin', 'y3', 2.2, .2, .45), (9, 'office', 'behr', 'b4', 3.0, .2, .9),
        (10, 'loft', 'deniz', 'd1', 3.8, .3, .4), (11, 'loft', 'yasmin', 'y4', 2.2, .2, .35), (12, 'insert', None, None, 2.0, 0, 0),
        (13, 'loft', 'yasmin', 'y5', 1.1, .45, .2), (14, 'ident', None, None, 2.0, 0, 0), (15, 'stadt', None, None, 2.0, 0, 0),
        (16, 'wohnung', None, None, 2.0, 0, 0), (17, 'wohnung', None, None, 2.0, 0, 0), (18, 'insert', None, None, 1.5, 0, 0),
        (19, 'wohnung', 'selma', 's1', 2.8, .3, .35), (20, 'wohnung', 'yasmin', 'y6', 2.8, .2, .35), (21, 'wohnung', 'selma', 's2', 3.6, .2, .35),
        (22, 'wohnung', 'yasmin', 'y7', 3.6, .2, .35), (23, 'wohnung', 'selma', 's3', 2.6, .3, .45), (24, 'wohnung', 'yasmin', 'y8', 2.2, .2, .45),
        (25, 'wohnung', 'selma', 's4', 3.2, .2, .45), (26, 'wohnung', None, None, 1.2, 0, 0), (27, 'insert', None, None, 2.0, 0, 0),
        (28, 'wohnung', None, None, 1.6, 0, 0), (29, 'ende', None, None, 4.6, 0, 0)]
# Videoclip, Schlüsselbild, Lippen: True = zur Stimme, 'still' = Mund geschlossen (Zuhören; Modell bewegt sonst die Lippen), False = nichts
# 1–9: Rohclips des Piloten (SP/szene, e1c ohne Laptop-Logo, b-Versionen = Neuberechnungen), Schlüsselbilder SP/anim2
CLIP = {1: ('e1c', 'k1', True), 3: ('e3b', 'k3', False), 4: ('e4', 'k4', False), 5: ('e5', 'k5', True), 6: ('e6', 'k6', True),
        7: ('e7b', 'k7', True), 8: ('e8', 'k5', True), 9: ('e9b', 'k6', True),
        10: ('e10', 'k10', 'still'), 11: ('e11', 'k5', True), 13: ('e13', 'k13', True), 15: ('e15', 'k15', False), 16: ('e16', 'k16', False),
        19: ('e19', 'k19', True), 20: ('e20', 'k20', True), 21: ('e21', 'k21', True), 22: ('e22', 'k22', 'still'), 23: ('e23', 'k21', True),
        24: ('e24', 'k20', True), 25: ('e25', 'k25', False), 26: ('e26', 'k26', False), 28: ('e28', 'k28', 'still')}

# Bewegungs-Prompts für FastWan (wie im Piloten: Figur beschreiben, Handlung, Kamera, Stil). Lippen-Einstellungen: Figur spricht.
YAS = 'A woman with dark hair in a low bun, small gold stud earrings, camel wool coat over a cream turtleneck'
SEL = 'A woman in her early fifties wearing a black hijab that covers her hair, neck and chest and a long dark-green wool coat over a high-necked long-sleeved navy top'
STIL = ('Cinematic stylized 3D animation with realistic proportions, natural subtle facial expressions, realistic body movement, '
        'steady consistent lighting. Modest clothing, long sleeves.')
BEWEGUNG = {
    10: f'{YAS} walks slowly along the large glass wall of a dark loft office before dawn, holding one phone to her right ear with her right hand. '
        'She listens with her mouth closed, impatient and worried, then stops and briefly closes her eyes. She keeps holding the phone to her ear the whole time. '
        f'Outside the glass, city lights twinkle and cars move far below. The camera tracks slowly alongside her. {STIL} No text, no logos.',
    11: f'{YAS} holds a phone to her ear with her right hand in a dark loft office before dawn. Worried, she speaks one short urgent sentence into the phone, '
        'then presses her lips together. She keeps holding the phone to her ear the whole time. City lights bokeh behind her. Static camera, very slow push-in. '
        f'{STIL} No text, no logos.',
    13: f'Extreme close-up of {YAS[0].lower() + YAS[1:]} in a dark loft office before dawn, lit by the soft cool glow of a laptop screen in front of her. '
        'In shock, the colour drains from her face; her lips part and she whispers a single word, then she freezes and stares. Very slow push-in. '
        f'{STIL} No text.',
    15: 'Aerial view at dawn: a single dark car drives fast across a bridge over the river Main in Frankfurt with its headlights on; mist drifts over the water, '
        'the skyline glows under a pale pink sunrise sky. The camera slowly follows the car. Cinematic stylized 3D animation, realistic lighting. '
        'No readable signs, no text, no logos.',
    16: f'{YAS} bursts through the open door into a student room and stops abruptly, breathless, one hand on the door frame, her eyes searching the empty '
        'unmade bed. Plain light walls without posters, a desk with an open laptop with a dark screen. Cool early-morning daylight and a warm ceiling light. '
        f'Handheld camera with a slight shake. {STIL} No posters, no text, no logos.',
    19: f'{SEL} stands in the doorway of a student room, keys in her hand, just back from a night shift. She notices someone in the room, '
        'pauses, and calmly asks one short question. Warm hallway light behind her, cool daylight in the room. Static camera. '
        f'{STIL} No text.',
    20: f'Close-up of {YAS[0].lower() + YAS[1:]} in a student room in the early morning. Afraid for her brother, she looks toward the doorway and asks one short, '
        'urgent question, her voice tense. Cool daylight from the window, warm light from the hallway. Static camera, very slow push-in. '
        f'{STIL} No text.',
    21: f'Close-up of {SEL[0].lower() + SEL[1:]} in a doorway in the early morning. Perfectly calm, too calm, she answers in three short sentences, '
        'holding eye contact and barely moving. Warm hallway light behind her, cool daylight on her face. Static camera. '
        f'{STIL} No text.',
    22: 'Over-the-shoulder shot: a young woman with a low bun and a camel coat, seen from behind and out of focus, holds an open laptop and turns its screen '
        f'toward {SEL[0].lower() + SEL[1:]}, who stands in a doorway. The older woman looks at the screen, composed, her lips closed, and blinks once. Static camera. '
        f'{STIL} No text, no logos.',
    23: f'Close-up of {SEL[0].lower() + SEL[1:]} in a doorway in the early morning. She holds the gaze and says one short, cold sentence, then slowly turns her head '
        f'toward the hallway. Warm hallway light behind her. Static camera. {STIL} No text.',
    24: f'Close-up of {YAS[0].lower() + YAS[1:]} in a student room in the early morning. Hurt, her voice breaks slightly as she says one short sentence; '
        'her eyes glisten, no tears fall. Cool daylight from the window, warm hallway light. Static camera, very slow push-in. '
        f'{STIL} No text.',
    25: f'{SEL} is seen from behind as she walks slowly away down a narrow apartment hallway without turning around; her black hijab is visible '
        f'from behind. Dim early-morning light, a door at the end of the hallway. Static camera. {STIL} No text.',
    26: 'Close-up of a woman\'s hand in the pocket of a long dark-green wool coat; a phone screen lights up through the fabric of the pocket with a soft glow '
        'and vibrates twice. Dim apartment hallway, cool early-morning light. Static camera. Cinematic stylized 3D animation, realistic lighting. '
        'No text, no logos.',
    28: f'Extreme close-up of {SEL[0].lower() + SEL[1:]} in a dim hallway in the early morning. Fear and guilt in her face, she slowly closes her eyes, '
        f'her lips closed. Very slow push-in. {STIL} No text.',
}

def kbild(k):
    return f'{SP}/anim2/{k}.png' if k in ('k1', 'k3', 'k4', 'k5', 'k6', 'k7') else f'{R}/{k}.png'

def rohclip(sid):
    return f'{SP}/szene/{CLIP[sid][0]}.mp4' if sid < 10 else f'{R}/clips/{CLIP[sid][0]}.mp4'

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
    """Filmmusik nach den Drehbuch-Hinweisen als Noten, gespielt mit FluidR3 -> SP/f1rest/musik.wav (Stereo)."""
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
    # 1–9: Fläche + dunkler Puls (Achtel A1), ab Behr (E4) etwas kräftiger
    flaeche(0, S[4], ['Am'], 30); flaeche(S[4], S[10], ['Am', 'F', 'Dm', 'E'], 36)
    t = .4
    while t < S[14] - .05:
        N.append((t, .22, BASS, 33, 46 if t < S[4] else 56 if t < S[11] else 64)); t += .3125
    for a, b in ((S[4], S[10]), (S[10], S[14])): N.append((a, b - a, CELLO, 45, 40))
    # ab E11: Streicher-Ostinato in Sechzehnteln, zum Ident hin lauter; Paukenwirbel davor
    folge, t, k = (57, 60, 64, 62), S[11], 0
    while t < S[14] - .1:
        N.append((t, .14, OST, folge[k % 4] + 12, int(48 + 40 * (t - S[11]) / (S[14] - S[11])))); t += .15625; k += 1
    t = S[14] - 1.2
    while t < S[14] - .02:
        N.append((t, .06, PAUK, 45, int(40 + 70 * (t - S[14] + 1.2) / 1.2))); t += .06
    # E14 Ident: Schlag (Taiko, Pauke, tiefer Flügel-Cluster)
    for k_, n, v in ((HIT, 36, 120), (PAUK, 33, 120), (KLAV, 21, 110), (KLAV, 33, 110), (KLAV, 40, 100)): N.append((S[14], 1.8, k_, n, v))
    # E15 Stadt: Ostinato leiser + Fläche
    t, k = S[15], 0
    while t < S[16] - .1:
        N.append((t, .14, OST, folge[k % 4] + 12, 72)); t += .15625; k += 1
    flaeche(S[15], S[16], ['Am', 'F'], 46)
    # E16–E25 Wohnung: Klavier-Motiv (Familie) über weicher Fläche, Celli schwellen im Streit an
    flaeche(S[16], S[26], ['F', 'C', 'Dm', 'Am'], 30)
    motiv, t, k = (76, 74, 72, 69, 72, 74, 72, 69), S[16] + .2, 0
    while t < S[26] - .8:
        N.append((t, 1.4, KLAV, motiv[k % len(motiv)], 58 if t < S[19] else 36)); t += .75; k += 1
    for a, b, n, v in ((S[19], S[21], 41, 34), (S[21], S[23], 38, 42), (S[23], S[26], 40, 52)): N.append((a, b - a + .3, CELLO, n, v))
    # E26–E28 Stille. E29 Endkarte: tiefer Grundton, ein Klavierton
    N += [(S[29], ende - S[29], CELLO, 33, 38), (S[29], ende - S[29], STR, 57, 26), (S[29] + .3, 3.0, KLAV, 69, 40)]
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
        if s.get('sprecher') == 'deniz':   # Mailbox: wie Telefon (300–3400 Hz)
            F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); F[(f < 300) | (f > 3400)] = 0; a = np.fft.irfft(F, len(a))
        ziel = 10 ** ((-23 if s.get('sprecher') == 'deniz' else -20) / 20)      # gleich laute Zeilen (RMS), Spitze höchstens 0,95
        a = a * ziel / (np.sqrt((a ** 2).mean()) + 1e-9); a = a * min(1, .95 / (np.max(np.abs(a)) + 1e-9))
        i = int(s['stimme']['start'] * SR); dialog[i:i + len(a)] += a[:N - i]
    def huelle(n, at=.005, rel=.2):
        e = np.ones(n); na, nr = max(1, int(at * SR)), max(1, int(rel * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
    fx = np.zeros(N)
    stille_ab = S[26]['start']                                   # ab E26 nur noch Herzschlag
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
        elif s['szene'] == 'wohnung':   # Raumton; ab E26 fast nur noch Stille (aber nie digital still)
            fx[a:b] += (.08 if s['start'] < stille_ab else .025) * np.convolve(rng.normal(0, 1, b - a), np.ones(200) / 200, mode='same')
    def fx_an(sig, at, pegel=1.0):
        i = int(at * SR); sig = sig[:max(0, N - i)]; fx[i:i + len(sig)] += pegel * sig
    # Pilot-Geräusche 1–9: Warnton (E2), Vibration (E3)
    for k2, f in enumerate((880, 660, 880)):
        n = int(.11 * SR); fx_an(.22 * np.sin(2 * np.pi * f * np.arange(n) / SR) * huelle(n, .003, .03), S[2]['start'] + .1 + .16 * k2)
    for k2 in range(3):
        n = int(.32 * SR); tt = np.arange(n) / SR
        fx_an(.2 * np.sign(np.sin(2 * np.pi * 150 * tt)) * (.5 + .5 * np.sin(2 * np.pi * 30 * tt)) * huelle(n, .01, .04), S[3]['start'] + .05 + .45 * k2)
    # Mailbox-Piep nach Deniz' Ansage
    n = int(.4 * SR); fx_an(.2 * np.sin(2 * np.pi * 1000 * np.arange(n) / SR) * huelle(n, .005, .02), S[10]['stimme']['start'] + S[10]['stimme']['dauer'] + .12)
    # Klick bei der Markierung (E12), Tür (E16), Schlüssel (E19), Laptop-Ton (E18), Auto (E15), Vibration in der Tasche (E26), Herzschlag (E27)
    n = int(.03 * SR); fx_an(.4 * rng.normal(0, 1, n) * np.linspace(1, 0, n), S[12]['start'] + .6)
    n = int(.5 * SR); tt = np.arange(n) / SR; fx_an(.5 * np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 9) + .1 * rng.normal(0, 1, n) * np.exp(-tt * 14), S[16]['start'] + .05)
    for k2 in range(7):
        n = int(.06 * SR); tt = np.arange(n) / SR; fx_an(.05 * np.sin(2 * np.pi * rng.uniform(3000, 6000) * tt) * np.exp(-tt * 60), S[19]['start'] + .05 + rng.uniform(0, .5))
    n = int(.5 * SR); tt = np.arange(n) / SR; fx_an(.07 * (np.sin(2 * np.pi * 523 * tt) + np.sin(2 * np.pi * 784 * tt)) * np.exp(-tt * 5), S[18]['start'] + .25)
    n = int(1.6 * SR); tt = np.arange(n) / SR
    fx_an(.18 * np.convolve(rng.normal(0, 1, n), np.ones(30) / 30, mode='same') * np.sin(np.pi * tt / 1.6) ** 2, S[15]['start'] + .2)
    for k2 in range(2):
        n = int(.3 * SR); tt = np.arange(n) / SR; fx_an(.08 * np.sin(2 * np.pi * 110 * tt) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 25 * tt))) * huelle(n, .01, .05), S[26]['start'] + .15 + .45 * k2)
    for k2, dt in enumerate((0, .16)):
        n = int(.22 * SR); tt = np.arange(n) / SR; fx_an((.7 if k2 == 0 else .5) * np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 22), S[27]['start'] + .45 + dt)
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
    open(os.path.join(OUT, 'f1_untertitel.ass'), 'w', encoding='utf-8').write(
        KOPF + '\n'.join(phrasen(woerter)) + '\n')
    print(f'untertitel: {len(woerter)} Wörter')

# ---------------- Bilder je Einstellung ----------------
def schreibe(frames, ziel):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
                    '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', ziel], input=np.stack(frames).tobytes(), check=True)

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

EINBLENDUNG = {1: 'TAG 1 · 05\\:58', 15: '06\\:20'}

def lippen_versatz(clip, wav, versatz):
    """Wie viele Bilder der Mund der Stimme hinterherläuft (Kreuzkorrelation dunkler Mundinnenraum gegen Lautstärke).
    Gemessen F1 02.12.2026: MuseTalk lag je nach Einstellung 0–7 Bilder zu spät. 0, wenn die Messung unsicher ist."""
    import cv2
    det = cv2.FaceDetectorYN.create(SP + '/models/yunet/face_detection_yunet_2023mar.onnx', '', (480, 832), 0.5)
    c = cv2.VideoCapture(clip); d = []
    while True:
        ok, f = c.read()
        if not ok: break
        _, fa = det.detect(f)
        if fa is None: d.append(np.nan); continue
        q = fa[np.argmax(fa[:, 2] * fa[:, 3])]; (rx, ry), (lx, ly), w = q[10:12], q[12:14], q[2]
        yc, hh = int((ry + ly) / 2), int(.10 * w); x0, x1 = int(min(rx, lx) + .15 * abs(rx - lx)), int(max(rx, lx) - .15 * abs(rx - lx))
        reg = cv2.cvtColor(f[max(0, yc - hh // 2):yc + hh, max(0, x0):x1], cv2.COLOR_BGR2GRAY)
        d.append(-np.percentile(reg, 20) if reg.size else np.nan)
    d = np.array(d); n = len(d)
    if np.isnan(d).mean() > .2: return 0
    a = lade(wav, 16000); ton = np.zeros(int(n / FPS * 16000) + 16000, np.float32); o = int(versatz * 16000)
    if o < 0: a, o = a[-o:], 0
    ton[o:o + len(a)] = a[:len(ton) - o]
    rms = np.array([np.sqrt((ton[int(i * 16000 / FPS):int((i + 1) * 16000 / FPS)] ** 2).mean()) for i in range(n)])
    x = np.where(np.isnan(d), np.nanmean(d), d); x = (x - x.mean()) / (x.std() + 1e-9); y = (rms - rms.mean()) / (rms.std() + 1e-9)
    kor = {L: float(np.mean(x[max(0, L):n + min(0, L)] * y[max(0, -L):n - max(0, L)])) for L in range(-3, 10)}
    L = max(kor, key=kor.get)
    return L if 3 <= L <= 8 and kor[L] >= .3 and kor[L] - kor[0] >= .15 else 0

def einstellungen(m=None, nur=None):
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json'))); g = grenzen(m)
    I = R + '/inserts/'
    for k, s in enumerate(m['shots']):
        sid = s['id']
        if nur and sid not in nur: continue
        n = g[k + 1] - g[k]; ziel = f'{R}/s{sid}.mp4'
        if sid == 2:   # Bankkarte (Pilot): langsamer Zoom 1,00 -> 1,05
            run('ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', SP + '/anim2/insert_bank.png', '-vf',
                f"scale=2160:3840,zoompan=z='1+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps={FPS}",
                '-frames:v', str(n), '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', ziel)
        elif sid == 12: standbild_film([I + 'protokoll_0.png', I + 'protokoll_1.png'], n, ziel, wechsel=[(.55, 1)], zoom=(1.0, 1.06))
        elif sid == 18: standbild_film([I + 'terminal_1.png'], n, ziel, zoom=(1.03, 1.0), blende=.35)
        elif sid == 27: standbild_film([I + 'sperr_0.png', I + 'sperr_1.png'], n, ziel, wechsel=[(.3, 1)], zoom=(1.0, 1.04))
        elif sid == 14: standbild_film([I + 'ident_0.png', I + 'ident_1.png'], n, ziel, zoom=(1.0, 1.08), blende=.12,
                                       flackern=[(.18, .26), (.7, .74), (1.35, 1.45)])
        elif sid == 17: standbild_film([R + '/k17.png'], n, ziel, zoom=(1.0, 1.1))
        elif sid == 29:
            from urllib.parse import quote
            a = json.load(open(os.path.join(HIER, 'script.json')))['abstimmung']
            url = (os.path.join(SKILL, 'assets/abstimmung-9x16.html') + f"?modus=frage&frage={quote(a['frage'])}&a={quote(a['a'])}&b={quote(a['b'])}&teil=1")
            roh = f'{R}/s29_roh.mp4'
            run('node', os.path.join(SKILL, 'scripts/export-mp4.cjs'), url, roh, str(FPS))
            run('ffmpeg', '-v', 'error', '-y', '-i', roh, '-vf', f'tpad=stop_mode=clone:stop_duration=10,trim=end_frame={n},setpts=PTS-STARTPTS',
                '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-an', ziel)
        else:
            e, key, lippen = CLIP[sid]; roh = rohclip(sid)
            if not os.path.exists(roh): print('fehlt', roh); continue
            klein = f'{R}/{e}_k.mp4'
            run(PY, '-I', SCR + '/angleichen.py', roh, klein, '8', '--ref', kbild(key), '--n', str(n), '--klein')
            quelle = klein
            if lippen == 'still' or (lippen and 'stimme' in s):
                ls = f'{R}/{e}_ls.mp4'
                if lippen == 'still':
                    wav, versatz = f'{R}/stille.wav', 0.0
                    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=16000:cl=mono', '-t', str(n / FPS + 1), wav)
                else: wav, versatz = os.path.join(PILOT, s['stimme']['datei']), s['stimme']['start'] - g[k] / FPS
                r = subprocess.run([PY, '-I', SCR + '/lipsync.py', klein, wav, f'{versatz:.3f}', ls], capture_output=True, text=True, cwd=SP)
                if r.returncode == 0 and lippen is True:   # Mund zu spät? Stimme früher anlegen und einmal neu rechnen
                    L = lippen_versatz(ls, wav, versatz)
                    if L:
                        print(f'Einstellung {sid}: Mund {L} Bilder zu spät, neu mit früherer Stimme', flush=True)
                        r = subprocess.run([PY, '-I', SCR + '/lipsync.py', klein, wav, f'{versatz - L / FPS:.3f}', ls], capture_output=True, text=True, cwd=SP)
                if r.returncode == 0: quelle = ls
                else: print(f'Einstellung {sid}: Lippen nicht möglich, Original bleibt ({(r.stderr or r.stdout).strip()[-160:]})')
            if os.path.exists(f'{SP}/models/realesrgan/realesr-animevideov3.pth'): run(PY, '-I', SCR + '/hochrechnen.py', quelle, ziel)   # Real-ESRGAN x4
            else: run(PY, '-I', SCR + '/angleichen.py', quelle, ziel, '0', '--ref', kbild(key))
            if sid in EINBLENDUNG:   # Zeiteinblendung oben links
                tmp = ziel.replace('.mp4', '_t.mp4')
                run('ffmpeg', '-v', 'error', '-y', '-i', ziel, '-vf', f"drawtext=fontfile={FONT}:text='{EINBLENDUNG[sid]}':fontsize=46:fontcolor=0xF2F5FF:x=72:y=250:"
                    "alpha='min(1,max(0,(t-0.2)/0.3))':shadowcolor=0x000000@0.6:shadowx=0:shadowy=2", '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', tmp)
                os.replace(tmp, ziel)
        print(f'Einstellung {sid}: {n} Bilder', flush=True)

def clips(ids, m=None, seed0=1000):   # ids: Einstellung oder "Einstellung:Versuch" (neuer Seed für Neuberechnung)
    """Auftrag für video.py: je Einstellung Bilder = Länge + 8 (Anfang wird verworfen) + 4 Reserve, aufgerundet auf 4k+1."""
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json'))); g = grenzen(m); ix = {s['id']: k for k, s in enumerate(m['shots'])}
    jobs = []
    for x in ids:
        sid, v = (int(y) for y in (str(x) + ':0').split(':')[:2])
        e, key, _ = CLIP[sid]; n = g[ix[sid] + 1] - g[ix[sid]] + 8 + 4; n = n + (-(n - 1)) % 4   # +4 Reserve (Stimmen stehen vor den Clips fest)
        jobs.append({'bild': kbild(key), 'prompt': BEWEGUNG[sid], 'out': f'{R}/clips/{e}.mp4', 'w': 480, 'h': 832, 'frames': n, 'seed': seed0 + sid + 100 * v})
    return jobs

def vorschau():
    """Rohschnitt der ganzen Folge in 480x832 mit Ton und Untertiteln, ohne Lippen-Synchronisation; fehlende Clips als Platzhalter."""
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
        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
        '-ar', '44100', '-movflags', '+faststart', '-shortest', ziel)
    print('Vorschau:', ziel)

# ---------------- Schnitt ----------------
def ende(m=None):
    m = m or json.load(open(os.path.join(HIER, 'manifest_f1.json')))
    teile = [f'{R}/s{s["id"]}.mp4' for s in m['shots']]
    fehlt = [t for t in teile if not os.path.exists(t)]
    if fehlt: raise SystemExit(f'fehlen: {fehlt}')
    liste = f'{R}/liste.txt'; open(liste, 'w').write(''.join(f"file '{t}'\n" for t in teile))
    video = os.path.join(OUT, 'f1_video.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), video)
    mix = os.path.join(OUT, 'f1_mix.wav')
    mess = subprocess.run(['ffmpeg', '-hide_banner', '-i', mix, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    j = json.loads(mess[mess.rindex('{'):mess.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run('ffmpeg', '-v', 'error', '-y', '-i', video, '-i', mix, '-vf', f"subtitles={os.path.join(OUT, 'f1_untertitel.ass')}:fontsdir={os.path.join(SKILL, 'assets/fonts')}",
        '-af', ln, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart',
        '-shortest', os.path.join(OUT, 'folge_f1.mp4'))
    print('fertig: out/folge_f1.mp4')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['manifest']: manifest()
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
    elif a[:1] == ['ende']: ende()
    else: print(__doc__)
