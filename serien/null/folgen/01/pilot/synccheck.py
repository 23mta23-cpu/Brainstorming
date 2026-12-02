# Prüft Lippen-Synchronität: Mundöffnung je Bild (dunkler Anteil im Mundbereich, YuNet-Mundwinkel) gegen Lautstärke der Stimme.
# Gibt je Einstellung die Korrelation bei Versatz 0 und den besten Versatz (Bilder) aus. Erwartung: Versatz ~0 (±2), Korrelation klar positiv.
import json, subprocess, sys, cv2, numpy as np
SP = '/tmp/claude-0/-home-user-Brainstorming/9564b1e8-effd-5be8-84ce-dedd2dc0aea2/scratchpad/'
P = '/home/user/Brainstorming/serien/null/folgen/01/pilot/'
FPS = 24
m = json.load(open(P + 'manifest.json'))
grenzen = [round(t * FPS) for t in [s['start'] for s in m['shots']] + [m['dauer']]]
det = None
for k, s in enumerate(m['shots']):
    if s['id'] not in (1, 5, 6, 7, 8, 9): continue
    c = cv2.VideoCapture(SP + f"szene/s{s['id']}.mp4"); fr = []
    while True:
        ok, f = c.read()
        if not ok: break
        fr.append(cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA))
    if det is None: det = cv2.FaceDetectorYN.create(SP + 'models/yunet/face_detection_yunet_2023mar.onnx', '', (540, 960), 0.5)
    auf = []
    for f in fr:
        _, faces = det.detect(f)
        if faces is None: auf.append(np.nan); continue
        a = faces[np.argmax(faces[:, 2] * faces[:, 3])]
        (rx, ry), (lx, ly), w = a[10:12], a[12:14], a[2]
        x0, x1 = int(min(rx, lx)), int(max(rx, lx)); yc = int((ry + ly) / 2); hh = int(.12 * w)
        reg = cv2.cvtColor(f[max(0, yc - hh):yc + hh, max(0, x0):x1], cv2.COLOR_BGR2GRAY)
        auf.append(float((reg < np.percentile(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 12)).mean()) if reg.size else np.nan)
    auf = np.array(auf); gut = ~np.isnan(auf)
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P + s['stimme']['datei'], '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                                     capture_output=True, check=True).stdout, np.float32)
    n = len(fr); ton = np.zeros(int(n / FPS * 16000) + 16000, np.float32)
    o = int((s['stimme']['start'] - grenzen[k] / FPS) * 16000); ton[o:o + len(a)] = a[:len(ton) - o]
    rms = np.array([np.sqrt((ton[int(i * 16000 / FPS):int((i + 1) * 16000 / FPS)] ** 2).mean()) for i in range(n)])
    x = np.where(gut, auf, np.nanmean(auf)); x = (x - x.mean()) / (x.std() + 1e-9); y = (rms - rms.mean()) / (rms.std() + 1e-9)
    kor = {L: float(np.mean(x[max(0, L):n + min(0, L)] * y[max(0, -L):n - max(0, L)])) for L in range(-6, 7)}
    best = max(kor, key=kor.get)
    print(f"Einstellung {s['id']}: Gesicht in {gut.sum()}/{n} Bildern, Korrelation bei 0: {kor[0]:+.2f}, bester Versatz {best:+d} Bilder ({kor[best]:+.2f})")
