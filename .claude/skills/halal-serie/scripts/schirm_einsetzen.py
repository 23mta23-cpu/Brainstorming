# Setzt ein Insert perspektivisch auf einen Laptop-Bildschirm (Schlüsselbild: heller Bildschirm; Video: auch dunkler, siehe folge_f1.terminal_einsetzen).
#   python -I schirm_einsetzen.py kandidat.png insert.png ziel.png [sigma] [--ecken x,y x,y x,y x,y]   (ol or ur ul, gemessen; sonst automatisch)
#   python -I schirm_einsetzen.py --selbsttest
# Ecken: Geraden an die vier Kanten der Fläche, geschnitten (runde Ecken und Unschärfe stören so nicht).
# Hautfarbene und kamelfarbene Pixel (Hand, Mantel davor) bleiben vorne.
import sys, cv2, numpy as np

TERMINAL = (58, 638, 964, 634)   # x, y, w, h des Terminal-Fensters in inserts/terminal_1.png (F1); für andere Inserts anpassen

def ecken(maske):
    """Ecken (ol, or, ur, ul) der größten Fläche einer 0/1-Maske."""
    k = max(cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea).reshape(-1, 2).astype(np.float32)
    ext = [int(np.argmin(k.sum(1))), int(np.argmax(k[:, 0] - k[:, 1])), int(np.argmax(k.sum(1))), int(np.argmin(k[:, 0] - k[:, 1]))]
    def seite(a, c):   # Konturpunkte zwischen zwei Ecken auf dem kürzeren Weg (Umlaufsinn der Kontur egal), ohne je 15 % an den Enden
        n = len(k); vor = (np.arange((c - a) % n + 1) + a) % n; rueck = (np.arange((a - c) % n + 1) + c) % n
        idx = vor if len(vor) <= len(rueck) else rueck; m = len(idx); return k[idx[int(m * .15):int(m * .85)]]
    lin = [cv2.fitLine(seite(ext[j], ext[(j + 1) % 4]), cv2.DIST_HUBER, 0, .01, .01).ravel() for j in range(4)]
    def schnitt(l1, l2):
        (vx1, vy1, x1, y1), (vx2, vy2, x2, y2) = l1, l2
        t = np.linalg.solve(np.array([[vx1, -vx2], [vy1, -vy2]]), np.array([x2 - x1, y2 - y1]))[0]; return x1 + t * vx1, y1 + t * vy1
    return np.float32([schnitt(lin[(j - 1) % 4], lin[j]) for j in range(4)])   # Ecke j = Schnitt der Seiten davor und danach

def einsetzen(b, t, quad, sigma, gross=1.006, vorne=None):
    """Insert t (BGR) in das Viereck quad von b; etwas größer, damit der Saum innen am Rahmen verschwindet.
    vorne: Deckkraft dessen, was vor dem Bildschirm liegt (0..1: Hand, Mantel), Standard: warme Pixel. An weichen Kanten wird der alte
    Bildschirm herausgerechnet (b = a·Vordergrund + (1−a)·Schirm), nicht überblendet: so bleibt die Unschärfe des Vordergrunds erhalten."""
    H, W = b.shape[:2]; h, w = t.shape[:2]; mitte = quad.mean(0); quad = mitte + (quad - mitte) * gross
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]]), np.float32(quad))
    bild = cv2.GaussianBlur(cv2.warpPerspective(t, M, (W, H), flags=cv2.INTER_AREA), (0, 0), sigma).astype(np.float32)
    mk = cv2.GaussianBlur(cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (W, H)).astype(np.float32) / 255, (0, 0), sigma * .8)[..., None]
    if vorne is None:
        hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV)
        vorne = cv2.GaussianBlur(cv2.dilate(((hsv[..., 0] < 25) & (hsv[..., 1] > 45) & (hsv[..., 2] > 70)).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.5)
    a = vorne[..., None]; bf = b.astype(np.float32); frei = (mk[..., 0] > .99) & (vorne < .01)
    schirm = np.median(bf[frei], 0) if frei.any() else np.zeros(3, np.float32)   # Farbe des alten Bildschirms
    k = np.clip(a / .1, 0, 1)   # wo nichts davor liegt, ganz ersetzen (Rand-Farbsäume des alten Schirms verschwinden)
    neu = (1 - k) * bild + k * (bf + (1 - a) * (bild - schirm))
    return np.clip(bf * (1 - mk) + mk * neu, 0, 255).astype(np.uint8)

def hell_flaeche(b, ab=.55):
    """Größte helle, graue Fläche unterhalb von ab·Höhe (Bildschirm eines gehaltenen Laptops mit weißer Seite)."""
    hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); m = ((hsv[..., 2] > 200) & (hsv[..., 1] < 40)).astype(np.uint8); m[:int(b.shape[0] * ab)] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
    i = 1 + int(np.argmax(st[1:, 4])); return (lab == i).astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1:] == ['--selbsttest']:   # weißes Viereck mit bekannten Ecken auf grauem Grund: Automatik muss sie auf 2 px treffen
        soll = np.float32([[260, 800], [500, 830], [470, 990], [240, 950]])
        g = np.full((1344, 768, 3), 90, np.uint8); cv2.fillConvexPoly(g, soll.astype(np.int32), (250, 250, 250))
        ist = ecken(hell_flaeche(g)); assert np.abs(ist - soll).max() < 2, (ist, soll)
        z = einsetzen(g, np.full((40, 60, 3), 30, np.uint8), ist, 1); assert z[900, 370].max() < 60 and z[700, 100].max() == 90
        # weiche Kante vor schwarzem Schirm: Ergebnis = a·Vordergrund + (1−a)·Insert, nicht dunkler
        a = np.tile(np.linspace(0, 1, 768, dtype=np.float32), (1344, 1)); F, S, T = np.float32([5, 50, 80]), np.float32([0, 9, 0]), np.float32([40, 200, 40])
        z = einsetzen((a[..., None] * F + (1 - a[..., None]) * S).astype(np.uint8), np.full((40, 60, 3), T, np.uint8), np.float32([[200, 600], [700, 600], [700, 900], [200, 900]]), 1, 1, a)
        soll = a[750, 250:650, None] * F + (1 - a[750, 250:650, None]) * T; assert np.abs(z[750, 250:650] - soll).max() < 6, np.abs(z[750, 250:650] - soll).max()
        print('Selbsttest ok'); sys.exit()
    src, ins, ziel = sys.argv[1:4]; sigma = float(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith('--') else 1.4
    b = cv2.imread(src); x0, y0, w, h = TERMINAL
    # verdeckte Kanten (Schulter, Hand) machen die Automatik ungenau: dann Ecken an den Rahmenlinien messen (--ecken)
    quad = np.float32([e.split(',') for e in sys.argv[sys.argv.index('--ecken') + 1:][:4]]) if '--ecken' in sys.argv else ecken(hell_flaeche(b))
    out = einsetzen(b, cv2.imread(ins)[y0:y0 + h, x0:x0 + w], quad, sigma); cv2.imwrite(ziel, out)
    xa, ya = quad.min(0).astype(int) - 40; xb, yb = quad.max(0).astype(int) + 40
    cv2.imwrite(ziel.replace('.png', '_zoom.jpg'), cv2.resize(np.hstack([b[ya:yb, xa:xb], out[ya:yb, xa:xb]]), None, fx=2, fy=2))
    print('Ecken', np.round(quad, 1).tolist())
