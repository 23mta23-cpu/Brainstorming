# FLUX.2 klein 4B (Apache 2.0) auf CPU: Text-Encoder und Transformer nacheinander laden (14 GB RAM).
# Aufruf: python -I bild.py auftrag.json   (Liste von {prompt, out, w, h, seed, refs?})
import gc, json, os, sys, time, torch
from diffusers import Flux2KleinPipeline
from PIL import Image

M = os.environ.get('FLUX2_DIR', 'models/flux2-klein-4b')   # Download siehe SKILL.md
torch.set_num_threads(4)
jobs = json.load(open(sys.argv[1]))
bf = torch.bfloat16

with torch.inference_mode():
    t = time.time()
    p = Flux2KleinPipeline.from_pretrained(M, transformer=None, vae=None, torch_dtype=bf)
    emb = {}
    for j in jobs:
        if j['prompt'] not in emb: emb[j['prompt']] = p.encode_prompt(j['prompt'])[0]
    del p; gc.collect()
    print(f'Text: {time.time() - t:.0f} s für {len(emb)} Prompt(s)', flush=True)

    t = time.time()
    p = Flux2KleinPipeline.from_pretrained(M, text_encoder=None, tokenizer=None, torch_dtype=bf)
    print(f'Laden Transformer+VAE: {time.time() - t:.0f} s', flush=True)
    for j in jobs:
        t = time.time()
        refs = [Image.open(r).convert('RGB') for r in j.get('refs', [])] or None
        img = p(image=refs, prompt_embeds=emb[j['prompt']], width=j['w'], height=j['h'], num_inference_steps=j.get('steps', 4),
                guidance_scale=1.0, generator=torch.Generator().manual_seed(j['seed'])).images[0]
        img.save(j['out'])
        print(f"{j['out'].rsplit('/', 1)[-1]}: {j['w']}x{j['h']}, {len(refs or [])} Ref., {time.time() - t:.0f} s", flush=True)
