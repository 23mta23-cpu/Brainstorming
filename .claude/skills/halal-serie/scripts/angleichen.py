# Farbangleich jedes Videobilds an das erste Bild (Lab, Mittelwert/Streuung je Kanal), dann 1080x1920. Aufruf: in.mp4 out.mp4 [ab=8]
# Die ersten Bilder sind ein Übergang vom Schlüsselbild ins Video (Licht ändert sich, Hände tauchen auf): sie fallen weg.
import sys, subprocess, cv2, numpy as np
c = cv2.VideoCapture(sys.argv[1]); fr = []
while True:
    ok, f = c.read()
    if not ok: break
    fr.append(f)
lab = [cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32) for f in fr]
m0, s0 = lab[0].mean((0, 1)), lab[0].std((0, 1))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '24', '-i', '-',
                      '-vf', 'unsharp=5:5:0.6', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE)
AB = int(sys.argv[3]) if len(sys.argv) > 3 else 8
for L in lab[AB:]:
    g = (L - L.mean((0, 1))) / (L.std((0, 1)) + 1e-6) * s0 + m0
    f = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    h, w = f.shape[:2]; k = max(1080 / w, 1920 / h)
    f = cv2.resize(f, (round(w * k), round(h * k)), interpolation=cv2.INTER_LANCZOS4)
    y0, x0 = (f.shape[0] - 1920) // 2, (f.shape[1] - 1080) // 2
    p.stdin.write(np.ascontiguousarray(f[y0:y0 + 1920, x0:x0 + 1080]).tobytes())
p.stdin.close(); p.wait(); print('ok', len(fr) - AB, 'von', len(fr), 'Bildern')
