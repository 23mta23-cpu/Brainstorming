# Lippen passend zur Stimme: MuseTalk 1.5 (Code MIT, Gewichte laut Autoren auch kommerziell nutzbar) auf CPU.
# Ohne mmpose und ohne Face-Parsing-Modell (trainiert auf CelebAMask-HQ, nur nicht-kommerziell):
# Gesichtsbox per OpenCV YuNet (MIT), Einblenden über eine weiche Ellipse an Mund und Kinn, Farbe angeglichen.
#   python -I lipsync.py in.mp4 stimme.wav versatz_s out.mp4
#   versatz_s: wann die Stimme im Clip beginnt. Ohne Stimme erzeugt MuseTalk einen ruhigen, geschlossenen Mund.
import math, os, subprocess, sys, numpy as np, cv2, torch
from diffusers import AutoencoderKL, UNet2DConditionModel
from transformers import WhisperModel, AutoFeatureExtractor
import json

MT = os.environ.get('MUSETALK_DIR', 'models/musetalk')
YU = os.environ.get('YUNET', 'models/yunet/face_detection_yunet_2023mar.onnx')
torch.set_num_threads(4)
inp, wav, versatz, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]

cap = cv2.VideoCapture(inp); fps = cap.get(cv2.CAP_PROP_FPS) or 24.0; fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f)
n, (H, W) = len(fr), fr[0].shape[:2]

# --- Ton: Stimme an ihren Platz im Clip legen (16 kHz) ---
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                                 capture_output=True, check=True).stdout, np.float32)
ton = np.zeros(int(round(n / fps * 16000)), np.float32); s0 = int(versatz * 16000)
if s0 < 0: a, s0 = a[-s0:], 0   # negativer Versatz: Stimme beginnt vor dem Clip (Ausgleich verspäteter Lippen)
ton[s0:s0 + len(a)] = a[:max(0, len(ton) - s0)]

# --- Whisper-Merkmale wie MuseTalk get_whisper_chunk ---
fe = AutoFeatureExtractor.from_pretrained(MT + '/whisper')
wh = WhisperModel.from_pretrained(MT + '/whisper').eval()
with torch.inference_mode():
    hs = torch.stack(wh.encoder(fe(ton, sampling_rate=16000, return_tensors='pt').input_features,
                                output_hidden_states=True).hidden_states, dim=2)          # [1, 1500, 5, 384]
mult = 50 / int(fps); pad = math.ceil(mult)
hs = hs[:, :math.floor(len(ton) / 16000 * 50)]
hs = torch.cat([torch.zeros_like(hs[:, :pad * 2]), hs, torch.zeros_like(hs[:, :pad * 3 * 2])], 1)
audio = torch.cat([hs[:, math.floor(i * mult):math.floor(i * mult) + 10] for i in range(n)], 0).reshape(n, 50, 384)
pos = torch.zeros(5000, 384); p_ = torch.arange(0, 5000).float().unsqueeze(1)
d_ = torch.exp(torch.arange(0, 384, 2).float() * (-math.log(10000.0) / 384))
pos[:, 0::2], pos[:, 1::2] = torch.sin(p_ * d_), torch.cos(p_ * d_)
audio = audio + pos[:50].unsqueeze(0)                                                     # PositionalEncoding

# --- Gesichtsboxen (YuNet), geglättet; Ausschnitt wie MuseTalk: Nase in der Mitte, unten Kinn + Rand ---
det = cv2.FaceDetectorYN.create(YU, '', (W, H), 0.5)
box, offen = [], []
for f in fr:
    _, faces = det.detect(f)
    if faces is None: box.append(None); offen.append(np.inf); continue
    q = faces[np.argmax(faces[:, 2] * faces[:, 3])]
    x, y, w, h = q[:4]; nase_y = q[9]
    kinn = y + h; halb = kinn - nase_y
    box.append([x, nase_y - halb, x + w, kinn + .06 * h])
    (rx, ry), (lx, ly) = q[10:12], q[12:14]; yc, hh = int((ry + ly) / 2), int(.12 * w)   # Mundöffnung: dunkler Anteil zwischen den Mundwinkeln
    reg = cv2.cvtColor(f[max(0, yc - hh):yc + hh, max(0, int(min(rx, lx))):int(max(rx, lx))], cv2.COLOR_BGR2GRAY)
    offen.append(float((reg < np.percentile(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 12)).mean()) if reg.size else np.inf)
