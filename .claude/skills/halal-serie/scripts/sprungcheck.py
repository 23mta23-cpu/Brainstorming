# Findet Sprünge (Dinge, die auftauchen/verschwinden): Bild-zu-Bild-Differenz je Zelle eines 6x10-Rasters,
# markiert Zellen, deren Änderung weit über dem eigenen Median liegt. Aufruf: clip.mp4 [faktor]
import sys, cv2, numpy as np
c = cv2.VideoCapture(sys.argv[1]); fr = []
while True:
    ok, f = c.read()
    if not ok: break
    fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32))
k = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
H, W = fr[0].shape; gy, gx = 10, 6
d = np.array([[[np.abs(b[y * H // gy:(y + 1) * H // gy, x * W // gx:(x + 1) * W // gx] - a[y * H // gy:(y + 1) * H // gy, x * W // gx:(x + 1) * W // gx]).mean()
                for x in range(gx)] for y in range(gy)] for a, b in zip(fr, fr[1:])])   # (Bilder-1, gy, gx)
med = np.median(d, axis=0) + 1.0
treffer = [(i + 1, y, x, round(float(d[i, y, x]), 1), round(float(med[y, x]), 1)) for i in range(len(d)) for y in range(gy) for x in range(gx)
           if d[i, y, x] > k * med[y, x] and d[i, y, x] > 6]
print(f'{len(fr)} Bilder, {len(treffer)} Sprünge (Bild, Zeile, Spalte, Differenz, Median):')
for t in treffer: print(' ', t)
