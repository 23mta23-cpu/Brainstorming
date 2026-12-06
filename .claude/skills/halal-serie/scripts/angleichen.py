# Farbangleich jedes Videobilds (Lab, Mittelwert/Streuung je Kanal), dann 1080x1920.
#   python -I angleichen.py in.mp4 out.mp4 [ab=8] [--ref schlüsselbild.png] [--n ANZAHL] [--klein] [--nur-farbe]
# ab: die ersten Bilder sind ein Übergang vom Schlüsselbild ins Video (Licht ändert sich, Hände tauchen auf), sie fallen weg.
# --ref: Farbziel ist das Schlüsselbild (Lichtstimmung der Serie); sonst das erste Bild des Clips.
# --n: genau so viele Bilder ausgeben (Länge der Einstellung). --klein: Größe behalten (für die Lippen-Synchronisation).
import sys, subprocess, cv2, numpy as np
arg = sys.argv[1:]
def opt(name, default=None):
    return arg[arg.index(name) + 1] if name in arg else default
pos = [a for i, a in enumerate(arg) if not a.startswith('--') and (i == 0 or not arg[i - 1] in ('--ref', '--n'))]
inp, out = pos[0], pos[1]; AB = int(pos[2]) if len(pos) > 2 else 8
c = cv2.VideoCapture(inp); fr = []
while True:
    ok, f = c.read()
    if not ok: break
    fr.append(f)
ref = cv2.imread(opt('--ref')) if opt('--ref') else fr[0]
ref = cv2.cvtColor(cv2.resize(ref, (fr[0].shape[1], fr[0].shape[0]), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2LAB).astype(np.float32)
m0, s0 = ref.mean((0, 1)), ref.std((0, 1))
fr = fr[AB:]
if opt('--n'): fr = fr[:int(opt('--n'))]
klein = '--klein' in arg
h0, w0 = fr[0].shape[:2]
W, H = (w0, h0) if klein else (1080, 1920)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-']
                     + ([] if klein else ['-vf', 'unsharp=5:5:0.6']) + ['-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for f in fr:
    L = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
    g = (L - L.mean((0, 1))) / (L.std((0, 1)) + 1e-6) * s0 + m0
    if '--nur-farbe' in arg: g[..., 0] = L[..., 0]   # Helligkeit bleibt (dunkler Flur bleibt dunkel), nur die Lichtfarbe folgt dem Ziel
    f = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    if not klein:
        k = max(W / w0, H / h0); f = cv2.resize(f, (round(w0 * k), round(h0 * k)), interpolation=cv2.INTER_LANCZOS4)
        y0, x0 = (f.shape[0] - H) // 2, (f.shape[1] - W) // 2; f = f[y0:y0 + H, x0:x0 + W]
    p.stdin.write(np.ascontiguousarray(f).tobytes())
p.stdin.close(); p.wait(); print('ok', len(fr), 'Bilder ->', out)
