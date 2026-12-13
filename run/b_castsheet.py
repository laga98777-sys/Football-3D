# python run\b_castsheet.py -> prev\bcast\sheet.jpg (lice sprijeda, 3/4, tijelo sprijeda, s ledja za svakog lika)
import os, glob
from PIL import Image
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D', 'prev', 'bcast')
names = sorted(set(os.path.basename(p)[2:-6] for p in glob.glob(os.path.join(B, 'c_*_f.jpg'))))
W, H = 190, 215
sh = Image.new('RGB', (W * 4, H * len(names)), (30, 30, 30))
for r, n in enumerate(names):
    for c, t in enumerate('fsbk'):
        p = os.path.join(B, 'c_%s_%s.jpg' % (n, t))
        if os.path.exists(p):
            im = Image.open(p)
            im.thumbnail((W, H))
            sh.paste(im, (c * W + (W - im.width) // 2, r * H))
sh.save(os.path.join(B, 'sheet.jpg'), quality=88)
print(names)
