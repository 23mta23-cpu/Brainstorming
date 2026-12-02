# Entschlüsselt Wan-2.2-Latents (*.latent.pt aus video.py) zu mp4 (24 fps).
#   python -I dekodieren.py [--tae | --fp32] a.latent.pt [b.latent.pt ...]
# --tae: Mini-Decoder TAEHV (MIT, github.com/madebyollin/taehv, taew2_2.pth). Gemessen 02.12.2026: ~0,8 s/Bild statt 8,9 s/Bild
#        (voller VAE, bf16), Bild kaum unterscheidbar. Pfad per TAEHV_DIR.
import importlib.util, os, subprocess, sys, time, numpy as np, torch
M = os.environ.get('WAN_DIR', 'models/fastwan-5b')   # FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers
torch.set_num_threads(4)
tae = '--tae' in sys.argv
if tae:
    d = os.environ.get('TAEHV_DIR', 'ext_taehv')
    spec = importlib.util.spec_from_file_location('taehv', d + '/taehv.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    dec = m.TAEHV(d + '/taew2_2.pth').eval()
else:
    from diffusers import AutoencoderKLWan
    dt = torch.float32 if '--fp32' in sys.argv else torch.bfloat16
    vae = AutoencoderKLWan.from_pretrained(M, subfolder='vae', torch_dtype=dt).eval()
    mean = torch.tensor(vae.config.latents_mean).view(1, vae.config.z_dim, 1, 1, 1).to(dt)
    std = torch.tensor(vae.config.latents_std).view(1, vae.config.z_dim, 1, 1, 1).to(dt)
with torch.inference_mode():
    for f in [a for a in sys.argv[1:] if a.endswith('.pt')]:
        t = time.time()
        lat = torch.load(f)
        if tae:
            fr = (dec.decode_video(lat.float().transpose(1, 2), parallel=False, show_progress_bar=False)[0].clamp(0, 1) * 255).round().byte().permute(0, 2, 3, 1).numpy()
        else:
            v = vae.decode(lat.to(dt) * std + mean, return_dict=False)[0][0]
            fr = ((v.float().clamp(-1, 1) + 1) * 127.5).round().byte().permute(1, 2, 3, 0).numpy()
        out = f.replace('.latent.pt', '')
        h, w = fr.shape[1:3]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], input=np.ascontiguousarray(fr).tobytes(), check=True)
        print(f'{os.path.basename(out)}: {len(fr)} Bilder, {time.time() - t:.0f} s ({"tae" if tae else "vae"})', flush=True)
