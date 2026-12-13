# python run\s_prevsheet.py <video.mp4> [fps=5] [t0] [t1] -> prev\s\pv_<n>.jpg : frames of the video in order, with time and shot number
import os, sys, glob, subprocess, shutil
from PIL import Image, ImageDraw
import imageio_ffmpeg
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
v = sys.argv[1]
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 999.0
CUTS = [0.00, 1.10, 2.28, 3.66, 5.20, 6.82, 8.50, 9.64, 11.48, 12.80, 14.28, 15.66, 17.34, 18.22, 19.30, 20.58, 21.82, 22.84, 23.48,
        24.28, 25.62, 26.78, 28.02, 29.26, 29.92, 30.58, 31.88, 33.46, 35.18, 35.98, 37.12, 38.06, 39.54, 40.40, 41.48, 42.08,
        43.16, 44.14, 44.98, 45.50, 46.08, 46.96, 48.42, 49.62, 50.30, 51.34, 52.10, 53.30, 53.84, 54.44, 55.58, 56.30, 57.44,
        58.42, 59.10, 59.94, 61.36, 62.36, 63.40, 64.52]
tmp = os.path.join(B, 'prev', 'a', '_pv'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
cw = int(sys.argv[5]) if len(sys.argv) > 5 else 200
ch = cw * 16 // 9
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-ss', str(t0), '-to', str(t1), '-i', v, '-vf', 'fps=%g,scale=%d:%d' % (fps, cw, ch),
                '-q:v', '3', os.path.join(tmp, 'f%04d.jpg')], check=True)
fs = sorted(glob.glob(os.path.join(tmp, '*.jpg')))
cols, rows = 1600 // cw, 5
per = cols * rows
for old in glob.glob(os.path.join(B, 'prev', 'a', 'pv_*.jpg')):
    os.remove(old)
for n in range(0, len(fs), per):
    part = fs[n:n + per]
    sh = Image.new('RGB', (cw * cols, ch * ((len(part) + cols - 1) // cols)))
    d = ImageDraw.Draw(sh)
    for i, p in enumerate(part):
        x, y = (i % cols) * cw, (i // cols) * ch
        sh.paste(Image.open(p), (x, y))
        t = t0 + (n + i + 0.5) / fps
        k = max(j for j, c in enumerate(CUTS) if c <= t + 1e-6) + 1
        d.rectangle((x, y, x + 70, y + 12), fill=(0, 0, 0)); d.text((x + 2, y), '%d  %.1fs' % (k, t), fill=(255, 255, 0))
    out = os.path.join(B, 'prev', 'a', 'pv_%02d.jpg' % (n // per + 1))
    sh.save(out, quality=85); print(out, sh.size)
shutil.rmtree(tmp, ignore_errors=True)
