import os, sys, glob
from PIL import Image, ImageDraw
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D', 'prev', 'k')
per = int(sys.argv[1]) if len(sys.argv) > 1 else 10
cols = int(sys.argv[2]) if len(sys.argv) > 2 else 5
only = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
fs = sorted(glob.glob(os.path.join(B, 'k[0-9]*.jpg')))
if only:
    fs = [f for f in fs if int(os.path.basename(f)[1:4]) in only]
for old in glob.glob(os.path.join(B, 'sheet_*.jpg')):
    os.remove(old)
for s in range(0, len(fs), per):
    part = fs[s:s + per]
    im0 = Image.open(part[0]); w, h = im0.size
    rows = (len(part) + cols - 1) // cols
    sh = Image.new('RGB', (cols * w, rows * h), (20, 20, 20))
    for k, f in enumerate(part):
        im = Image.open(f).convert('RGB')
        d = ImageDraw.Draw(im); d.rectangle((0, 0, 110, 16), fill=(0, 0, 0)); d.text((3, 2), os.path.basename(f)[1:9], fill=(255, 255, 0))
        sh.paste(im, ((k % cols) * w, (k // cols) * h))
    sh.save(os.path.join(B, 'sheet_%02d.jpg' % (s // per)), quality=88)
print(len(fs), 'images')
