# python run/al_castsheet.py name1,name2,...  -> prev\alcast\sheet_face.jpg, sheet_body.jpg
import os, sys
from PIL import Image
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D', 'prev', 'icast')
names = sys.argv[1].split(',')
for tags, out in ((('f', 's'), 'sheet_face.jpg'), (('b', 'k', 'a'), 'sheet_body.jpg')):
    ims = [[Image.open(os.path.join(B, 'c_%s_%s.jpg' % (n, t))) for n in names] for t in tags]
    w = sum(i.size[0] for i in ims[0]); h = sum(r[0].size[1] for r in ims)
    S = Image.new('RGB', (w, h)); y = 0
    for r in ims:
        x = 0
        for i in r:
            S.paste(i, (x, y)); x += i.size[0]
        y += r[0].size[1]
    S.save(os.path.join(B, out)); print(out, S.size)

