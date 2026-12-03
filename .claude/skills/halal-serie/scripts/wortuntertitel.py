"""Wort-für-Wort-Untertitel (ASS, 1080x1920) aus einer Dialogspur.

  pip install faster-whisper
  python3 wortuntertitel.py <audio|video> <out.ass> [--lang de] [--akzent Emre,Kemal] [--farbe e8a33d] [--modell small]

Einbrennen (Rubik liegt in ../assets/fonts, libass findet es sonst nicht):
  ffmpeg -i in.mp4 -vf "subtitles=out.ass:fontsdir=<skill>/assets/fonts" -c:a copy out.mp4

Erkannte Wörter gegen script.json prüfen (Namen!) und in der .ass korrigieren.
"""
import argparse
import subprocess
import sys

import numpy as np

KOPF = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Wort,Rubik,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,560,1
Style: Phrase,Rubik,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,2,70,70,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def zeit(s):
    cs = round(s * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ereignisse(woerter, akzent=(), farbe="e8a33d"):
    """woerter: [(start, ende, text)] -> ASS-Dialogzeilen. Kurze Lücken (<0,25 s) werden geschlossen, damit nichts flackert."""
    bgr = farbe[4:6] + farbe[2:4] + farbe[0:2]
    akz = {a.lower() for a in akzent}
    zeilen = []
    for i, (s, e, w) in enumerate(woerter):
        w = w.strip()
        if not w:
            continue
        nxt = woerter[i + 1][0] if i + 1 < len(woerter) else None
        e = max(e, s + 0.12)
        if nxt is not None and nxt - e < 0.25:  # kleine Lücke schließen bzw. Überlappung kappen
            e = max(nxt, s + 0.04)
        txt = w.replace("{", "(").replace("}", ")")
        if w.strip(".,!?…:;\"'").lower() in akz:
            txt = f"{{\\c&H{bgr}&}}{txt}"
        zeilen.append(f"Dialogue: 0,{zeit(s)},{zeit(e)},Wort,,0,0,0,,{txt}")
    return zeilen


def phrasen(woerter, akzent=(), farbe="ffe27a", max_zeichen=22):
    """Kurze Satzteile statt Einzelwörtern (lesbarer): Umbruch nach Satzzeichen, bei Pause > 0,35 s oder > max_zeichen.
    Der ganze Satzteil steht, das gerade gesprochene Wort ist farbig. Namen in akzent bleiben farbig wie in ereignisse()."""
    bgr = farbe[4:6] + farbe[2:4] + farbe[0:2]
    akz = {a.lower() for a in akzent}
    teile, akt = [], []
    for i, (s, e, w) in enumerate(woerter):
        w = w.strip().replace("{", "(").replace("}", ")")
        if not w: continue
        if akt and (len(" ".join(x[2] for x in akt + [(s, e, w)])) > max_zeichen or s - akt[-1][1] > 0.35):
            teile.append(akt); akt = []
        akt.append((s, e, w))
        if w[-1] in ".,!?…:;": teile.append(akt); akt = []
    if akt: teile.append(akt)
    zeilen = []
    for j, t in enumerate(teile):
        ende = t[-1][1] + 0.15
        if j + 1 < len(teile):   # kurze Lücke zum nächsten Satzteil schließen (kein Flackern), sonst nicht überlappen
            nxt = teile[j + 1][0][0]; ende = nxt if nxt - t[-1][1] < 0.6 else min(ende, nxt)
        for k, (s, e, w) in enumerate(t):
            bis = t[k + 1][0] if k + 1 < len(t) else ende
            naechst = t[k + 1][0] if k + 1 < len(t) else teile[j + 1][0][0] if j + 1 < len(teile) else None
            bis = max(bis, s + 0.08)
            if naechst is not None: bis = min(bis, naechst)   # nie überlappen: libass schiebt sonst eine Zeile nach oben (Sprung, gesehen 03.12.2026)
            txt = " ".join((f"{{\\c&H{bgr}&}}{x}{{\\c&HFFFFFF&}}" if m == k else x) for m, (_, _, x) in enumerate(t))
            zeilen.append(f"Dialogue: 0,{zeit(s)},{zeit(bis)},Phrase,,0,0,0,,{txt}")
    return zeilen


def audio(pfad):
    # ponytail: Dekodieren per ffmpeg; PyAV in faster-whisper bricht je nach Version (metadata_errors-TypeError)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", pfad, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("eingabe")
    ap.add_argument("ausgabe")
    ap.add_argument("--lang", default="de")
    ap.add_argument("--akzent", default="")
    ap.add_argument("--farbe", default="e8a33d")
    ap.add_argument("--modell", default="small")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel(a.modell, device="cpu", compute_type="int8").transcribe(
        audio(a.eingabe), language=a.lang, word_timestamps=True)
    woerter = [(w.start, w.end, w.word) for s in segs for w in s.words]
    with open(a.ausgabe, "w", encoding="utf-8") as f:
        f.write(KOPF + "\n".join(ereignisse(woerter, [x for x in a.akzent.split(",") if x], a.farbe)) + "\n")
    print(f"{a.ausgabe}: {len(woerter)} Wörter")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selbsttest"]:
        assert zeit(3661.5) == "1:01:01.50"
        z = ereignisse([(0.0, 0.3, "Hallo"), (0.4, 0.5, "Emre!"), (1.0, 1.02, "ja")], ["emre"], "e8a33d")
        assert z[0].startswith("Dialogue: 0,0:00:00.00,0:00:00.40,"), z[0]       # Lücke 0,1 s geschlossen
        assert "{\\c&H3da3e8&}Emre!" in z[1], z[1]                                # Akzentfarbe als BGR
        assert ",0:00:01.00,0:00:01.12," in z[2], z[2]                            # Mindestdauer 0,12 s
        z = ereignisse([(2.32, 2.32, "hab"), (2.40, 2.52, "doch")])
        assert ",0:00:02.32,0:00:02.40," in z[0], z[0]                            # keine Überlappung
        z = phrasen([(0.0, .2, "Was"), (.25, .4, "machst"), (.45, .5, "du"), (.5, .54, "in"), (.56, .7, "seinem"), (.75, 1.0, "Zimmer?")])
        assert ",0:00:00.45,0:00:00.50," in z[2] and ",0:00:00.50,0:00:00.56," in z[3], z[2:4]   # Mindestdauer ragt nie ins nächste Wort
        print("ok")
    else:
        main()
