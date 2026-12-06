# Setzt ein Insert perspektivisch auf einen hellen Laptop-Bildschirm eines Schlüsselbilds.
#   python -I schirm_einsetzen.py kandidat.png insert.png ziel.png [sigma] [--ecken x,y x,y x,y x,y]   (ol or ur ul, gemessen; sonst automatisch)
# Ecken: Geraden an die vier Kanten der hellen Fläche, geschnitten (runde Ecken und Unschärfe stören so nicht).
# Hautfarbene und kamelfarbene Pixel (Hand, Mantel davor) bleiben vorne.
import sys, cv2, numpy as np
if sys.argv[1:] == ['--selbsttest']:   # weißes Viereck mit bekannten Ecken auf grauem Grund: Automatik muss sie auf 2 px treffen
    import subprocess, tempfile, os, ast
    d = tempfile.mkdtemp(); soll = np.float32([[260, 800], [500, 830], [470, 990], [240, 950]])
    g = np.full((1344, 768, 3), 90, np.uint8); cv2.fillConvexPoly(g, soll.astype(np.int32), (250, 250, 250)); cv2.imwrite(f'{d}/k.png', g)
    cv2.imwrite(f'{d}/i.png', np.full((1920, 1080, 3), 30, np.uint8))
    aus = subprocess.run([sys.executable, '-I', __file__, f'{d}/k.png', f'{d}/i.png', f'{d}/z.png', '1'], capture_output=True, text=True).stdout
    ist = np.float32(ast.literal_eval(aus.split('Ecken ')[1].split(' helle')[0])); ist = (ist - ist.mean(0)) / 1.006 + ist.mean(0)
    assert np.abs(ist - soll).max() < 2, (ist, soll); print('Selbsttest ok'); sys.exit()
src, ins, ziel = sys.argv[1:4]; sigma = float(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith('--') else 1.4
x0, y0, w, h = 58, 638, 964, 634   # Terminal-Fenster in terminal_1.png (F1); für andere Inserts anpassen
gemessen = np.float32([e.split(',') for e in sys.argv[sys.argv.index('--ecken') + 1:][:4]]) if '--ecken' in sys.argv else None
b = cv2.imread(src); H, W = b.shape[:2]; hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV)
hell = ((hsv[..., 2] > 200) & (hsv[..., 1] < 40)).astype(np.uint8); hell[:int(H * .55)] = 0   # Bildschirm eines gehaltenen Laptops: untere Bildhälfte
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(hell, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
i = 1 + int(np.argmax(st[1:, 4])); flaeche = (lab == i).astype(np.uint8)
k = max(cv2.findContours(flaeche, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea).reshape(-1, 2).astype(np.float32)
ext = [int(np.argmin(k.sum(1))), int(np.argmax(k[:, 0] - k[:, 1])), int(np.argmax(k.sum(1))), int(np.argmin(k[:, 0] - k[:, 1]))]   # ol, or, ur, ul
def seite(a, c):   # Konturpunkte zwischen zwei Ecken auf dem kürzeren Weg (Umlaufsinn der Kontur egal), ohne je 15 % an den Enden
    n = len(k); vor = (np.arange((c - a) % n + 1) + a) % n; rueck = (np.arange((a - c) % n + 1) + c) % n
    idx = vor if len(vor) <= len(rueck) else rueck; m = len(idx); return k[idx[int(m * .15):int(m * .85)]]
linien = [cv2.fitLine(seite(ext[j], ext[(j + 1) % 4]), cv2.DIST_HUBER, 0, .01, .01).ravel() for j in range(4)]
def schnitt(l1, l2):
    (vx1, vy1, x1, y1), (vx2, vy2, x2, y2) = l1, l2
    t = np.linalg.solve(np.array([[vx1, -vx2], [vy1, -vy2]]), np.array([x2 - x1, y2 - y1]))[0]; return x1 + t * vx1, y1 + t * vy1
quad = np.float32([schnitt(linien[(j - 1) % 4], linien[j]) for j in range(4)])   # Ecke j = Schnitt der Seiten davor und danach
if gemessen is not None: quad = gemessen   # verdeckte Kanten (Schulter, Hand) machen die Automatik ungenau: Ecken an den Rahmenlinien messen
mitte = quad.mean(0); quad = mitte + (quad - mitte) * 1.006   # etwas größer: deckt den hellen Saum innen am Rahmen
t = cv2.imread(ins)[y0:y0 + h, x0:x0 + w]
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]]), quad)
bild = cv2.GaussianBlur(cv2.warpPerspective(t, M, (W, H), flags=cv2.INTER_AREA), (0, 0), sigma)
mk = cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (W, H)).astype(np.float32) / 255
warm = ((hsv[..., 0] < 25) & (hsv[..., 1] > 45) & (hsv[..., 2] > 70)).astype(np.float32)
warm = cv2.GaussianBlur(cv2.dilate(warm, np.ones((3, 3), np.uint8)), (0, 0), 1.5)
a = (cv2.GaussianBlur(mk, (0, 0), sigma * .8) * (1 - warm))[..., None]
out = (b * (1 - a) + bild * a).astype(np.uint8); cv2.imwrite(ziel, out)
xa, ya = quad.min(0).astype(int) - 40; xb, yb = quad.max(0).astype(int) + 40
cv2.imwrite(ziel.replace('.png', '_zoom.jpg'), cv2.resize(np.hstack([b[ya:yb, xa:xb], out[ya:yb, xa:xb]]), None, fx=2, fy=2))
print('Ecken', np.round(quad, 1).tolist(), 'helle Fläche', int(st[i][4]), 'px')
