# python alati\uporedba.py <skica> <set>  ->  prev\svijet\uporedba_<set>.jpg (skica + 3 rendera iz sv2_test)
import sys, os
from PIL import Image
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
sk, ime = sys.argv[1], sys.argv[2]
ims = [Image.open(os.path.join(B, 'prev', 'svijet', '3d_%s_c_%d.jpg' % (ime, n))) for n in range(3)]
h = ims[0].height
s = Image.open(os.path.join(B, 'lib', 'ai_slike', sk + '.png')).convert('RGB')
s = s.resize((int(s.width * h / s.height), h))
ims = [s] + ims
c = Image.new('RGB', (sum(i.width for i in ims), h))
x = 0
for i in ims:
    c.paste(i, (x, 0)); x += i.width
c.save(os.path.join(B, 'prev', 'svijet', 'uporedba_%s.jpg' % ime), quality=90)
print('ok', ime)
