# Wählt je Zeile den besten Stimm-Versuch: Whisper-Abschrift gegen Drehbuch (fängt Wiederholungs-Fehler),
# Grundfrequenz (F0) je Figur getrennt? Schneidet Stille ab und legt die Wahl als pilot/voices/<name>.wav ab.
#   python3 stimmen_pruefen.py <versuche-ordner>
import glob, os, re, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
HIER = os.path.dirname(os.path.abspath(__file__))
SOLL = {'y1': 'Das kann nicht sein.', 'b1': 'Guten Morgen, Frau Kaya. Ich habe es schon gehört.', 'y2': 'Woher? Ich weiß es seit zwei Minuten.',
        'b2': 'Meine Bank überwacht Ihr Konto. Steht im Vertrag.', 'b3': 'Sie haben sieben Tage. Dann gehört Fernweg mir.',
        'y3': 'Ich finde das Geld.', 'b4': 'Das hoffe ich. Für Ihre Familie.',
        'd1': 'Hier ist Deniz. Sprich nach dem Piep. Oder lass es.', 'y4': 'Deniz. Ruf mich an. Sofort.', 'y5': 'Deniz?',
        's1': 'Was machst du in seinem Zimmer?', 'y6': 'Wo war Deniz heute Nacht, Mama?', 's2': 'Bei mir. In der Klinik. Die ganze Nacht.',
        'y7': 'Sein Laptop war um drei Uhr zwölf hier online.', 's3': 'Dann irrt sich der Laptop.', 'y8': 'Mama. Sieh mich an.',
        's4': 'Ich hatte eine lange Nacht. Lass mich.'}
SR = 16000
def lade(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, np.float32)
def f0(a):   # Median der Grundfrequenz stimmhafter 40-ms-Fenster (Autokorrelation, 70–400 Hz)
    n, out = int(.04 * SR), []
    for i in range(0, len(a) - n, n // 2):
        x = a[i:i + n] - a[i:i + n].mean()
        if np.sqrt((x ** 2).mean()) < .02: continue
        r = np.correlate(x, x, 'full')[n - 1:]; lo, hi = SR // 400, SR // 70
        k = lo + np.argmax(r[lo:hi]);
        if r[k] > .3 * r[0]: out.append(SR / k)
    return float(np.median(out)) if out else 0.0
DENIZ = {'denise', 'denis', 'dennis', 'denies'}   # Schreibweisen von Whisper für eine richtige Aussprache; „Denitz“ zählt als Fehler
def woerter(s):
    w = re.sub(r'[^a-zäöüß0-9 ]', ' ', s.lower().replace('3:12', 'drei uhr zwölf').replace(' 3 ', ' drei ').replace(' 12', ' zwölf')).split()
    return ['deniz' if x in DENIZ else x for x in w]
def fehler(a, b):   # Wort-Editierdistanz
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
wm = WhisperModel('small', device='cpu', compute_type='int8')
ordner = sys.argv[1]; os.makedirs(f'{HIER}/pilot/voices', exist_ok=True)
for name, text in SOLL.items():
    best = None
    for p in sorted(glob.glob(f'{ordner}/{name}_v*.wav')):
        v = p.rsplit('_v', 1)[1][:-4]
        a = lade(p); erk = ' '.join(s.text for s in wm.transcribe(a, language='de')[0]).strip()
        f = fehler(woerter(erk), woerter(text)); dauer = len(a) / SR
        print(f'{name}_v{v}: {dauer:.2f} s, F0 {f0(a):.0f} Hz, Fehler {f}, „{erk}“')
        if best is None or (f, dauer) < (best[0], best[1]): best = (f, dauer, p)
    if best:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', best[2], '-af',
                        'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                        '-ar', '44100', '-ac', '1', f'{HIER}/pilot/voices/{name}.wav'], check=True)
        print(f'  -> {name}: {best[2].rsplit("/", 1)[-1]} (Fehler {best[0]})')
