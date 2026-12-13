"""Zajednicko za alate: gdje je ffmpeg, trajanje fajla, citanje zvuka u numpy."""
import os, re, shutil, subprocess, sys

BASE = os.environ.get('F3D_BASE') or os.path.join(os.path.expanduser('~'), 'Videos', 'Fudbal3D')


def ffmpeg():
    p = shutil.which('ffmpeg')
    if p:
        return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit('Nema ffmpeg-a. Pokreni:  pip install imageio-ffmpeg')


FF = ffmpeg()


def run(args):
    r = subprocess.run([FF, '-hide_banner', '-y'] + args, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    return r.stderr


def dur(p):
    e = subprocess.run([FF, '-hide_banner', '-i', p], capture_output=True, text=True).stderr
    h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', e).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def pcm(p, sr=16000):
    import numpy as np
    raw = subprocess.run([FF, '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def script_sentences(ime):
    """Kadrovi iz videi/<ime>/scenarij.txt: jedan red = jedan kadar (kao kod Ali Dia / Blackout).
    Ako je sve u jednom pasusu, dijeli se po tackama."""
    p = os.path.join(BASE, 'videi', ime, 'scenarij.txt')
    lines = [l.strip() for l in open(p, encoding='utf-8-sig').read().splitlines() if l.strip()]
    if len(lines) > 1:
        return lines
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', lines[0] if lines else '') if s.strip()]
