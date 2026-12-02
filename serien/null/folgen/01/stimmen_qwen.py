# Stimmen für Folge 1 mit Qwen3-TTS (Apache 2.0, github.com/QwenLM/Qwen3-TTS), Weg „Voice Design then Clone“ aus der Qwen-Anleitung:
# 1. je Figur eine Referenz aus einer Beschreibung (VoiceDesign-Modell), 2. jede Zeile mit dem Basismodell in genau dieser Stimme.
# Keine echte Person wird geklont: die Referenzen sind selbst entworfene, synthetische Stimmen.
#   <qwenenv>/bin/python -I stimmen_qwen.py <modelle-ordner> <ziel-ordner> [versuche=3] [zeile …]
# Ergebnis: <ziel>/ref_<figur>.wav und <ziel>/<zeile>_v<k>.wav; Auswahl und Prüfung mit stimmen_pruefen.py <ziel>.
import gc, os, sys, time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

torch.set_num_threads(4)
M, ziel = sys.argv[1], sys.argv[2]
n_v = int(sys.argv[3]) if len(sys.argv) > 3 else 3
nur = set(sys.argv[4:])
os.makedirs(ziel, exist_ok=True)
FIGUR = {   # Beschreibung (englisch wie in den Qwen-Beispielen), Referenzsatz
    'yasmin': ('Female, 29 years old, German startup founder. Warm, clear mid-range voice, slightly husky, precise standard German '
               'without accent. Composed and intelligent, with tension under the surface.',
               'Ich habe die Zahlen dreimal geprüft. Irgendetwas stimmt hier nicht, und ich finde heraus, was es ist.'),
    'selma': ('Female, early fifties, senior hospital doctor. Calm, low, slightly husky alto voice, measured pace, controlled and '
              'dignified, tired after a night shift. Standard German without accent.',
              'Die Nacht in der Klinik war lang. Ich bin müde, aber ich weiß genau, was ich tue.'),
    'deniz': ('Male, 19 years old, German student. Relaxed, youthful light baritone, casual and a bit cheeky. '
              'Standard German without accent.',
              'Hey, ich bin es. Ich melde mich später, okay? Mach dir keine Sorgen.'),
    'behr': ('Male, around 60, German investor. Deep, smooth and cultivated baritone, slow and deliberate, polite but cold and '
             'quietly threatening. Standard German without accent.',
             'Geduld ist eine Tugend, Frau Kaya. Aber auch Geduld hat ihren Preis.'),
}
ZEILEN = [   # (Datei, Figur, Text; Zahlen ausgeschrieben)
    ('y1', 'yasmin', 'Das kann nicht sein.'),
    ('b1', 'behr', 'Guten Morgen, Frau Kaya. Ich habe es schon gehört.'),
    ('y2', 'yasmin', 'Woher? Ich weiß es seit zwei Minuten.'),
    ('b2', 'behr', 'Meine Bank überwacht Ihr Konto. Steht im Vertrag.'),
    ('b3', 'behr', 'Sie haben sieben Tage. Dann gehört Fernweg mir.'),
    ('y3', 'yasmin', 'Ich finde das Geld.'),
    ('b4', 'behr', 'Das hoffe ich. Für Ihre Familie.'),
    ('d1', 'deniz', 'Hier ist Deniz. Sprich nach dem Piep. Oder lass es.'),
    ('y4', 'yasmin', 'Deniz. Ruf mich an. Sofort.'),
    ('y5', 'yasmin', 'Deniz?'),
    ('s1', 'selma', 'Was machst du in seinem Zimmer?'),
    ('y6', 'yasmin', 'Wo war Deniz heute Nacht, Mama?'),
    ('s2', 'selma', 'Bei mir. In der Klinik. Die ganze Nacht.'),
    ('y7', 'yasmin', 'Sein Laptop war um drei Uhr zwölf hier online.'),
    ('s3', 'selma', 'Dann irrt sich der Laptop.'),
    ('y8', 'yasmin', 'Mama. Sieh mich an.'),
    ('s4', 'selma', 'Ich hatte eine lange Nacht. Lass mich.'),
]
ZEILEN = [z for z in ZEILEN if not nur or z[0] in nur]
laden = lambda name: Qwen3TTSModel.from_pretrained(os.path.join(M, name), device_map='cpu', dtype=torch.bfloat16, attn_implementation='sdpa')

with torch.inference_mode():
    fehlt = [f for f in dict.fromkeys(w for _, w, _ in ZEILEN) if not os.path.exists(f'{ziel}/ref_{f}.wav')]
    if fehlt:
        t = time.time(); m = laden('qwen3-tts-voicedesign'); print(f'VoiceDesign geladen: {time.time() - t:.0f} s', flush=True)
        for f in fehlt:
            t = time.time(); torch.manual_seed(7)
            wav, sr = m.generate_voice_design(text=FIGUR[f][1], language='German', instruct=FIGUR[f][0])
            sf.write(f'{ziel}/ref_{f}.wav', wav[0], sr)
            print(f'ref_{f}.wav: {len(wav[0]) / sr:.1f} s Ton in {time.time() - t:.0f} s', flush=True)
        del m; gc.collect()
    t = time.time(); m = laden('qwen3-tts-base'); print(f'Basismodell geladen: {time.time() - t:.0f} s', flush=True)
    prompt = {}
    for name, wer, text in ZEILEN:
        if wer not in prompt:
            prompt[wer] = m.create_voice_clone_prompt(ref_audio=f'{ziel}/ref_{wer}.wav', ref_text=FIGUR[wer][1])
        for v in range(1, n_v + 1):
            out = f'{ziel}/{name}_v{v}.wav'
            if os.path.exists(out): continue
            t = time.time(); torch.manual_seed(100 * v + len(name))
            wav, sr = m.generate_voice_clone(text=text, language='German', voice_clone_prompt=prompt[wer], max_new_tokens=600)
            sf.write(out, wav[0], sr)
            print(f'{name}_v{v}.wav: {len(wav[0]) / sr:.1f} s Ton in {time.time() - t:.0f} s', flush=True)
