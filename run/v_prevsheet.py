# python run\s_prevsheet.py <video.mp4> [fps=5] [t0] [t1] -> prev\s\pv_<n>.jpg : frames of the video in order, with time and shot number
import os, sys, glob, subprocess, shutil
from PIL import Image, ImageDraw
import imageio_ffmpeg
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
v = sys.argv[1]
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 999.0
CUTS = [0.00, 1.52, 3.28, 4.08, 5.94, 7.24, 9.52, 10.94, 12.50, 13.98, 15.00, 16.94, 18.50, 19.66, 20.96, 22.32, 23.86, 24.94, 26.06,
        27.00, 28.00, 29.00, 29.90, 30.76, 32.04, 32.80, 33.60, 34.36, 35.32, 36.28, 36.98, 38.12, 39.52, 40.38, 41.28, 42.24,
        42.78, 44.12, 45.62, 46.74, 48.16, 49.80, 51.00, 51.64, 52.82, 53.46, 54.14, 54.92, 56.50, 57.50, 58.74, 59.70, 60.62,
        62.28, 63.50, 64.62, 65.48, 66.36, 67.20, 67.92]
tmp = os.path.join(B, 'prev', 'v', '_pv'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
cw = int(sys.argv[5]) if len(sys.argv) > 5 else 200
ch = cw * 16 // 9
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-ss', str(t0), '-to', str(t1), '-i', v, '-vf', 'fps=%g,scale=%d:%d' % (fps, cw, ch),
                '-q:v', '3', os.path.join(tmp, 'f%04d.jpg')], check=True)
fs = sorted(glob.glob(os.path.join(tmp, '*.jpg')))
cols, rows = 1600 // cw, 5
per = cols * rows
for old in glob.glob(os.path.join(B, 'prev', 'v', 'pv_*.jpg')):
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
    out = os.path.join(B, 'prev', 'v', 'pv_%02d.jpg' % (n // per + 1))
    sh.save(out, quality=85); print(out, sh.size)
shutil.rmtree(tmp, ignore_errors=True)
