"""Navijači sa zelene pozadine (ChatGPT list 4x4) -> RGBA atlas + okviri ćelija za sets2.crowd_cards.
python alati\\publika.py publika_01 [4]
ulaz:  lib\\ai_slike\\publika_01.png      izlaz: publika_01_rgba.png, publika_01.json, publika_01_test.png
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'ai_slike')
ime = sys.argv[1]
G = int(sys.argv[2]) if len(sys.argv) > 2 else 4
# ćelije koje se NE koriste (korisnik: u publici samo muškarci), broj = red*4 + kolona, od 0
IZBACI = {'publika_01': {1, 3, 6, 8, 13, 14}}.get(ime, set())
for a in sys.argv[3:]:
    IZBACI |= {int(x) for x in a.split(',') if x}
im = Image.open(os.path.join(D, ime + '.png')).convert('RGB')
A = np.asarray(im).astype(np.float32) / 255.0
r, g, b = A[..., 0], A[..., 1], A[..., 2]
# koliko je piksel "zelen": g iznad max(r, b)
gs = g - np.maximum(r, b)
alpha = 1.0 - np.clip((gs - 0.08) / 0.22, 0, 1)
# despill: zelenu na ivicama spusti na max(r, b)
g2 = np.where(gs > 0, np.maximum(r, b) + 0.15 * gs * alpha, g)
al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
alpha = np.asarray(al).astype(np.float32) / 255.0
out = np.dstack([r, g2, b, alpha])
H, W = alpha.shape
cells = []
cw, ch = W / G, H / G
for j in range(G):
    for i in range(G):
        mx, my = int(cw * 0.04), int(ch * 0.03)             # rub ćelije preskoči (ChatGPT crta linije mreže)
        x0, x1, y0, y1 = int(i * cw) + mx, int((i + 1) * cw) - mx, int(j * ch) + my, int((j + 1) * ch) - my
        sub = alpha[y0:y1, x0:x1] > 0.5
        ys, xs = np.nonzero(sub)
        if len(xs) < 200 or j * G + i in IZBACI:
            continue
        bx0, bx1, by0, by1 = x0 + xs.min() - 2, x0 + xs.max() + 3, y0 + ys.min() - 2, y0 + ys.max() + 3
        # UV: v raste odozdo
        cells.append(dict(uv=[bx0 / W, 1 - by1 / H, bx1 / W, 1 - by0 / H], aspect=(bx1 - bx0) / float(by1 - by0)))
Image.fromarray((out * 255).clip(0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, ime + '_rgba.png'))
json.dump(cells, open(os.path.join(D, ime + '.json'), 'w'), indent=1)
# provjera: na sivoj podlozi
bg = np.ones_like(A) * 0.45
comp = out[..., :3] * out[..., 3:] + bg * (1 - out[..., 3:])
Image.fromarray((comp * 255).astype(np.uint8)).save(os.path.join(D, ime + '_test.png'))
print(ime, W, H, 'celija', len(cells), 'aspekti', [round(c['aspect'], 2) for c in cells])
