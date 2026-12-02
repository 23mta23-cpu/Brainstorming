# Animiert Standbilder (FLUX) nach dem Pilot-Manifest: Kamerafahrt mit Tiefen-Parallaxe, Mund nach Stimmkurve,
# Blinzeln, Lichtflackern, Handy-Vibration, Einblendung. Ausgabe: out/video_flux.mp4 (Ton kommt aus bauen.py).
# Aufruf: python -I szene.py konfig.json [nur_shot_id]
import json, math, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
K = json.load(open(sys.argv[1]))
NUR = int(sys.argv[2]) if len(sys.argv) > 2 else None
M = json.load(open(K['manifest']))
rng = np.random.default_rng(7)

def lade(p): return cv2.cvtColor(cv2.imread(p, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32)

def feder(h, w, cx, cy, rx, ry, weich):          # weiche Ellipsen-Maske (0..1)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
    return np.clip((1 - r) / weich + .5, 0, 1)[..., None]

def ease(u): return u * u * (3 - 2 * u)

KORN = [rng.normal(0, 2.2, (H, W, 1)).astype(np.float32) for _ in range(6)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .38 * np.clip(((xx - W / 2) / (W * .72)) ** 2 + ((yy - H * .46) / (H * .62)) ** 2, 0, 1))[..., None]

def overlay_text(txt):
    im = Image.new('RGBA', (W, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(K['font'], 46); x = 72
    for ch in txt:
        d.text((x, 40), ch, font=f, fill=(242, 245, 255, 255)); x += f.getlength(ch) + 6
    a = np.asarray(im).astype(np.float32) / 255
    return a[..., :3] * 255, a[..., 3:]

def shot_frames(s, cfg):
    n0, n1 = round(s['start'] * FPS), round((s['start'] + s['dauer']) * FPS)
    if cfg.get('video'):                          # fertige Einstellung (Bank-Insert aus dem alten Piloten)
        cmd = ['ffmpeg', '-v', 'error', '-ss', str(s['start']), '-t', str((n1 - n0) / FPS), '-i', cfg['video'],
               '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        k = cfg.get('skala', 1.0)                 # verkleinern, Rand mit der Eckfarbe füllen (Insert ragte über den Rand)
        for i in range(n1 - n0):
            f = fr[min(i, len(fr) - 1)]
            if k != 1.0:
                g = np.empty_like(f); g[:] = f[8:40, 8:40].reshape(-1, 3).mean(0)
                w2, h2 = round(W * k), round(H * k); x0, y0 = (W - w2) // 2, (H - h2) // 2
                g[y0:y0 + h2, x0:x0 + w2] = cv2.resize(f, (w2, h2), interpolation=cv2.INTER_AREA); f = g
            yield np.clip(f.astype(np.float32) * VIG + KORN[i % len(KORN)], 0, 255).astype(np.uint8)
        return
    src = lade(cfg['bild']); sh, sw = src.shape[:2]
    tiefe = cv2.resize(np.load(cfg['tiefe']), (sw, sh), interpolation=cv2.INTER_LINEAR)
    patches = {}
    for name, p in cfg.get('patches', {}).items():   # Varianten-Ausschnitt (ausgerichtet) + Maske im Bild-Koordinatensystem
        x, y, w, h = p['box']; v = cv2.resize(lade(p['bild']), (w, h), interpolation=cv2.INTER_AREA)
        patches[name] = (x, y, w, h, v, feder(h, w, *p['ellipse'], p.get('weich', .35)))
    def mit(*namen):
        out = src.copy()
        for nm in namen:
            if nm in patches:
                x, y, w, h, v, m = patches[nm]; out[y:y + h, x:x + w] = out[y:y + h, x:x + w] * (1 - m) + v * m
        return out
    cache = {}
    s0 = max(W / sw, H / sh)
    z0, z1 = cfg.get('zoom', [1.03, 1.08]); px0, px1 = cfg.get('pan', [[0, 0], [0, 0]])
    par = cfg.get('parallaxe', 18); dz = cfg.get('dolly', .05)
    fx, fy = cfg.get('fokus', [.5, .45])          # Bildpunkt, auf den die Kamera zufährt (relativ)
    st = s.get('stimme'); mund = s.get('mund', [])
    blink = cfg.get('blinzeln', [])
    ov = overlay_text(cfg['text']) if cfg.get('text') else None
    for i in range(n1 - n0):
        u = i / max(1, n1 - n0 - 1); e = ease(u); t = (n0 + i) / FPS
        stufe = 'zu'
        if st and mund:
            k = int((t - st['start']) * FPS) + 1     # 1 Bild Vorlauf
            k -= k % 2                                # Mund auf Zweiern (15 Wechsel/s)
            if 0 <= k < len(mund):
                m = mund[k]; stufe = 'weit' if m >= .5 else 'mitte' if m >= .15 else 'zu'
        auge = any(b <= u < b + 2.5 / max(1, n1 - n0) for b in blink)
        key = (stufe, auge)
        if key not in cache:
            namen = ([stufe] if stufe != 'zu' else []) + (['blinzeln'] if auge else [])
            cache[key] = mit(*namen)
        img = cache[key]
        z = z0 + (z1 - z0) * e; pxx = px0[0] + (px1[0] - px0[0]) * e; pyy = px0[1] + (px1[1] - px0[1]) * e
        # Kamera fährt von der Bildmitte zum Fokuspunkt und bleibt im Bild (sonst spiegelt der Rand)
        hx, hy = W / 2 / (s0 * z), H / 2 / (s0 * z)
        cxs = float(np.clip(sw / 2 + (fx * sw - sw / 2) * e, hx + 2, max(hx + 2, sw - hx - 2)))
        cys = float(np.clip(sh / 2 + (fy * sh - sh / 2) * e, hy + 2, max(hy + 2, sh - hy - 2)))
        # Ausgabepixel -> Quellpixel; nahe Bildteile (Tiefe groß) bekommen mehr Zoom und mehr Seitenversatz
        bx = cxs + (xx - W / 2 - pxx) / (s0 * z); by = cys + (yy - H / 2 - pyy) / (s0 * z)
        d = cv2.remap(tiefe, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        zf = 1 + dz * (d - .5) * e
        mx = cxs + (bx - cxs) / zf + par * (d - .5) * (e - .5)
        my = cys + (by - cys) / zf
        if cfg.get('wackeln'):                        # Handy vibriert in Stößen
            a, f = cfg['wackeln']
            if (t * 2) % 1 < .55: mx = mx + a * math.sin(t * f * 2 * math.pi); my = my + a * .5 * math.cos(t * f * 1.7 * 2 * math.pi)
        fr = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if cfg.get('flackern'):
            fr = fr * (1 + cfg['flackern'] * (math.sin(t * 7.3) * .6 + math.sin(t * 17.1 + 1) * .4))
        fr = fr * VIG + KORN[i % len(KORN)]
        if ov is not None:
            a0 = min(1, max(0, (t - s['start'] - .2) / .3)); y0 = 210
            seg = fr[y0:y0 + 160]; seg[:] = seg * (1 - ov[1] * a0) + ov[0] * ov[1] * a0
        yield np.clip(fr, 0, 255).astype(np.uint8)

def main():
    ziel = K['ausgabe'] if NUR is None else K['ausgabe'].replace('.mp4', f'_{NUR}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', ziel], stdin=subprocess.PIPE)
    n = 0
    for s in M['shots']:
        if NUR is not None and s['id'] != NUR: continue
        for fr in shot_frames(s, K['shots'][str(s['id'])]):
            p.stdin.write(fr.tobytes()); n += 1
    p.stdin.close(); p.wait()
    print(f'{n} Bilder -> {ziel}')

if __name__ == '__main__':
    main()
