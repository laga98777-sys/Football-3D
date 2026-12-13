# python run\s_sheet.py [a-b | 1,4,22] [cols] [cellw] [clean] -> prev\s\sheet_<tag>.jpg : stills of the Steve video with the shot number
import os, sys, glob
from PIL import Image, ImageDraw
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D', 'prev', 'al')
arg = sys.argv[1] if len(sys.argv) > 1 else '1-99'
cols = int(sys.argv[2]) if len(sys.argv) > 2 else 6
cw = int(sys.argv[3]) if len(sys.argv) > 3 else 324
if '-' in arg:
    a, b = arg.split('-'); want = set(range(int(a), int(b) + 1))
else:
    want = set(int(x) for x in arg.split(','))
fs = []
for p in sorted(glob.glob(os.path.join(B, 'al[0-9][0-9][0-9]_*.jpg'))):
    n = os.path.basename(p)
    if int(n[2:5]) in want:
        fs.append(p)
ch = cw * 16 // 9
rows = (len(fs) + cols - 1) // cols
sh = Image.new('RGB', (cw * cols, ch * rows))
for i, p in enumerate(fs):
    im = Image.open(p).resize((cw, ch), Image.LANCZOS)
    x, y = (i % cols) * cw, (i // cols) * ch
    sh.paste(im, (x, y))
    d = ImageDraw.Draw(sh); n = os.path.basename(p)[1:-4]
    d.rectangle((x, y, x + 62, y + 13), fill=(0, 0, 0)); d.text((x + 3, y + 1), n, fill=(255, 255, 0))
out = os.path.join(B, 'sheet_%s.jpg' % arg.replace(',', '_'))
sh.save(out, quality=86)
print(out, sh.size, len(fs))
