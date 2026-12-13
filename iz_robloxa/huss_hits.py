"""Find the 3 hit onsets in the HUSS clip -> voice/huss_hits.json"""
import json, os, subprocess, sys
import numpy as np, imageio_ffmpeg
root = sys.argv[1]
pcm = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', os.path.join(root, 'huss_huss_huss.wav'), '-ac', '1', '-ar', '44100', '-f', 's16le', '-'], capture_output=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
win = 441
rms = np.array([np.sqrt(np.mean(a[i:i + win] ** 2)) for i in range(0, len(a) - win, win)])
print('dur', round(len(a) / 44100, 3), 'peak rms', round(float(rms.max()), 3))
print(' '.join(f'{v:.2f}' for v in rms))
thr = rms.max() * 0.35
on = [i for i in range(1, len(rms)) if rms[i] >= thr and rms[i - 1] < thr]
hits = [round(i * win / 44100, 3) for i in on]
print('hits', hits)
if len(hits) == 3:
    json.dump(hits, open(os.path.join(root, 'voice', 'huss_hits.json'), 'w'))
