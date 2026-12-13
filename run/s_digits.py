# python run/s_digits.py -> lib/digits/<n>.npy : back numbers as masks (140 x 115, rotated 180 like the back panel in the texture)
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
os.makedirs(os.path.join(B, 'lib', 'digits'), exist_ok=True)
W_, H_ = 115, 140
for n in range(1, 17):
    s = str(n)
    f = ImageFont.truetype(os.path.join(B, 'lib', 'Anton.ttf'), 96 if len(s) == 1 else 84)
    im = Image.new('L', (W_, H_), 0)
    d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), s, font=f)
    d.text(((W_ - (bb[2] - bb[0])) / 2 - bb[0], (H_ - (bb[3] - bb[1])) / 2 - bb[1]), s, fill=255, font=f)
    np.save(os.path.join(B, 'lib', 'digits', '%d.npy' % n), np.asarray(im.rotate(180), np.float32) / 255.0)
print('ok')
