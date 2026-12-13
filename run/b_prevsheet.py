# python run\s_prevsheet.py <video.mp4> [fps=5] [t0] [t1] -> prev\s\pv_<n>.jpg : frames of the video in order, with time and shot number
import os, sys, glob, subprocess, shutil
from PIL import Image, ImageDraw
import imageio_ffmpeg
B = os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')
v = sys.argv[1]
fps = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 999.0
CUTS = [0.00, 1.08, 2.40, 3.66, 4.88, 6.16, 7.34, 8.60, 10.16, 11.50, 12.68, 13.74, 15.42, 16.92, 17.72, 19.12, 20.90, 21.94, 23.08,
        24.54, 26.20, 27.94, 29.40, 30.52, 31.30, 32.40, 33.46, 34.46, 35.60, 37.10, 38.16, 39.50, 40.60, 41.64, 42.30, 43.46,
        44.20, 45.30, 46.30, 47.74, 49.10, 50.64, 51.76, 53.40, 54.74, 56.30, 57.50, 58.22, 59.34, 60.60, 62.10, 62.90, 63.90,
        64.86, 65.92, 67.12, 68.06, 69.26, 70.34, 71.56, 72.62, 73.52, 74.42, 76.30, 76.88, 78.40, 79.64]
tmp = os.path.join(B, 'prev', 'b', '_pv'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
cw = int(sys.argv[5]) if len(sys.argv) > 5 else 200
ch = cw * 16 // 9
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-ss', str(t0), '-to', str(t1), '-i', v, '-vf', 'fps=%g,scale=%d:%d' % (fps, cw, ch),
                '-q:v', '3', os.path.join(tmp, 'f%04d.jpg')], check=True)
fs = sorted(glob.glob(os.path.join(tmp, '*.jpg')))
cols, rows = 1600 // cw, 5
per = cols * rows
for old in glob.glob(os.path.join(B, 'prev', 'b', 'pv_*.jpg')):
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
    out = os.path.join(B, 'prev', 'b', 'pv_%02d.jpg' % (n // per + 1))
    sh.save(out, quality=85); print(out, sh.size)
shutil.rmtree(tmp, ignore_errors=True)
