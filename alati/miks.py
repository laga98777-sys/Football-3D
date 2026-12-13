"""Whoosh/swish na rezove (iz Roblox huss_hits.py: nadji najglasniju tacku efekta i stavi je TACNO na rez).

  python miks.py <ime>

Ulaz:  glas/<ime>.wav + videi/<ime>/sfx.json, npr.
       [ {"sfx": "whoosh1.wav", "recenica": 4},              <- najjaci dio whoosha pada na pocetak 4. recenice
         {"sfx": "swish2.wav",  "rijec": "rejected"},        <- ...ili na rijec (treba rijeci.py)
         {"sfx": "whoosh1.wav", "t": 31.5, "vol": 0.5} ]     <- ...ili na sekundu
       efekti se traze u sfx\\ ; vol 0-1 (default 0.6) - efekti tiho, glas glavni
Izlaz: glas/<ime>_mix.wav"""
import json, os, sys
import numpy as np
from _ff import BASE, run, pcm

ime = sys.argv[1]
G = os.path.join(BASE, 'glas')
T = json.load(open(os.path.join(G, ime + '_timing.json'), encoding='utf-8'))
cues = json.load(open(os.path.join(BASE, 'videi', ime, 'sfx.json'), encoding='utf-8'))
norm = lambda w: ''.join(c for c in w.lower() if c.isalnum() or c == "'")


def peak(p):
    a = pcm(p, 44100)
    win = 441
    rms = np.array([np.sqrt(np.mean(a[i:i + win] ** 2)) for i in range(0, max(1, len(a) - win), win)])
    return float(np.argmax(rms)) * win / 44100 if len(rms) else 0.0


cmd, filt = ['-i', os.path.join(G, ime + '.wav')], ['[0:a]volume=1.0[a0]']
for n, c in enumerate(cues, 1):
    if 'recenica' in c:
        t = next(s['start'] for s in T['sentences'] if s['i'] == c['recenica'])
    elif 'rijec' in c:
        ts = [w['start'] for w in T.get('words', []) if norm(w['w']) == norm(c['rijec'])]
        if len(ts) < c.get('put', 1):
            sys.exit('rijec "%s" nije u glasu (ili nije pokrenut rijeci.py)' % c['rijec'])
        t = ts[c.get('put', 1) - 1]
    else:
        t = float(c['t'])
    p = os.path.join(BASE, 'sfx', c['sfx'])
    start = max(0.0, t - peak(p))
    cmd += ['-i', p]
    filt.append('[%d:a]aresample=44100,volume=%.2f,adelay=%d|%d[a%d]' % (n, c.get('vol', 0.6), start * 1000, start * 1000, n))
    print('%-14s vrh na %.2fs' % (c['sfx'], t))
k = len(cues) + 1
filt.append(''.join('[a%d]' % i for i in range(k)) + 'amix=inputs=%d:normalize=0:duration=first,alimiter=limit=0.95[out]' % k)
out = os.path.join(G, ime + '_mix.wav')
run(cmd + ['-filter_complex', ';'.join(filt), '-map', '[out]', '-ac', '2', '-ar', '44100', out])
print('gotovo ->', out)
