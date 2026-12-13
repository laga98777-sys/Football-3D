import os, sys, glob
from PIL import Image, ImageDraw
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D', 'prev', 'scast')
names = sys.argv[1].split(',') if len(sys.argv) > 1 else sorted(set(os.path.basename(p)[3:-6] for p in glob.glob(os.path.join(B, 'c2_*_f.jpg'))))
cw, ch = 380 * 2 + 220 * 2, 430
cols = 2
rows = (len(names) + cols - 1) // cols
sh = Image.new('RGB', (cw * cols, ch * rows))
for i, n in enumerate(names):
    x, y = (i % cols) * cw, (i // cols) * ch
    for j, t in enumerate('fsbk'):
        sh.paste(Image.open(os.path.join(B, 'c2_%s_%s.jpg' % (n, t))), (x + (0, 380, 760, 980)[j], y))
    d = ImageDraw.Draw(sh); d.rectangle((x, y, x + 110, y + 14), fill=(0, 0, 0)); d.text((x + 3, y + 1), n, fill=(255, 255, 0))
out = os.path.join(B, 'sheet2.jpg')
sh.save(out, quality=88)
print(out, sh.size)