ok = [i for i, b in enumerate(box) if b is not None]
# Gesicht muss nur dort sicher erkannt sein, wo gesprochen wird (Figur darf sich danach abwenden, z. B. F1 Einstellung 23)
f0 = max(0, int(versatz * fps) - 3); f1 = min(n, math.ceil((versatz + len(a) / 16000) * fps) + 3)
im_text = [i for i in ok if f0 <= i < f1]
if not ok or len(im_text) < (f1 - f0) * .8:
    sys.exit(f'Gesicht nur in {len(im_text)} von {f1 - f0} Sprech-Bildern gefunden, Lippen-Synchronisation abgebrochen')
nah = [min(abs(i - j) for j in ok) for i in range(n)]   # Bilder ohne Gesicht in der Nähe bleiben unverändert (abgewandter Kopf)
B = np.array([np.interp(range(n), ok, [box[i][k] for i in ok]) for k in range(4)]).T
B = np.array([B[max(0, i - 3):i + 4].mean(0) for i in range(n)])                           # gegen Zittern

vae = AutoencoderKL.from_pretrained(MT + '/sd-vae').eval()
unet = UNet2DConditionModel(**{k: v for k, v in json.load(open(MT + '/musetalkV15/musetalk.json')).items() if not k.startswith('_')})
unet.load_state_dict(torch.load(MT + '/musetalkV15/unet.pth', map_location='cpu')); unet.eval()
sf = vae.config.scaling_factor

def lat(x):  # x: [B,3,256,256] in -1..1
    return vae.encode(x).latent_dist.mean * sf

def ausschnitt(i):
    x1, y1, x2, y2 = [int(round(v)) for v in B[i]]
    x1, y1, x2, y2 = max(0, x1), max(0, y1), min(W, x2), min(H, y2)
    return (x1, y1, x2, y2), cv2.resize(fr[i][y1:y2, x1:x2], (256, 256), interpolation=cv2.INTER_LANCZOS4)

# Vorlage für Aussehen: EIN Bild mit geschlossenem Mund (wie im MuseTalk-Training ein anderes Bild als das Zielbild).
# Mit dem Zielbild selbst als Vorlage übernahm das Netz die zufälligen Mundbewegungen des Videomodells (gemessen F1: Mund 6–8 Bilder zu spät).
r_i = int(np.argmin(offen)); _, r_img = ausschnitt(r_i)
r_x = torch.from_numpy(r_img[None, ..., ::-1].copy()).permute(0, 3, 1, 2).float() / 255.

out_fr = []
with torch.inference_mode(), torch.autocast('cpu', dtype=torch.bfloat16):
    r_lat = lat(r_x * 2 - 1)
    for b0 in range(0, n, 8):
        idx = list(range(b0, min(n, b0 + 8))); crops, ko = [], []
        for i in idx:
            k_, c_ = ausschnitt(i); ko.append(k_); crops.append(c_)
        x = torch.from_numpy(np.stack(crops)[..., ::-1].copy()).permute(0, 3, 1, 2).float() / 255.
        m = x.clone(); m[:, :, 128:] = 0
        z = torch.cat([lat(m * 2 - 1), r_lat.expand(len(idx), -1, -1, -1)], 1)
        pred = unet(z, torch.tensor([0]), encoder_hidden_states=audio[idx]).sample
        img = ((vae.decode(pred / sf).sample.float() / 2 + .5).clamp(0, 1) * 255).round().byte().permute(0, 2, 3, 1).numpy()[..., ::-1]
        for j, i in enumerate(idx):
            x1, y1, x2, y2 = ko[j]; w, h = x2 - x1, y2 - y1
            g = cv2.resize(np.ascontiguousarray(img[j]), (w, h), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
            o = fr[i][y1:y2, x1:x2].astype(np.float32)
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            # nur Mund und direkte Umgebung (Test 02.12.: große Maske machte Kinn und Kragen unscharf)
            r = np.sqrt(((xx - .5 * w) / (.33 * w)) ** 2 + ((yy - .71 * h) / (.17 * h)) ** 2)
            mk = np.clip((1 - r) / .4 + .5, 0, 1)[..., None]
            sel = mk[..., 0] > .5                                                          # Farbe an das Original angleichen
            g = (g - g[sel].mean(0)) / (g[sel].std(0) + 1e-6) * o[sel].std(0) + o[sel].mean(0)
            g = g + .7 * (g - cv2.GaussianBlur(g, (0, 0), 1.2))                                 # Schärfe wie das Original
            f = fr[i].copy()
            if nah[i] <= 3: f[y1:y2, x1:x2] = np.clip(o * (1 - mk) + g * mk, 0, 255).astype(np.uint8)
            out_fr.append(f)
        print(f'{len(out_fr)}/{n}', flush=True)

subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], input=np.stack(out_fr).tobytes(), check=True)
print('fertig', out)
