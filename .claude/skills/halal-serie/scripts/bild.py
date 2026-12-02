# FLUX.2 klein 4B (Apache 2.0) auf CPU: Text-Encoder und Transformer nacheinander laden (14 GB RAM).
#   python -I bild.py auftrag.json                 Liste von {prompt, out, w, h, seed, refs?}
#   python -I bild.py auftrag.json --warte ORDNER   danach geladen bleiben und ORDNER/*.json abarbeiten (Ende: Datei ORDNER/ende)
# auftrag.json darf auch {"jobs": [...], "prompts": [...]} sein: "prompts" werden vorab kodiert, für spätere Aufträge.
# Grund für --warte: das Laden von der Platte dauert in frischen Cloud-Containern ~8 min (33 MB/s gemessen).
import gc, glob, hashlib, json, os, sys, time, torch
from diffusers import Flux2KleinPipeline
from PIL import Image

M = os.environ.get('FLUX2_DIR', 'models/flux2-klein-4b')   # Download siehe SKILL.md
torch.set_num_threads(4)
a = json.load(open(sys.argv[1]))
jobs, extra = (a, []) if isinstance(a, list) else (a['jobs'], a.get('prompts', []))
ordner = sys.argv[sys.argv.index('--warte') + 1] if '--warte' in sys.argv else None
bf = torch.bfloat16

def lauf(p, emb, liste):
    for j in liste:
        if j['prompt'] not in emb:
            print(f"übersprungen, Prompt nicht kodiert: {j['out']}", flush=True); continue
        t = time.time()
        refs = [Image.open(r).convert('RGB') for r in j.get('refs', [])] or None
        img = p(image=refs, prompt_embeds=emb[j['prompt']], width=j['w'], height=j['h'], num_inference_steps=j.get('steps', 4),
                guidance_scale=1.0, generator=torch.Generator().manual_seed(j['seed'])).images[0]
        img.save(j['out'])
        print(f"{j['out'].rsplit('/', 1)[-1]}: {j['w']}x{j['h']}, {len(refs or [])} Ref., {time.time() - t:.0f} s", flush=True)

with torch.inference_mode():
    t = time.time()
    cache = os.path.join(os.path.dirname(os.path.abspath(M)), 'prompt_cache'); os.makedirs(cache, exist_ok=True)
    datei = lambda pr: os.path.join(cache, hashlib.sha1(pr.encode()).hexdigest() + '.pt')
    alle = list(dict.fromkeys([j['prompt'] for j in jobs] + extra))
    fehlt = [pr for pr in alle if not os.path.exists(datei(pr))]
    if fehlt:   # Text-Encoder nur laden, wenn ein Prompt noch nicht im Zwischenspeicher liegt
        p = Flux2KleinPipeline.from_pretrained(M, transformer=None, vae=None, torch_dtype=bf)
        for pr in fehlt: torch.save(p.encode_prompt(pr)[0], datei(pr))
        del p; gc.collect()
    emb = {pr: torch.load(datei(pr)) for pr in alle}
    print(f'Text: {time.time() - t:.0f} s für {len(fehlt)} neue von {len(alle)} Prompt(s)', flush=True)

    t = time.time()
    p = Flux2KleinPipeline.from_pretrained(M, text_encoder=None, tokenizer=None, torch_dtype=bf)
    print(f'Laden Transformer+VAE: {time.time() - t:.0f} s', flush=True)
    lauf(p, emb, jobs)
    leer = time.time()
    while ordner and not os.path.exists(os.path.join(ordner, 'ende')) and time.time() - leer < 1800:
        neu = sorted(glob.glob(os.path.join(ordner, '*.json')))
        if not neu: time.sleep(3); continue
        f = neu[0]; os.rename(f, f + '.läuft')
        lauf(p, emb, json.load(open(f + '.läuft'))); os.rename(f + '.läuft', f + '.fertig'); leer = time.time()
    print('Ende', flush=True)
