# Stimmen für F1, Einstellungen 10–29 (Chatterbox Multilingual, MIT; Referenzen nur aus CC0-Piper-Stimmen).
#   <cbxenv>/bin/python -I stimmen_f1.py <stimmen-ordner> <ziel-ordner> [versuche=2] [zeile …]
# Versuche, die schon da sind, bleiben; mit versuche=6 entstehen v3–v6 für die genannten Zeilen.
# Yasmin: Kerstin (CC0). Selma: Kerstin 2,5 Halbtöne tiefer (Formanten erhalten), älter und ruhiger.
# Deniz: Thorsten (CC0) 2 Halbtöne höher, danach als Mailbox telefonartig gefiltert (im Schnitt).
# Je Zeile 2 Versuche; Auswahl und Prüfung (Whisper, Grundfrequenz) macht stimmen_pruefen.py.
import os, subprocess, sys
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ref, ziel = sys.argv[1], sys.argv[2]
n_v = int(sys.argv[3]) if len(sys.argv) > 3 else 2; nur = set(sys.argv[4:])
os.makedirs(ziel, exist_ok=True)
def verschoben(src, dst, halbton):
    if not os.path.exists(dst):
        f = 2 ** (halbton / 12)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'rubberband=pitch={f:.4f}:formant=preserved', dst], check=True)
    return dst
R = {'yasmin': f'{ref}/ref_yasmin_kerstin.wav',
     'selma': verschoben(f'{ref}/ref_yasmin_kerstin.wav', f'{ziel}/ref_selma.wav', -2.5),
     'deniz': verschoben(f'{ref}/ref_behr_thorsten.wav', f'{ziel}/ref_deniz.wav', 2.0)}
ZEILEN = [   # (Datei, Figur, Text für die Stimme; Zahlen ausgeschrieben, „Denies“ = Aussprache von Deniz, sonst liest die Stimme „Denitz“)
    ('d1', 'deniz', 'Hier ist Deniz. Sprich nach dem Piep. Oder lass es.'),
    ('y4', 'yasmin', 'Denies. Ruf mich an. Sofort.'),
    ('y5', 'yasmin', 'Denies?'),
    ('s1', 'selma', 'Was machst du in seinem Zimmer?'),
    ('y6', 'yasmin', 'Wo war Denies heute Nacht, Mama?'),
    ('s2', 'selma', 'Bei mir. In der Klinik. Die ganze Nacht.'),
    ('y7', 'yasmin', 'Sein Laptop war um drei Uhr zwölf hier online.'),
    ('s3', 'selma', 'Dann irrt sich der Laptop.'),
    ('y8', 'yasmin', 'Mama. Sieh mich an.'),
    ('s4', 'selma', 'Ich hatte eine lange Nacht. Lass mich.'),
]
m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
for name, wer, text in ZEILEN:
    if nur and name not in nur: continue
    for v in range(1, n_v + 1):
        out = f'{ziel}/{name}_v{v}.wav'
        if os.path.exists(out): continue
        wav = m.generate(text, language_id='de', audio_prompt_path=R[wer])
        ta.save(out, wav, m.sr)
        print(out.rsplit('/', 1)[-1], flush=True)
