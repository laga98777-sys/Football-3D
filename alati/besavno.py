"""Teksture iz ChatGPT-a nisu sigurno bešavne. Ovo ih pravi bešavnim:
slika se pomakne za pola (ivice dođu u sredinu) i pretopi s originalom kroz meku masku,
pa su ivice iz sredine pomaknute slike = savršeno se nastavljaju.
Upotreba: python alati\\besavno.py tex_trava tex_dres tex_koza
Rezultat: lib\\ai_slike\\<ime>_s.png  (+ <ime>_s_test.png: 2x2 ponavljanje za provjeru)
"""
import sys, os
import numpy as np
from PIL import Image

D = os.path.join(os.path.dirname(__file__), '..', 'lib', 'ai_slike')

for ime in sys.argv[1:]:
    A = np.asarray(Image.open(os.path.join(D, ime + '.png')).convert('RGB')).astype(np.float32)
    h, w = A.shape[:2]
    n = min(h, w)
    A = A[(h - n) // 2:(h - n) // 2 + n, (w - n) // 2:(w - n) // 2 + n]
    R = np.roll(A, (n // 2, n // 2), axis=(0, 1))
    t = np.linspace(-1, 1, n)
    m1 = np.clip((1 - np.abs(t)) / 0.35, 0, 1)            # 1 u sredini, 0 na ivicama
    m1 = m1 * m1 * (3 - 2 * m1)
    M = np.minimum.outer(m1, m1)[..., None]
    # pretapanje uz izjednačen kontrast (da se u zoni miješanja ne izgubi detalj)
    mu = A.mean((0, 1))
    S = M * A + (1 - M) * R
    k = 1 / np.sqrt(M ** 2 + (1 - M) ** 2)
    S = mu + (S - mu) * k
    S = np.clip(S, 0, 255).astype(np.uint8)
    out = os.path.join(D, ime + '_s.png')
    Image.fromarray(S).save(out)
    Image.fromarray(np.tile(S, (2, 2, 1))).resize((n, n)).save(os.path.join(D, ime + '_s_test.png'))
    print(out, n)
