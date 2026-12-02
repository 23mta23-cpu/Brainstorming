# Entfernt ein Marken-Logo an fester Stelle aus allen Bildern eines Clips (Inpainting aus der Umgebung).
#   python -I logo_weg.py in.mp4 out.mp4 cx cy rx ry      (Ellipse in Pixeln des Clips)
import sys, subprocess, cv2, numpy as np
inp, out = sys.argv[1], sys.argv[2]; cx, cy, rx, ry = map(int, sys.argv[3:7])
c = cv2.VideoCapture(inp); fps = c.get(cv2.CAP_PROP_FPS) or 24; fr = []
while True:
    ok, f = c.read()
    if not ok: break
    fr.append(f)
h, w = fr[0].shape[:2]
mk = np.zeros((h, w), np.uint8); cv2.ellipse(mk, (cx, cy), (rx, ry), 0, 0, 360, 255, -1)
res = [cv2.inpaint(f, mk, 9, cv2.INPAINT_TELEA) for f in fr]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
                '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out], input=np.stack(res).tobytes(), check=True)
print('ok', len(res), 'Bilder')
