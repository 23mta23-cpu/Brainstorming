# Echte Videoclips aus einem Schlüsselbild: FastWan2.2-TI2V-5B (Apache 2.0, DMD-Destillat, 3 Schritte) auf CPU.
#   python -I video.py auftrag.json     Liste von {bild, prompt, out, w, h, frames, seed}
# Lädt Text-Encoder (umT5, 11 GB) und Transformer (10 GB) nacheinander, passt in 14 GB RAM.
import gc, hashlib, json, os, sys, time, torch
from diffusers import WanImageToVideoPipeline, FlowMatchEulerDiscreteScheduler
import subprocess, numpy as np
from PIL import Image

M = os.environ.get('WAN_DIR', 'models/fastwan-5b')
torch.set_num_threads(4)
bf = torch.bfloat16
jobs = json.load(open(sys.argv[1]))

class DMD(FlowMatchEulerDiscreteScheduler):
    # FastWan ist mit DMD destilliert: Zeitschritte 1000, 757, 522; je Schritt x0 schätzen, dann neu verrauschen
    STEPS = (1000., 757., 522.)
    order = 1
    def set_timesteps(self, n=None, device=None, **kw):
        self.timesteps = torch.tensor(self.STEPS, device=device)
    def step(self, v, t, x, return_dict=False, **kw):
        s = float(t) / 1000.
        x0 = x.float() - s * v.float()
        i = self.STEPS.index(float(t))
        if i + 1 < len(self.STEPS):
            sn = self.STEPS[i + 1] / 1000.
            x0 = (1 - sn) * x0 + sn * torch.randn(x0.shape, generator=self.gen)
        return (x0.to(x.dtype),)

with torch.inference_mode():
    cache = os.path.join(os.path.dirname(os.path.abspath(M)), 'wan_prompt_cache'); os.makedirs(cache, exist_ok=True)
    datei = lambda pr: os.path.join(cache, hashlib.sha1(pr.encode()).hexdigest() + '.pt')
    t = time.time()
    fehlt = [pr for pr in dict.fromkeys(j['prompt'] for j in jobs) if not os.path.exists(datei(pr))]
    if fehlt:
        p = WanImageToVideoPipeline.from_pretrained(M, transformer=None, vae=None, image_encoder=None, image_processor=None, torch_dtype=bf)
        for pr in fehlt:
            torch.save(p.encode_prompt(pr, do_classifier_free_guidance=False, device='cpu', dtype=bf)[0], datei(pr))
        del p; gc.collect()
    print(f'Text: {time.time() - t:.0f} s für {len(fehlt)} neue Prompt(s)', flush=True)

    t = time.time()
    p = WanImageToVideoPipeline.from_pretrained(M, text_encoder=None, tokenizer=None, image_encoder=None, image_processor=None, torch_dtype=bf)
    p.scheduler = DMD.from_config(p.scheduler.config)
    print(f'Laden: {time.time() - t:.0f} s', flush=True)
    for j in jobs:
        t = time.time()
        p.scheduler.gen = torch.Generator().manual_seed(j['seed'] + 1)
        fr = p(image=Image.open(j['bild']).convert('RGB'), prompt_embeds=torch.load(datei(j['prompt'])), height=j['h'], width=j['w'],
               num_frames=j['frames'], num_inference_steps=3, guidance_scale=1.0,
               generator=torch.Generator().manual_seed(j['seed']), output_type='np').frames[0]
        h, w = fr.shape[1:3]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                        '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', j['out']], input=(np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes(), check=True)
        print(f"{j['out'].rsplit('/', 1)[-1]}: {j['w']}x{j['h']}, {j['frames']} Bilder, {time.time() - t:.0f} s", flush=True)
