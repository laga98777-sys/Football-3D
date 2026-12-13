# python run\s_prevsheet.py <video.mp4> [fps=5] [t0] [t1] -> prev\s\pv_<n>.jpg : frames of the video in order, with time and shot number
import os, sys, glob, subprocess, shutil
from PIL import Image, ImageDraw
import imageio_ffmpeg
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
v = sys.argv[1]
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 999.0
CUTS = [0.00, 1.36, 2.56, 3.64, 4.72, 6.34, 7.54, 8.78, 10.20, 11.16, 12.34, 13.20, 14.58, 15.54, 16.66, 17.50, 18.54, 19.68, 20.58,
        21.72, 23.16, 24.36, 25.54, 27.04, 28.32, 29.30, 30.68, 31.84, 33.42, 34.14, 35.20, 35.76, 37.12, 38.40, 39.68, 40.70,
        41.60, 42.20, 43.58, 44.70, 45.70, 46.28, 47.42, 48.54, 49.20, 50.00, 50.60, 51.34, 52.10, 53.36, 54.44, 55.80, 57.02,
        57.92, 58.96, 60.28, 61.04, 61.92, 62.60]
tmp = os.path.join(B, 'prev', 'al', '_pv'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
cw = int(sys.argv[5]) if len(sys.argv) > 5 else 200
ch = cw * 16 // 9
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-ss', str(t0), '-to', str(t1), '-i', v, '-vf', 'fps=%g,scale=%d:%d' % (fps, cw, ch),
                '-q:v', '3', os.path.join(tmp, 'f%04d.jpg')], check=True)
fs = sorted(glob.glob(os.path.join(tmp, '*.jpg')))
cols, rows = 1600 // cw, 5
per = cols * rows
for old in glob.glob(os.path.join(B, 'prev', 'al', 'pv_*.jpg')):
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
    out = os.path.join(B, 'prev', 'al', 'pv_%02d.jpg' % (n // per + 1))
    sh.save(out, quality=85); print(out, sh.size)
shutil.rmtree(tmp, ignore_errors=True)
