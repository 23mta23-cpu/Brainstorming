"""Pilot NULL F1, Einstellungen 1–9: kostenloser 2D-Weg (SVG-Animation, Gratis-Stimmen, Musik aus Code).

  python3 bauen.py            # alles: Assets, Manifest, Ton, Video, Untertitel, Endmischung
  python3 bauen.py manifest   # nur Zeitplan + Mundkurven (nach neuen Stimmen)
  python3 bauen.py selbsttest

Eingaben:  voices/*.wav (Stimmzeilen, Stille abgeschnitten; nicht im Git)
Ausgaben:  assets/*.png, manifest.json/.js (im Git), out/ (nicht im Git)
Ein Zeitplan (manifest) steuert Bild UND Ton – Mund und Stimme können nicht auseinanderlaufen.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HIER, "../../../../../.claude/skills/halal-serie")
FPS = 30
SR = 44100

# Einstellungen 1–9 aus script.json: (id, Szene, Kadrierung, Sprecher, Stimme, geplante Dauer, Vorlauf, Nachlauf)
SHOTS = [
    (1, "loft", "eyes", "yasmin", "y1", 2.5, 0.7, 0.5),
    (2, "insert", "bank", None, None, 2.0, 0, 0),
    (3, "loft", "yasmin_med", None, None, 1.5, 0, 0),
    (4, "office", "behr_med", "behr", "b1", 4.0, 0.3, 0.4),
    (5, "loft", "yasmin_cu", "yasmin", "y2", 3.2, 0.2, 0.35),
    (6, "office", "behr_cu", "behr", "b2", 3.4, 0.2, 0.35),
    (7, "office", "behr_ecu", "behr", "b3", 3.6, 0.15, 0.35),
    (8, "loft", "yasmin_cu2", "yasmin", "y3", 2.2, 0.2, 0.45),
    (9, "office", "behr_cu2", "behr", "b4", 3.0, 0.2, 0.9),
]
TEXT = {"y1": "Das kann nicht sein.", "b1": "Guten Morgen, Frau Kaya. Ich habe es schon gehört.",
        "y2": "Woher? Ich weiß es seit zwei Minuten.", "b2": "Meine Bank überwacht Ihr Konto. Steht im Vertrag.",
        "b3": "Sie haben sieben Tage. Dann gehört Fernweg mir.", "y3": "Ich finde das Geld.",
        "b4": "Das hoffe ich. Für Ihre Familie."}


def lade(pfad, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", pfad, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def mundkurve(a, sr=SR, fps=FPS):
    """RMS pro Bild -> 0..1; eine Bildlänge Vorlauf (Lippen führen den Ton minimal an)."""
    n = int(math.ceil(len(a) / sr * fps))
    hop = sr / fps
    rms = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) for i in range(n)])
    ref = np.percentile(rms, 92) or 1.0
    k = np.clip((rms / ref - 0.12) / 0.88, 0, 1)
    k = np.convolve(k, [0.25, 0.5, 0.25], mode="same")          # weich, kein Flackern
    return [round(float(x), 2) for x in np.append(k[1:], 0)]      # 1 Bild Vorlauf


def manifest():
    t, shots = 0.0, []
    for sid, szene, kad, sprecher, stimme, plan, vor, nach in SHOTS:
        e = {"id": sid, "szene": szene, "kadrierung": kad, "start": round(t, 3)}
        if stimme:
            a = lade(os.path.join(HIER, "voices", f"{stimme}.wav"))
            d = len(a) / SR
            e.update(sprecher=sprecher, stimme={"datei": f"voices/{stimme}.wav", "start": round(t + vor, 3),
                                                "dauer": round(d, 3), "text": TEXT[stimme]},
                     mund=mundkurve(a))
            dauer = max(plan, vor + d + nach)
        else:
            dauer = plan
        e["dauer"] = round(dauer, 3)
        shots.append(e)
        t += dauer
    m = {"fps": FPS, "breite": 1080, "hoehe": 1920, "dauer": round(t, 3), "shots": shots}
    json.dump(m, open(os.path.join(HIER, "manifest.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(HIER, "manifest.js"), "w").write("window.MANIFEST = " + json.dumps(m, ensure_ascii=False) + ";\n")
    print(f"manifest: {len(shots)} Einstellungen, {t:.2f} s")
    return m


def assets():
    from PIL import Image, ImageDraw, ImageFilter
    os.makedirs(os.path.join(HIER, "assets"), exist_ok=True)
    rng = np.random.default_rng(7)
    # Stadtlichter hinter der Glaswand (Loft, Nacht): zwei Unschärfe-Ebenen
    W, H = 1080, 1400
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for blur, n, rmin, rmax in ((16, 70, 18, 46), (6, 140, 5, 16)):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for _ in range(n):
            x, y = rng.uniform(0, W), rng.uniform(380, 1250) if rng.random() < .8 else rng.uniform(150, 380)
            r = rng.uniform(rmin, rmax)
            col = [(255, 186, 102), (255, 214, 150), (120, 220, 230), (236, 240, 255), (255, 120, 90)][rng.integers(0, 5)]
            d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(rng.uniform(70, 190)),))
        out = Image.alpha_composite(out, lay.filter(ImageFilter.GaussianBlur(blur)))
    out.save(os.path.join(HIER, "assets", "bokeh.png"))
    # Filmkorn-Kachel
    g = (rng.normal(128, 38, (256, 256))).clip(0, 255).astype(np.uint8)
    Image.fromarray(g, "L").convert("RGBA").save(os.path.join(HIER, "assets", "korn.png"))
    print("assets: bokeh.png, korn.png")


def ton(m=None):
    """Dialog nach Manifest + Musik und Geräusche als Code (numpy) -> out/dialog.wav, out/mix.wav."""
    m = m or json.load(open(os.path.join(HIER, "manifest.json")))
    D = m["dauer"] + 0.6
    N = int(D * SR)
    t = np.arange(N) / SR
    rng = np.random.default_rng(3)
    dialog = np.zeros(N, np.float32)
    for s in m["shots"]:
        if "stimme" in s:
            a = lade(os.path.join(HIER, s["stimme"]["datei"]))
            a = a / (np.max(np.abs(a)) + 1e-9) * 0.7
            i = int(s["stimme"]["start"] * SR)
            dialog[i:i + len(a)] += a[:N - i]

    def huelle(n, a=0.005, r=0.2):                     # Attack/Release-Hüllkurve
        e = np.ones(n); na, nr = int(a * SR), int(r * SR)
        e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e

    def saege(f, tt, n=7):                             # dunkle, bandbegrenzte Säge (additiv)
        return sum(np.sin(2 * np.pi * f * k * tt) / k ** 1.6 for k in range(1, n + 1))

    musik = np.zeros(N)
    # Pulsierender Bass auf Achteln (96 bpm), ab 0,4 s; ab Einstellung 4 kräftiger
    achtel = 60 / 96 / 2
    start4 = m["shots"][3]["start"]
    for k in range(int((D - 0.4) / achtel)):
        t0 = 0.4 + k * achtel; i = int(t0 * SR); n = int(0.26 * SR)
        if i + n > N: break
        tt = np.arange(n) / SR
        lvl = 0.16 if t0 < start4 else 0.24
        musik[i:i + n] += lvl * saege(55, tt, 5) * np.exp(-tt * 9)
    # Fläche: a-Moll, ab Einstellung 6 F-Dur-Färbung, langsames Atmen
    start6 = m["shots"][5]["start"]
    for f, ab, bis in ((110, 0, D), (130.81, 0, D), (164.81, 0, start6), (174.61, start6, D)):
        sel = (t >= ab) & (t < bis)
        musik[sel] += 0.035 * saege(f, t[sel], 4) * (0.6 + 0.4 * np.sin(2 * np.pi * t[sel] / 6.0))
    # Spannungsanstieg in den letzten Sekunden + tiefer Schlag am Ende
    ende = m["shots"][-1]["stimme"]["start"] + m["shots"][-1]["stimme"]["dauer"] + 0.25
    sel = (t > ende - 4) & (t < ende)
    musik[sel] += 0.05 * np.sin(2 * np.pi * (220 + 60 * (t[sel] - (ende - 4))) * t[sel]) * ((t[sel] - (ende - 4)) / 4)
    i = int(ende * SR)
    musik[i:] *= np.exp(-np.arange(N - i) / SR * 18)   # Puls und Fläche brechen ab: Stille ...
    n = N - i; tt = np.arange(n) / SR                   # ... nur ein tiefer Schlag bleibt
    musik[i:] += 0.55 * np.sin(2 * np.pi * (70 * np.exp(-tt * 1.2) + 32) * tt) * np.exp(-tt * 2.2)
    fx = np.zeros(N)
    for s in m["shots"]:
        a, b = int(s["start"] * SR), int((s["start"] + s["dauer"]) * SR)
        if s["szene"] == "loft":                        # Server-Lüfter + Netzbrummen
            rausch = np.convolve(rng.normal(0, 1, b - a), np.ones(40) / 40, mode="same")
            fx[a:b] += 0.05 * rausch + 0.012 * np.sin(2 * np.pi * 50 * t[a:b])
        if s["szene"] == "office":                      # Luft, Stadt weit weg
            fx[a:b] += 0.035 * np.convolve(rng.normal(0, 1, b - a), np.ones(120) / 120, mode="same") * 4
        if s["kadrierung"] == "bank":                   # Warnton
            for k, f in enumerate((880, 660, 880)):
                i = a + int((0.1 + 0.16 * k) * SR); n = int(0.11 * SR)
                fx[i:i + n] += 0.22 * np.sin(2 * np.pi * f * np.arange(n) / SR) * huelle(n, 0.003, 0.03)
        if s["kadrierung"] == "yasmin_med":             # Handy vibriert
            for k in range(3):
                i = a + int((0.05 + 0.45 * k) * SR); n = int(0.32 * SR); tt = np.arange(n) / SR
                fx[i:i + n] += 0.2 * np.sign(np.sin(2 * np.pi * 150 * tt)) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * tt)) * huelle(n, 0.01, 0.04)
    # Musik unter Dialog absenken (Sidechain, ca. -12 dB)
    env = np.convolve(np.abs(dialog), np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
    duck = 1 - 0.75 * np.clip(env / 0.05, 0, 1)
    duck = np.convolve(duck, np.ones(int(0.12 * SR)) / int(0.12 * SR), mode="same")
    mix = dialog + (musik * duck + fx * (0.6 + 0.4 * duck)) * 0.9
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    os.makedirs(os.path.join(HIER, "out"), exist_ok=True)
    for name, x in (("dialog", dialog), ("mix", mix)):
        pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        os.path.join(HIER, "out", f"{name}.wav")], input=pcm, check=True)
    print(f"ton: out/dialog.wav, out/mix.wav ({D:.1f} s)")


def untertitel(m=None):
    """Wortzeiten per faster-whisper je Zeile, Schreibweise aus dem Drehbuch (z. B. 'Ihr' statt 'ihr')."""
    sys.path.insert(0, os.path.join(SKILL, "scripts"))
    from wortuntertitel import KOPF, ereignisse
    from faster_whisper import WhisperModel
    m = m or json.load(open(os.path.join(HIER, "manifest.json")))
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    woerter = []
    for s in m["shots"]:
        if "stimme" not in s:
            continue
        a = lade(os.path.join(HIER, s["stimme"]["datei"]), 16000)
        segs, _ = wm.transcribe(a, language="de", word_timestamps=True)
        ws = [(w.start, w.end, w.word.strip()) for g in segs for w in g.words]
        soll = s["stimme"]["text"].split()
        if len(ws) == len(soll):
            ws = [(a0, b0, wort) for (a0, b0, _), wort in zip(ws, soll)]
        else:
            print(f"  Achtung Einstellung {s['id']}: {len(ws)} erkannte vs. {len(soll)} Drehbuch-Wörter -> erkannte Wörter bleiben")
        woerter += [(s["stimme"]["start"] + a0, s["stimme"]["start"] + b0, w) for a0, b0, w in ws]
    pfad = os.path.join(HIER, "out", "untertitel.ass")
    open(pfad, "w", encoding="utf-8").write(KOPF + "\n".join(ereignisse(woerter, ["Fernweg", "Kaya", "sieben"])) + "\n")
    print(f"untertitel: {len(woerter)} Wörter -> out/untertitel.ass")


def endmischung(video="video.mp4", ziel="pilot_f1.mp4"):
    fonts = os.path.join(SKILL, "assets", "fonts")
    o = lambda n: os.path.join(HIER, "out", n)
    # Lautheit in zwei Durchgängen (ein Durchgang lag bei -15,2 statt -14 LUFS)
    mess = subprocess.run(["ffmpeg", "-hide_banner", "-i", o("mix.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(mess[mess.rindex("{"):mess.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", o(video), "-i", o("mix.wav"),
                    "-vf", f"subtitles={o('untertitel.ass')}:fontsdir={fonts}",
                    "-af", ln, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", "-shortest", o(ziel)], check=True)
    print(f"fertig: out/{ziel}")


if __name__ == "__main__":
    arg = sys.argv[1:]
    if arg == ["selbsttest"]:
        k = mundkurve(np.concatenate([np.zeros(SR // 2), 0.3 * np.sin(np.arange(SR) * 0.05), np.zeros(SR // 2)]).astype(np.float32))
        assert len(k) == 2 * FPS and max(k) > 0.8 and k[3] == 0 and k[-3] == 0, k
        print("ok")
    elif arg == ["manifest"]:
        manifest()
    elif arg == ["assets"]:
        assets()
    elif arg == ["ton"]:
        ton(); untertitel()
    elif arg[:1] == ["ende"]:
        endmischung(*arg[1:3])   # optional: ende video_flux.mp4 pilot_f1_flux.mp4
    else:
        assets(); m = manifest(); ton(m); untertitel(m)
        subprocess.run(["node", os.path.join(SKILL, "scripts", "export-mp4.cjs"), os.path.join(HIER, "scene.html"),
                        os.path.join(HIER, "out", "video.mp4"), str(FPS)], check=True)
        endmischung()
