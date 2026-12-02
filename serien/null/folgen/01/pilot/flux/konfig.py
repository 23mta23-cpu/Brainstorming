# Erzeugt konfig.json für szene.py (Einstellungen 1–9 des Piloten). Koordinaten im 768x1344-Schlüsselbild.
import json, os
SP = '/tmp/claude-0/-home-user-Brainstorming/9564b1e8-effd-5be8-84ce-dedd2dc0aea2/scratchpad/anim2/'
PILOT = '/home/user/Brainstorming/serien/null/folgen/01/pilot/'

def patches(k, box, mund, augen=None, namen=('mitte', 'weit', 'blinzeln')):
    out = {}
    for n in namen:
        f = f'{SP}{k}_{n}_ali.png'
        if not os.path.exists(f): continue
        out[n] = {"bild": f, "box": box, "ellipse": augen if n == 'blinzeln' else mund, "weich": .4}
    return out

def bild(k): return {"bild": SP + k + '.png', "tiefe": SP + k + '_tiefe.npy'}

B1, B5 = [228, 328, 384, 384], [218, 368, 384, 384]
P1 = patches('k1', B1, [155, 302, 78, 58])
P5 = patches('k5', B5, [148, 305, 72, 52], [145, 158, 118, 40])
K6 = json.load(open(SP + 'k6_masken.json')) if os.path.exists(SP + 'k6_masken.json') else None
P6 = patches('k6', K6['box'], K6['mund'], K6['augen']) if K6 else {}
L = json.load(open(SP + 'k_lage.json')) if os.path.exists(SP + 'k_lage.json') else {}
K7 = json.load(open(SP + 'k7_masken.json')) if os.path.exists(SP + 'k7_masken.json') else None
P7 = patches('k7', K7['box'], K7['mund'], namen=('mitte', 'weit')) if K7 else {}

shots = {
    "1": {**bild('k1'), "zoom": [1.03, 1.17], "fokus": [.48, .37], "parallaxe": 14, "dolly": .06, "flackern": .015,
          "text": "TAG 1 · 05:58", "patches": P1},
    "2": {"bild": SP + 'insert_bank.png', "tiefe": SP + 'insert_bank_tiefe.npy', "zoom": [1.0, 1.05], "fokus": [.5, .5], "parallaxe": 0, "dolly": 0},
    "3": {**bild('k3'), "zoom": [1.03, 1.08], "fokus": [.5, .68], "parallaxe": 10, "wackeln": [3, 13], "flackern": .03},
    "4": {**bild('k4'), "zoom": [1.03, 1.08], "pan": [[28, 0], [-28, 0]], "fokus": L.get('k4', [.5, .4]), "parallaxe": 34, "dolly": .05},
    "5": {**bild('k5'), "zoom": [1.04, 1.10], "fokus": [.47, .42], "parallaxe": 12, "flackern": .01, "patches": P5, "blinzeln": [.84]},
    "6": {**bild('k6'), "zoom": [1.03, 1.09], "fokus": L.get('k6', [.5, .4]), "parallaxe": 12, "patches": P6, "blinzeln": [.8]},
    "7": {**bild('k7'), "zoom": [1.03, 1.13], "fokus": L.get('k7', [.5, .45]), "parallaxe": 8, "patches": P7},
    "8": {**bild('k5'), "zoom": [1.11, 1.17], "fokus": [.47, .45], "parallaxe": 10, "flackern": .01, "patches": P5},
    "9": {**bild('k6'), "zoom": [1.09, 1.15], "fokus": L.get('k6', [.5, .4]), "parallaxe": 10, "patches": P6, "blinzeln": [.25]},
}
json.dump({"manifest": PILOT + 'manifest.json', "ausgabe": PILOT + 'out/video_flux.mp4',
           "font": '/home/user/Brainstorming/.claude/skills/halal-serie/assets/fonts/Rubik-700.ttf', "shots": shots},
          open(SP + 'konfig.json', 'w'), ensure_ascii=False, indent=1)
print({k: sorted(v.get('patches', {})) for k, v in shots.items()})
