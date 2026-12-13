"""Napravi tihe whoosh/swish efekte (sinteza, bez licenci) u sfx\\.   python sfx_napravi.py"""
import os, wave
import numpy as np
from _ff import BASE

SR = 44100
rng = np.random.default_rng(7)


def bandsweep(n, f0, f1, q=0.35):
    """Bijeli sum kroz pojasni filter ciji centar klizi f0 -> f1 (STFT maska)."""
    x = rng.standard_normal(n)
    win, hop = 2048, 512
    out = np.zeros(n + win)
    norm = np.zeros(n + win)
    w = np.hanning(win)
    freqs = np.fft.rfftfreq(win, 1 / SR)
    frames = range(0, n - win, hop)
    total = max(1, len(frames) - 1)
    for k, i in enumerate(frames):
        t = k / total
        fc = f0 * (f1 / f0) ** t
        m = np.exp(-0.5 * (np.log(np.maximum(freqs, 1) / fc) / q) ** 2)
        seg = np.fft.irfft(np.fft.rfft(x[i:i + win] * w) * m)
        out[i:i + win] += seg * w
        norm[i:i + win] += w * w
    return out[:n] / np.maximum(norm[:n], 1e-3)


def env(n, peak_at):
    t = np.linspace(0, 1, n)
    a = np.where(t < peak_at, (t / peak_at) ** 2.2, ((1 - t) / (1 - peak_at)) ** 1.6)
    return a


def save(name, y):
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.7
    st = np.stack([y, y], 1)
    p = os.path.join(BASE, 'sfx', name)
    with wave.open(p, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((st * 32767).astype(np.int16).tobytes())
    print(p)


n = int(0.55 * SR)
save('whoosh1.wav', bandsweep(n, 300, 2400) * env(n, 0.62))
n = int(0.32 * SR)
save('swish1.wav', bandsweep(n, 1500, 6000, 0.3) * env(n, 0.55))
n = int(0.8 * SR)
save('whoosh_low.wav', bandsweep(n, 120, 900, 0.45) * env(n, 0.7))
