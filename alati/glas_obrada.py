"""Obrada glasa (iz Roblox voice_proc.py, bez dubokog glasa i HUSS-a):
izbaci tisine, ubrza/uspori na tacno 250 wpm, izjednaci glasnocu za TikTok (-14 LUFS).

  python glas_obrada.py <ime> [ulaz.mp3] [--wpm 250]

Ulaz:  glas/<ime>_v4_raw.mp3 (ako nije zadan drugi)   + videi/<ime>/scenarij.txt (za broj rijeci)
Izlaz: glas/<ime>.wav   i ispise koliko je tisina ostalo (treba 0)."""
import os, re, sys
from _ff import BASE, run, dur, script_sentences

_av = sys.argv[1:]
a = [x for k, x in enumerate(_av) if not x.startswith('--') and not (k and _av[k - 1] == '--wpm')]
ime = a[0]
src = a[1] if len(a) > 1 else os.path.join(BASE, 'glas', ime + '_v4_raw.mp3')
target = float(sys.argv[sys.argv.index('--wpm') + 1]) if '--wpm' in sys.argv else 250.0
G = os.path.join(BASE, 'glas')

TIGHT = ('silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.02,'
         'areverse,silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.03,areverse,'
         'silenceremove=stop_periods=-1:stop_duration=0.1:stop_threshold=-38dB:stop_silence=0.07')

tight = os.path.join(G, ime + '_tight.wav')
run(['-i', src, '-af', 'aresample=44100,' + TIGHT, '-ac', '1', '-ar', '44100', tight])
words = sum(len(s.split()) for s in script_sentences(ime))
speech = dur(tight)
wpm = words / speech * 60
tempo = max(0.75, min(1.8, target / wpm))
print('rijeci %d, govor %.2fs = %.0f wpm -> atempo %.3f' % (words, speech, wpm, tempo))

out = os.path.join(G, ime + '.wav')
run(['-i', tight, '-af', 'atempo=%.4f,loudnorm=I=-14:TP=-1.5,aresample=44100' % tempo, '-ac', '1', '-ar', '44100', out])
d = dur(out)
sil = run(['-i', out, '-af', 'silencedetect=noise=-38dB:d=0.25', '-f', 'null', '-'])
print('gotovo: %s  %.2fs  %.0f wpm  tisina > 0.25s: %d' % (out, d, words / d * 60, len(re.findall('silence_start', sil))))
if d < 61:
    print('PAZNJA: krace od 61 s - ne racuna se za monetizaciju!')
os.remove(tight)
