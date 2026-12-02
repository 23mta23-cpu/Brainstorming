# Schnitt der Telefonszene (F1, Einstellungen 1–9) aus echten Videoclips, 24 fps, 1080x1920.
#   python3 schnitt.py [nur_vorbereiten]
# Je Einstellung: Rohclip (480x832) -> 8 Übergangsbilder weg, genaue Länge, Farbe wie Schlüsselbild -> Lippen (falls Sprecher
# im Bild) -> 1080x1920. Dann Bank-Insert, Zeiteinblendung, Ton/Untertitel/Lautheit über bauen.py ende.
import json, os, subprocess, sys
SP = '/tmp/claude-0/-home-user-Brainstorming/9564b1e8-effd-5be8-84ce-dedd2dc0aea2/scratchpad/'
P = '/home/user/Brainstorming/serien/null/folgen/01/pilot/'
FONT = '/home/user/Brainstorming/.claude/skills/halal-serie/assets/fonts/Rubik-700.ttf'
PY = SP + 'fluxenv/bin/python'
FPS = 24
m = json.load(open(P + 'manifest.json'))
starts = [s['start'] for s in m['shots']] + [m['dauer']]
grenzen = [round(t * FPS) for t in starts]
# Einstellung -> (Rohclip, Schlüsselbild, Lippen?)  E2 ist die Bankkarte aus Code
# e1c = e1b ohne Laptop-Logo (logo_weg.py). e1b/e3b/e7b/e9b: Neuberechnungen (e1: Apple-Logo auf dem Laptop, e3: Dampf aus dem Handy, e7: Comic-Grinsen, Anzug braun)
CLIP = {1: ('e1c', 'k1', True), 3: ('e3b', 'k3', False), 4: ('e4', 'k4', False), 5: ('e5', 'k5', True),
        6: ('e6', 'k6', True), 7: ('e7b', 'k7', True), 8: ('e8', 'k5', True), 9: ('e9b', 'k6', True)}

def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: print(r.stdout[-800:], r.stderr[-800:]); raise SystemExit(f'Fehler: {a[:3]}')
    return r.stdout

teile = []
for k, s in enumerate(m['shots']):
    sid, n = s['id'], grenzen[k + 1] - grenzen[k]
    ziel = SP + f'szene/s{sid}.mp4'
    if sid == 2:   # Bankkarte: langsamer Zoom 1,00 -> 1,05
        run('ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', SP + 'anim2/insert_bank.png', '-vf',
            f"scale=2160:3840,zoompan=z='1+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps={FPS}",
            '-frames:v', str(n), '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', ziel)
    else:
        e, key, lippen = CLIP[sid]
        roh, klein = SP + f'szene/{e}.mp4', SP + f'szene/{e}_s{sid}_k.mp4'
        if not os.path.exists(roh): print('fehlt', roh); continue
        run(PY, '-I', SP + 'angleichen.py', roh, klein, '8', '--ref', SP + f'anim2/{key}.png', '--n', str(n), '--klein')
        quelle = klein
        if lippen and 'stimme' in s:
            ls = SP + f'szene/{e}_s{sid}_ls.mp4'
            versatz = s['stimme']['start'] - grenzen[k] / FPS
            r = subprocess.run([PY, '-I', SP + 'lipsync.py', klein, P + s['stimme']['datei'], f'{versatz:.3f}', ls], capture_output=True, text=True)
            if r.returncode == 0: quelle = ls
            else: print(f'Einstellung {sid}: Lippen nicht möglich ({r.stderr.strip()[-200:] or r.stdout.strip()[-200:]}), Original bleibt')
        run(PY, '-I', SP + 'angleichen.py', quelle, ziel, '0', '--ref', SP + f'anim2/{key}.png')
    if sid == 1:   # Zeiteinblendung wie im Piloten
        tmp = ziel.replace('.mp4', '_t.mp4')
        run('ffmpeg', '-v', 'error', '-y', '-i', ziel, '-vf',
            f"drawtext=fontfile={FONT}:text='TAG 1 · 05\\:58':fontsize=46:fontcolor=0xF2F5FF:x=72:y=250:"
            "alpha='min(1,max(0,(t-0.2)/0.3))':shadowcolor=0x000000@0.6:shadowx=0:shadowy=2",
            '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', tmp)
        os.replace(tmp, ziel)
    teile.append(ziel)
    print(f'Einstellung {sid}: {n} Bilder', flush=True)

if len(sys.argv) > 1: raise SystemExit
liste = SP + 'szene/liste.txt'
open(liste, 'w').write(''.join(f"file '{t}'\n" for t in teile))
run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p',
    '-r', str(FPS), P + 'out/video_echt.mp4')
run('python3', P + 'bauen.py', 'ende', 'video_echt.mp4', 'pilot_f1_echt.mp4')
print('fertig:', P + 'out/pilot_f1_echt.mp4')
