# Kamerabewegung und Leben im Hintergrund für einen kleinen Clip (480x832), vor dem Hochrechnen.
# FastWan bewegt auf der CPU weder Kamera noch Hintergrund (gemessen 03.12.2026). Deshalb zwei Ebenen wie im Compositing:
#   Vordergrund (Person, Tisch) = alles Nahe laut Tiefenkarte (Depth Anything V2 Small, Apache 2.0), weich maskiert, je Bild;
#   Hintergrund = eine saubere Platte (Person herausretuschiert) mit funkelnden Lichtern und vorbeiziehenden Lichtern.
# Beide Ebenen bekommen eine eigene starre Bewegung (Vordergrund zoomt stärker = Parallaxe) und dieselbe Handkamera-Drift.
#   python -I kamera.py in.mp4 out.mp4 [--zoom 0.05] [--seite 0] [--hand 1] [--lichter 1] [--film] [--seed 1] [--bogen pruef.png]
#   --zoom: Zoom des Vordergrunds über den Clip (negativ = Rückfahrt); Hintergrund 40 % davon
#   --seite: seitliche Fahrt des Vordergrunds in Bildbreiten (Hintergrund 30 % davon); --hand: Stärke der Handkamera (0 = Stativ)
#   --lampe: Deckenlampe im Hintergrund setzt kurz aus (Flur); --blaetter: unscharfe Astschatten im Wind auf hellem Fenster (Regie 06.12.2026)
#   --lichter: Zahl der vorbeiziehenden Lichter je 100 Bilder (0 = keine); --film: Hintergrund je Bild statt Platte (wenn das Video ihn bewegt)
#   --eben: ohne Parallaxe, beide Ebenen gleiche Bewegung (Großaufnahmen, dünne Finger vor hellem Himmel); Leben im Hintergrund bleibt
#   --punkt: größte Fläche eines funkelnden Lichts in Pixeln (Vorgabe Breite*Höhe/400). Bei Sonne oder Spiegelung im Bild klein halten (40):
#            sonst dunkelt das Funkeln deren Kern ab und es bleibt ein Loch im Lichthof (gesehen 03.12.2026 an E3)
# Gewichte: DEPTH=<pfad> (depth-anything/Depth-Anything-V2-Small-hf).
import os, subprocess, sys, cv2, numpy as np, torch, torch.nn.functional as F
from transformers import AutoImageProcessor, AutoModelForDepthEstimation

torch.set_num_threads(4)
a = sys.argv; inp, out = a[1], a[2]
opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
ZOOM, SEITE, HAND, LICHTER, SEED = opt('--zoom', .05), opt('--seite', 0.), opt('--hand', 1.), opt('--lichter', 3.), opt('--seed', 1)
FILM, EBEN, BOGEN = '--film' in a, '--eben' in a, opt('--bogen', '')
rng = np.random.default_rng(SEED)

c = cv2.VideoCapture(inp); fr = []
while True:
    ok, f = c.read()
    if not ok: break
    fr.append(f)
n, (H, W) = len(fr), fr[0].shape[:2]

# --- Tiefe -> weiche Vordergrundmaske je Bild (nah = 1) ---
D = os.environ.get('DEPTH', 'models/depth-anything-v2-small')
proc, net = AutoImageProcessor.from_pretrained(D), AutoModelForDepthEstimation.from_pretrained(D).eval()
tiefe = []
with torch.inference_mode():
    for i in range(0, n, 8):
        x = proc(images=[cv2.cvtColor(f, cv2.COLOR_BGR2RGB) for f in fr[i:i + 8]], return_tensors='pt')
        d = F.interpolate(net(**x).predicted_depth[:, None], size=(H, W), mode='bilinear', align_corners=False)[:, 0].numpy()
        tiefe += [(t - np.percentile(t, 2)) / (np.percentile(t, 98) - np.percentile(t, 2) + 1e-6) for t in d]
