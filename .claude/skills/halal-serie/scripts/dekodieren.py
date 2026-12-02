# Entschlüsselt Wan-2.2-Latents (*.latent.pt aus video.py) zu mp4 (24 fps). Aufruf: dekodieren.py [--fp32] a.latent.pt [b.latent.pt ...]
import os, subprocess, sys, time, numpy as np, torch
from diffusers import AutoencoderKLWan

M = os.environ.get('WAN_DIR', 'models/fastwan-5b')   # FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers
torch.set_num_threads(4)
fp32 = '--fp32' in sys.argv
dt = torch.float32 if fp32 else torch.bfloat16
vae = AutoencoderKLWan.from_pretrained(M, subfolder='vae', torch_dtype=dt).eval()
mean = torch.tensor(vae.config.latents_mean).view(1, vae.config.z_dim, 1, 1, 1)
std = torch.tensor(vae.config.latents_std).view(1, vae.config.z_dim, 1, 1, 1)
with torch.inference_mode():
    for f in [a for a in sys.argv[1:] if a.endswith('.pt')]:
        t = time.time()
        lat = torch.load(f).to(dt)
        v = vae.decode(lat * std.to(dt) + mean.to(dt), return_dict=False)[0][0]      # (C, F, H, W) in -1..1
        fr = ((v.float().clamp(-1, 1) + 1) * 127.5).round().byte().permute(1, 2, 3, 0).numpy()
        out = f.replace('.latent.pt', '')
        h, w = fr.shape[1:3]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], input=np.ascontiguousarray(fr).tobytes(), check=True)
        print(f'{os.path.basename(out)}: {len(fr)} Bilder, {time.time() - t:.0f} s ({"fp32" if fp32 else "bf16"})', flush=True)
