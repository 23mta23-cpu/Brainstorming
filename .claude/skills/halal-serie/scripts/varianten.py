# Gesichts-Varianten (Mund, Blinzeln) per FLUX-Bearbeitung auf einem Ausschnitt, danach auf den Ausschnitt ausrichten.
#   python -I varianten.py vorbereiten plan.json   -> Ausschnitte (768x768) + Auftrag für bild.py
#   python -I varianten.py ausrichten plan.json    -> *_ali.png in Ausschnittgröße, per ECC (affin) auf das Original gelegt
# plan.json: {"bild": "k5.png", "box": [x, y, w, h], "varianten": {"mitte": "Prompt", ...}, "seed": 5}
import json, sys, cv2, numpy as np

modus, plan = sys.argv[1], json.load(open(sys.argv[2]))
basis = plan['bild'].rsplit('.', 1)[0]
x, y, w, h = plan['box']
if modus == 'vorbereiten':
    im = cv2.imread(plan['bild'])[y:y + h, x:x + w]
    cv2.imwrite(basis + '_crop.png', cv2.resize(im, (768, 768), interpolation=cv2.INTER_LANCZOS4))
    auftrag = [{"prompt": p, "out": f"{basis}_{n}.png", "w": 768, "h": 768, "seed": plan.get('seed', 5), "refs": [basis + '_crop.png']}
               for n, p in plan['varianten'].items()]
    json.dump(auftrag, open(basis + '_auftrag.json', 'w'), ensure_ascii=False, indent=1)
    print(len(auftrag), 'Aufträge ->', basis + '_auftrag.json')
else:
    ref = cv2.imread(basis + '_crop.png')
    g0 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY).astype(np.float32)
    for n in plan['varianten']:
        v = cv2.imread(f'{basis}_{n}.png')
        A = np.eye(2, 3, dtype=np.float32)
        try:
            _, A = cv2.findTransformECC(g0, cv2.cvtColor(v, cv2.COLOR_BGR2GRAY).astype(np.float32), A, cv2.MOTION_AFFINE,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
        except cv2.error as e:
            print(n, 'ECC fehlgeschlagen, ohne Ausrichtung:', e)
        ali = cv2.warpAffine(v, A, (768, 768), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
        # Farbangleich an das Original (Mittelwert/Streuung je Kanal), damit die Maskenkante nicht sichtbar wird
        ali = ((ali - ali.mean((0, 1))) / (ali.std((0, 1)) + 1e-6) * ref.std((0, 1)) + ref.mean((0, 1))).clip(0, 255).astype(np.uint8)
        cv2.imwrite(f'{basis}_{n}_ali.png', cv2.resize(ali, (w, h), interpolation=cv2.INTER_AREA))
        print(n, 'Verschiebung', A[:, 2].round(1), 'Skalierung', np.linalg.det(A[:, :2]).round(3))
