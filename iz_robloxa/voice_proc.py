"""Voice processing for the HUSS short: tighten silences, deepen, speed to 223 wpm, insert HUSS sound.
Usage: python voice_proc.py <short folder> [huss.wav]
Writes voice/vo.wav (final mix), voice/parts.json (segment + HUSS times)."""
import json, os, re, subprocess, sys
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
root = sys.argv[1]
huss = sys.argv[2] if len(sys.argv) > 2 else None
V = os.path.join(root, 'voice')
SEG_WORDS = [8, 47, 88, 10]   # words per fish part (no HUSS)
TARGET = 223.0

def run(args):
    r = subprocess.run([FF, '-hide_banner', '-y'] + args, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-2000:])
    return r.stderr

def dur(p):
    e = subprocess.run([FF, '-hide_banner', '-i', p], capture_output=True, text=True).stderr
    h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', e).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)

DEEP = ('asetrate=44100*0.73,aresample=44100,atempo=1/0.73,'
        'equalizer=f=125:t=o:w=1:g=9,equalizer=f=800:t=o:w=0.6:g=5,equalizer=f=1250:t=o:w=0.4:g=-12,'
        'equalizer=f=2000:t=o:w=0.5:g=9,equalizer=f=3150:t=o:w=0.6:g=4,highshelf=f=8000:g=2')
TIGHT = ('silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.02,'
         'areverse,silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.03,areverse,'
         'silenceremove=stop_periods=-1:stop_duration=0.1:stop_threshold=-38dB:stop_silence=0.07')

# 1) tight + deep per part (44.1k mono)
tight = []
for i in range(1, 5):
    src, out = os.path.join(V, 'fish', f'0{i}.mp3'), os.path.join(V, f'p{i}_tight.wav')
    run(['-i', src, '-af', f'aresample=44100,{TIGHT},{DEEP}', '-ac', '1', '-ar', '44100', out])
    tight.append(out)
raw = [dur(p) for p in tight]
words = sum(SEG_WORDS)
speech = sum(raw)
tempo = TARGET / (words / speech * 60)          # atempo: >1 faster, <1 slower
tempo = max(0.75, min(1.4, tempo))
print(f'raw speech {speech:.2f}s, {words / speech * 60:.0f} wpm -> atempo {tempo:.3f}')
fin = []
for i, p in enumerate(tight, 1):
    out = os.path.join(V, f'p{i}.wav')
    run(['-i', p, '-af', f'atempo={tempo:.4f}', '-ac', '1', '-ar', '44100', out])
    fin.append(out)

# 2) HUSS clip
if huss:
    hclip = os.path.join(V, 'huss.wav')
    run(['-i', huss, '-ac', '1', '-ar', '44100', hclip])
    hd = dur(hclip)
else:
    hclip, hd = None, 0.74
print('huss clip', round(hd, 3), 's', '(file)' if huss else '(placeholder gap - no file)')

# 3) timeline: part, huss, part, huss ...
t, parts, cmd, filt, idx = 0.0, [], [], [], 0
for i, p in enumerate(fin):
    d = dur(p)
    parts.append({'kind': 'voice', 'n': i + 1, 'start': round(t, 3), 'end': round(t + d, 3)})
    cmd += ['-i', p]; filt.append(f'[{idx}:a]adelay={int(t * 1000)}|{int(t * 1000)}[a{idx}]'); idx += 1
    t += d + 0.04
    parts.append({'kind': 'huss', 'start': round(t, 3), 'end': round(t + hd, 3)})
    if hclip:
        cmd += ['-i', hclip]; filt.append(f'[{idx}:a]adelay={int(t * 1000)}|{int(t * 1000)},volume=1.0[a{idx}]'); idx += 1
    t += hd + 0.04
total = t
labels = ''.join(f'[a{k}]' for k in range(idx))
filt.append(f'{labels}amix=inputs={idx}:normalize=0,apad=whole_dur={total:.3f},loudnorm=I=-14:TP=-1.5,aresample=44100[out]')
vo = os.path.join(V, 'vo.wav')
run(cmd + ['-filter_complex', ';'.join(filt), '-map', '[out]', '-ac', '1', '-ar', '44100', vo])
json.dump({'tempo': tempo, 'total': round(total, 3), 'parts': parts}, open(os.path.join(V, 'parts.json'), 'w'), indent=1)
print('total', round(total, 2), 's')
for p in parts: print(p)
sil = run(['-i', vo, '-af', 'silencedetect=noise=-38dB:d=0.25', '-f', 'null', '-'])
print('silences > 0.25s:', len(re.findall('silence_start', sil)))
