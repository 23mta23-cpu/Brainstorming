# Hochrechnen auf 1080x1920 mit Real-ESRGAN (BSD-3, github.com/xinntao/Real-ESRGAN, x4) statt einfachem Vergrößern.
# Animations-Look: realesr-animevideov3 (16 Faltungen). Realistischer Look: realesr-general-x4v3 (32 Faltungen). Anzahl wird aus den Gewichten gelesen.
#   python -I hochrechnen.py in.mp4 out.mp4 [--mischen 0.5] [--test]   (--test: nur ein Bild). Kamerabewegung macht kamera.py vorher.
#   --mischen: Anteil ESRGAN, der Rest ist schlicht vergrößert (Lanczos). ESRGAN allein lässt Haut wachsartig und gemalt wirken.
# Gewichte: ESRGAN=<pfad>/realesr-animevideov3.pth oder realesr-general-x4v3.pth (Release v0.2.5.0).
import os, subprocess, sys, time, cv2, numpy as np, torch, torch.nn as nn, torch.nn.functional as F

M = os.environ.get('ESRGAN', 'models/realesrgan/realesr-animevideov3.pth')
torch.set_num_threads(4)

class SRVGGNetCompact(nn.Module):   # Aufbau wie realesrgan/archs/srvgg_arch.py (64 Kanäle, 16 Faltungen, PReLU, x4)
    def __init__(self, feat=64, conv=16, scale=4):
        super().__init__()
        self.scale = scale
        lagen = [nn.Conv2d(3, feat, 3, 1, 1), nn.PReLU(feat)]
        for _ in range(conv): lagen += [nn.Conv2d(feat, feat, 3, 1, 1), nn.PReLU(feat)]
        lagen.append(nn.Conv2d(feat, 3 * scale * scale, 3, 1, 1))
        self.body = nn.ModuleList(lagen)
        self.up = nn.PixelShuffle(scale)
    def forward(self, x):
        y = x
        for l in self.body: y = l(y)
        return self.up(y) + F.interpolate(x, scale_factor=self.scale, mode='nearest')

sd = torch.load(M, map_location='cpu'); sd = sd.get('params', sd.get('params_ema', sd))
net = SRVGGNetCompact(conv=(max(int(k.split('.')[1]) for k in sd if k.startswith('body.')) + 1 - 3) // 2)
net.load_state_dict(sd); net.eval(); net = net.to(memory_format=torch.channels_last)   # schneller mit oneDNN
inp, out = sys.argv[1], sys.argv[2]; test = '--test' in sys.argv
MISCH = float(sys.argv[sys.argv.index('--mischen') + 1]) if '--mischen' in sys.argv else 1.0
W, H = 1080, 1920
c = cv2.VideoCapture(inp)
p = None if test else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                                        '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
n, t0 = 0, time.time()
with torch.inference_mode():
    while True:
        ok, f = c.read()
        if not ok: break
        x = (torch.from_numpy(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).permute(2, 0, 1)[None].float() / 255).contiguous(memory_format=torch.channels_last)
        with torch.autocast('cpu', dtype=torch.bfloat16):
            y = net(x)
        y = (y.float().clamp(0, 1)[0].permute(1, 2, 0).numpy() * 255).round().astype(np.uint8)
        y = cv2.cvtColor(y, cv2.COLOR_RGB2BGR)
        k = max(W / y.shape[1], H / y.shape[0]); y = cv2.resize(y, (round(y.shape[1] * k), round(y.shape[0] * k)), interpolation=cv2.INTER_AREA)
        y0, x0 = (y.shape[0] - H) // 2, (y.shape[1] - W) // 2; y = y[y0:y0 + H, x0:x0 + W]
        if MISCH < 1:   # gleiche Geometrie wie oben (abdecken, mittig zuschneiden), Versatz gemessen < 0,1 Pixel
            k = max(W / f.shape[1], H / f.shape[0]); l = cv2.resize(f, (round(f.shape[1] * k), round(f.shape[0] * k)), interpolation=cv2.INTER_LANCZOS4)
            l0, x1 = (l.shape[0] - H) // 2, (l.shape[1] - W) // 2
            y = cv2.addWeighted(y, MISCH, l[l0:l0 + H, x1:x1 + W], 1 - MISCH, 0)
        n += 1
        if test: cv2.imwrite(out, y); break
        p.stdin.write(np.ascontiguousarray(y).tobytes())
if p: p.stdin.close(); p.wait()
print(f'{n} Bilder in {time.time() - t0:.1f} s ({(time.time() - t0) / max(n, 1):.2f} s/Bild) -> {out}')
