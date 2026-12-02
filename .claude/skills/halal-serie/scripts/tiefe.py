# Tiefenkarten (Depth Anything V2 Small, Apache 2.0): nah = 1, fern = 0. Aufruf: python -I tiefe.py bild1.png [bild2.png ...]
import os, sys, numpy as np, torch, cv2
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
from PIL import Image

M = os.environ.get('DEPTH_DIR', 'models/depth-v2-small')   # depth-anything/Depth-Anything-V2-Small-hf, Apache 2.0
proc, net = AutoImageProcessor.from_pretrained(M), AutoModelForDepthEstimation.from_pretrained(M).eval()
with torch.inference_mode():
    for p in sys.argv[1:]:
        im = Image.open(p).convert('RGB')
        d = net(**proc(images=im, return_tensors='pt')).predicted_depth[0].numpy()
        d = cv2.resize(d, im.size, interpolation=cv2.INTER_CUBIC)
        d = (d - np.percentile(d, 2)) / (np.percentile(d, 98) - np.percentile(d, 2) + 1e-6)
        d = cv2.GaussianBlur(np.clip(d, 0, 1).astype(np.float32), (0, 0), 3)
        np.save(p.rsplit('.', 1)[0] + '_tiefe.npy', d)
        cv2.imwrite(p.rsplit('.', 1)[0] + '_tiefe.jpg', (d * 255).astype(np.uint8))
        print(p.rsplit('/', 1)[-1], 'ok')
