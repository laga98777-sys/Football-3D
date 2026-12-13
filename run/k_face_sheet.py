# python run/k_face_sheet.py harry  ->  prev/kface/usporedba_harry.jpg  (staro | novo gore, 4 izraza dole)
import os, sys
from PIL import Image, ImageDraw, ImageFont
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D', 'prev', 'kface')
who = sys.argv[1]


def font(sz):
    try:
        return ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', sz)
    except Exception:
        return ImageFont.load_default()


def tile(tag, vt, label, size, fs):
    im = Image.open(os.path.join(B, 'kf_%s_%s_%s.jpg' % (who, tag, vt))).convert('RGB').resize(size, Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = font(fs)
    w = d.textlength(label, font=f)
    d.rectangle((0, size[1] - fs - 22, w + 36, size[1]), fill=(0, 0, 0))
    d.text((18, size[1] - fs - 14), label, fill=(255, 255, 255), font=f)
    return im


W, H = 720, 900
top = [tile('old', 'f', 'STARO', (W, H), 40), tile('new', 'f', 'NOVO', (W, H), 40)]
bot = [tile('surprised', 'f', 'iznena\u0111en', (W // 2, H // 2), 24), tile('smile', 'f', 'osmijeh', (W // 2, H // 2), 24),
       tile('angry', 's', 'ljut', (W // 2, H // 2), 24), tile('shout', 's', 'vi\u010de', (W // 2, H // 2), 24)]
G = 6
sh = Image.new('RGB', (W * 2 + G, H + H // 2 + G), (255, 255, 255))
sh.paste(top[0], (0, 0)); sh.paste(top[1], (W + G, 0))
for k, im in enumerate(bot):
    sh.paste(im, (k * (W // 2) + (G if k >= 2 else 0) + (k % 2) * 0, H + G))
out = os.path.join(B, 'usporedba_%s.jpg' % who)
sh.save(out, quality=92)
print(out)
