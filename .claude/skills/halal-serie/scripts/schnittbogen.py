# Schnittbogen für Tor 3 (Q1, Q3, Q4 des Regie-Skills): je Schnitt das letzte Bild von N neben dem ersten von N+1, aus der fertigen Folge.
#   python -I schnittbogen.py folge.mp4 manifest.json ziel.jpg      (24 fps, Manifest mit shots[].start/id und dauer in Sekunden)
import sys, json, cv2, numpy as np
video, manifest, ziel = sys.argv[1:4]
m = json.load(open(manifest)); G = [round(s['start'] * 24) for s in m['shots']] + [round(m['dauer'] * 24)]
c = cv2.VideoCapture(video); F = []
while True:
    ok, b = c.read()
    if not ok: break
    F.append(cv2.resize(b, (180, 320), interpolation=cv2.INTER_AREA))
print('Bilder', len(F), 'erwartet', G[-1])
def beschrifte(b, t):
    b = b.copy(); cv2.putText(b, t, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 0, 0), 3); cv2.putText(b, t, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1); return b
# Schnittstellen: letztes Bild von N | erstes Bild von N+1
paare = []
for k in range(len(m['shots']) - 1):
    a, b = G[k + 1] - 1, G[k + 1]
    if b < len(F): paare.append(np.hstack([beschrifte(F[a], f'{m["shots"][k]["id"]} Ende'), beschrifte(F[b], f'{m["shots"][k+1]["id"]} Anfang'), np.full((320, 12, 3), 255, np.uint8)]))
reihen = [np.hstack(paare[i:i + 5] + [np.full_like(paare[0], 255)] * (5 - len(paare[i:i + 5]))) for i in range(0, len(paare), 5)]
cv2.imwrite(ziel, np.vstack(reihen)); print(ziel, len(paare), 'Schnitte')