otsu = lambda t: cv2.threshold((np.clip(t, 0, 1) * 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0] / 255
schwelle = float(np.median([otsu(tiefe[i]) for i in range(0, n, max(1, n // 6))]))
k7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
def maske(t):
    m = np.clip((t - schwelle) / .08 + .5, 0, 1).astype(np.float32)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k7)
    return cv2.GaussianBlur(m, (0, 0), 1.5)
M = np.stack([maske(t) for t in tiefe]); M = (np.roll(M, 1, 0) + 2 * M + np.roll(M, -1, 0)) / 4; M[0], M[-1] = maske(tiefe[0]), maske(tiefe[-1])

# --- Hintergrund: Person herausretuschiert (klein rechnen, nur innerhalb der Maske einsetzen) ---
def ohne_person(f, m):
    loch = cv2.dilate((m > .08).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    k = cv2.inpaint(cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.resize(loch, (W // 2, H // 2)), 9, cv2.INPAINT_TELEA)
    k = cv2.GaussianBlur(cv2.resize(k, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 2)
    return np.where(loch[..., None] > 0, k, f)
mitte = n // 2
platte = None if FILM or EBEN else ohne_person(fr[mitte], M[mitte])   # eben: kein Freilegen nötig, Hintergrund = Bild selbst

# --- Leben: Lichter im Hintergrund funkeln, ein paar Lichter ziehen unten vorbei ---
grau = cv2.cvtColor(fr[mitte], cv2.COLOR_BGR2GRAY).astype(np.float32); hg = M[mitte] < .05
umfeld = cv2.GaussianBlur(grau, (0, 0), 8)   # nur Lichtpunkte auf dunklerem Grund; Rauschen im hellen Himmel flackerte sonst als weiße Flecken
hell = ((grau > max(170, np.percentile(grau[hg], 97) if hg.any() else 255)) & (grau > umfeld + 30) & hg).astype(np.uint8)
anz, lab, st, _ = cv2.connectedComponentsWithStats(hell)
flecken = [k for k in range(1, anz) if 2 <= st[k, cv2.CC_STAT_AREA] <= opt('--punkt', W * H // 400)]
rng.shuffle(flecken); flecken = flecken[:120]
funkel = np.zeros((len(flecken), H, W), np.float32)
for j, k in enumerate(flecken):   # mit Rand und Lichthof: nur den Kern abzudunkeln machte große Lichter zum Ring (E6, 03.12.2026)
    r = np.sqrt(st[k, cv2.CC_STAT_AREA] / np.pi); d = 2 * int(np.ceil(r / 2)) + 1
    f = cv2.dilate((lab == k).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))).astype(np.float32)
    f = cv2.GaussianBlur(f, (0, 0), max(1.2, r / 4)); funkel[j] = f / f.max()
f_frei, f_phase = rng.uniform(.15, .6, len(flecken)), rng.uniform(0, 2 * np.pi, len(flecken))
radien = [np.sqrt(st[k, cv2.CC_STAT_AREA] / np.pi) for k in flecken] or [3.0]
r_typ = float(np.clip(np.percentile(radien, 75), 2, 14))
farben = [fr[mitte][lab == k].reshape(-1, 3).max(0).astype(np.float32) for k in flecken[:12]] or [np.array([120, 160, 255], np.float32)]
zug = []   # (Start, Dauer, y, Richtung, Radius, Farbe)
ys = np.where(hg.any(1))[0]; y_unten = ys[int(len(ys) * .55):] if len(ys) else np.array([H * 3 // 4])
for _ in range(int(round(LICHTER * n / 100))):
    zug.append((rng.uniform(-.3, .9) * n, rng.uniform(.8, 1.6) * n, float(rng.choice(y_unten)), rng.choice([-1, 1]),
                r_typ * rng.uniform(.7, 1.2), farben[rng.integers(len(farben))] * rng.uniform(.6, .9)))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# --lampe: die hellste Stelle im oberen Drittel des Hintergrunds (Deckenlampe) setzt kurz aus wie eine alte Birne, ihr Lichthof auf den
#          Wänden mit. Ein Aussetzer von 2–4 Bildern je Einstellung, irgendwo in der mittleren Hälfte: öfter wirkt über mehrere
#          Flur-Einstellungen wie ein Horror-Effekt (Regie, 06.12.2026). Nur wenn die Lampe im Bild ist (sonst flackert das Fenster)
lampe, fl = None, np.ones(n, np.float32)
oben = hg.copy(); oben[H // 3:] = False
if '--lampe' in a and oben.any():
    y0, x0 = np.unravel_index(np.argmax(np.where(oben, cv2.GaussianBlur(grau, (0, 0), 4), 0)), grau.shape)
    lampe = np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * (W * .3) ** 2))
    i = int(rng.integers(n // 4, 3 * n // 4)); fl[i:i + int(rng.integers(2, 5))] = rng.uniform(.55, .8)
# --blaetter: helle Flächen im Hintergrund (Fenster) bekommen weiche, wandernde Schatten wie unscharfe Äste im Wind vor dem Fenster
blatt = None
if '--blaetter' in a and hg.any():
    blatt = cv2.GaussianBlur((np.clip((cv2.GaussianBlur(grau, (0, 0), 6) - np.percentile(grau[hg], 80)) / 25, 0, 1) * hg).astype(np.float32), (0, 0), 6)
    flecke = cv2.GaussianBlur(cv2.resize(rng.random((H // 40 + 6, W // 40 + 6)).astype(np.float32), (W + 160, H + 160), interpolation=cv2.INTER_CUBIC), (0, 0), 14)
    flecke = np.clip((flecke - flecke.mean()) / (3 * flecke.std() + 1e-6) + .5, 0, 1)
def leben(bild, i):
    b = bild.astype(np.float32)
    if lampe is not None: b *= (1 + (fl[i] - 1) * lampe)[..., None]
    if blatt is not None:   # Wind: langsames Pendeln plus kleines Zittern, verschiebt das Fleckenmuster
        t = i / 24; dx = int(80 + 45 * np.sin(2 * np.pi * .3 * t) + 10 * np.sin(2 * np.pi * 1.1 * t + 1)); dy = int(80 + 15 * np.sin(2 * np.pi * .45 * t + 2))
        b *= (1 - .3 * blatt * flecke[dy:dy + H, dx:dx + W])[..., None]
    if len(flecken):
        g = np.clip(1 + np.tensordot(.2 * np.sin(2 * np.pi * f_frei * i / 24 + f_phase) + .08 * np.sin(2 * np.pi * 2.3 * f_frei * i / 24 + 2 * f_phase), funkel, 1), .6, 1.4)
        b = b * g[..., None]
    for t0, dauer, y, r, rad, farbe in zug:
        u = (i - t0) / dauer
        if not 0 <= u <= 1: continue
        x = (u if r > 0 else 1 - u) * (W + 4 * rad) - 2 * rad
        scheibe = np.clip((rad - np.sqrt((xx - x) ** 2 + (yy - y) ** 2)) / 1.5 + .5, 0, 1)   # weiche Scheibe wie Bokeh
        b += (scheibe * np.sin(np.pi * u) ** .5)[..., None] * farbe * .5
    return np.clip(b, 0, 255).astype(np.uint8)

# --- Kamera: Zoom/Fahrt je Ebene + gemeinsame Handkamera-Drift, Überhang gegen Ränder ---
def rauschen(sek, frei=.45):
    t = np.arange(n) / 24; return sum(np.sin(2 * np.pi * f * t + p) / k for k, (f, p) in enumerate(zip(rng.uniform(.5, 1.5, 3) * frei, rng.uniform(0, 6.3, 3)), 1)) * sek
hx, hy, hr = rauschen(.006 * W * HAND), rauschen(.005 * H * HAND), rauschen(.25 * HAND)   # Pixel, Pixel, Grad
u = np.linspace(0, 1, n); u = u * u * (3 - 2 * u)
ueber = 1.03 + .01 * HAND + max(0, -ZOOM) + abs(SEITE)
zentrum = (W / 2, H * .42)
def matrix(i, anteil):
    s = ueber * (1 + anteil * ZOOM * u[i]); m = cv2.getRotationMatrix2D(zentrum, float(hr[i]), s)
    m[0, 2] += hx[i] + anteil * SEITE * W * (u[i] - .5); m[1, 2] += hy[i]; return m

ff = cv2.VideoWriter(out + '.tmp.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 24, (W, H))
for i in range(n):
    hg_bild = leben(fr[i] if EBEN else platte if platte is not None else ohne_person(fr[i], M[i]), i)
    mf = matrix(i, 1.0); mb = mf if EBEN else matrix(i, .4)   # eben: gleiche Bewegung, die Maske legt nur fest, wo Leben hinkommt
    b = cv2.warpAffine(hg_bild, mb, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    v = cv2.warpAffine(fr[i], mf, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    m = cv2.warpAffine(M[i], mf, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
    ff.write((v * m + b * (1 - m)).astype(np.uint8))
    if BOGEN and i in (0, n - 1): cv2.imwrite(BOGEN.replace('.png', f'_{i}.png'), np.hstack([fr[i], (np.repeat(M[i][..., None], 3, 2) * 255).astype(np.uint8), (v * m + b * (1 - m)).astype(np.uint8)]))
ff.release()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '.tmp.mp4', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], check=True); os.remove(out + '.tmp.mp4')
lage = f' bei x={x0} y={y0}' if lampe is not None else ''
print(f'{out}: {n} Bilder, Schwelle {schwelle:.2f}, {len(flecken)} Lichter funkeln, Lampe {int((fl < 1).sum())} Bilder aus{lage}, '
      f'{len(zug)} ziehen vorbei, Zoom {ZOOM:+.3f}, Seite {SEITE:+.3f}')
