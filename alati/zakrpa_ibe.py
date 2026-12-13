"""Zamjena dvije recenice s imenom u glas/ibe.wav (iz ibe_prvi.wav + ibe_ime_raw.mp3).
Trajanje svake recenice ostaje isto, pa timing ostaje isti."""
import os, subprocess, wave
import numpy as np
from _ff import BASE, FF, pcm

SR = 44100
G = os.path.join(BASE, 'glas')
org = pcm(os.path.join(G, 'ibe_prvi.wav'), SR)
pat = pcm(os.path.join(G, 'ibe_ime_raw.mp3'), SR)


def env(x, win=0.02):
    n = int(win * SR)
    return np.sqrt(np.convolve(x * x, np.ones(n) / n, 'same'))


def quiet(x, t, r=0.15):
    """najtise mjesto oko t (s)"""
    e = env(x)
    a, b = max(0, int((t - r) * SR)), min(len(x), int((t + r) * SR))
    return a + int(np.argmin(e[a:b]))


def trim(x, thr=0.012):
    e = env(x, 0.01)
    idx = np.where(e > thr)[0]
    return x[max(0, idx[0] - int(0.015 * SR)): idx[-1] + int(0.04 * SR)]


# zakrpa: najduza tisina u sredini dijeli dvije recenice
e = env(pat, 0.03)
sil = e < 0.01
best, cur, bs = 0, 0, 0
lo, hi = int(2.0 * SR), len(pat) - int(1.0 * SR)
for i in range(lo, hi):
    if sil[i]:
        cur += 1
        if cur > best:
            best, bs = cur, i - cur + 1
    else:
        cur = 0
mid = bs + best // 2
def tight(x):
    ti, to = os.path.join(G, '_t_in.wav'), os.path.join(G, '_t_out.wav')
    w = wave.open(ti, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run([FF, '-v', 'error', '-y', '-i', ti, '-af', 'silenceremove=stop_periods=-1:stop_duration=0.1:stop_threshold=-38dB:stop_silence=0.07', to], check=True)
    y = pcm(to, SR); os.remove(ti); os.remove(to)
    return y
p1, p2 = trim(tight(trim(pat[:mid]))), trim(tight(trim(pat[mid:])))
print('zakrpa %.2fs, tisina %.2fs na %.2fs -> dijelovi %.2fs i %.2fs' % (len(pat) / SR, best / SR, bs / SR, len(p1) / SR, len(p2) / SR))

c1 = quiet(org, 5.25, 0.14)                 # kraj recenice 1
a22 = quiet(org, 54.45, 0.12)               # pocetak 22
b22 = quiet(org, 55.86, 0.10)               # kraj 22
print('rezovi u originalu: %.3f  %.3f  %.3f' % (c1 / SR, a22 / SR, b22 / SR))


def fit(p, n, ref, tag):
    """ubrzaj p na n uzoraka i izjednaci glasnocu s ref"""
    tmp_i, tmp_o = os.path.join(G, '_p_in.wav'), os.path.join(G, '_p_out.wav')
    w = wave.open(tmp_i, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(p, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    tempo = len(p) / n
    print('%s: %.2fs -> %.2fs, atempo %.3f' % (tag, len(p) / SR, n / SR, tempo))
    subprocess.run([FF, '-v', 'error', '-y', '-i', tmp_i, '-af', 'atempo=%.5f' % tempo, '-ar', str(SR), '-ac', '1', tmp_o], check=True)
    q = pcm(tmp_o, SR)
    os.remove(tmp_i); os.remove(tmp_o)
    q = np.resize(q, n) if len(q) >= n else np.concatenate([q, np.zeros(n - len(q), np.float32)])
    rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 0.02] ** 2))
    q = q * (rms(ref) / rms(q))
    q = np.tanh(q / 0.8) * 0.8 if np.abs(q).max() > 0.84 else q
    print('   vrh zakrpe %.2f, vrh originala %.2f' % (np.abs(q).max(), np.abs(ref).max()))
    f = int(0.008 * SR)
    q[:f] *= np.linspace(0, 1, f); q[-f:] *= np.linspace(1, 0, f)
    return q.astype(np.float32)


n22 = int(len(p2) / (len(p1) / c1))            # isti tempo kao recenica 1
out = np.concatenate([fit(p1, c1, org[:c1], 'recenica 1'), org[c1:a22], fit(p2, n22, org[a22:b22], 'recenica 22'), org[b22:]])
pk = np.abs(out).max()

w = wave.open(os.path.join(G, 'ibe.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print('gotovo %.2fs, vrh %.2f' % (len(out) / SR, pk))


