"""Vrijeme svake rijeci u glasu (iz Roblox align.py, faster-whisper) -> rez tacno na rijec.

  python rijeci.py <ime>

Ulaz:  glas/<ime>.wav (ili <ime>_mix.wav) + videi/<ime>/scenarij.txt
Izlaz: glas/<ime>_timing.json  = {duration, wpm, sentences[...], words[{w,start,end,s}]}
       Ako timing vec postoji, recenice OSTAJU iste (stari je sacuvan kao .bak), samo se dodaju rijeci.
Treba jednom:  pip install faster-whisper imageio-ffmpeg"""
import difflib, json, os, re, shutil, sys
from _ff import BASE, pcm, dur, script_sentences

ime = sys.argv[1]
G = os.path.join(BASE, 'glas')
wav = next(p for p in (os.path.join(G, ime + '.wav'), os.path.join(G, ime + '_mix.wav')) if os.path.exists(p))
sents = script_sentences(ime)
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())

from faster_whisper import WhisperModel
m = WhisperModel(os.environ.get('WMODEL','base.en'), device='cpu', compute_type='int8')
segs, _ = m.transcribe(pcm(wav), word_timestamps=True, language='en', vad_filter=False,
                       initial_prompt=None, condition_on_previous_text=False)
heard = [{'w': w.word.strip(), 'start': round(w.start, 3), 'end': round(w.end, 3)} for s in segs for w in s.words]

# poravnaj ono sto je cuto sa scenarijem -> svaka rijec dobije broj recenice
script = [(norm(w), i + 1) for i, s in enumerate(sents) for w in s.split() if norm(w)]
sm = difflib.SequenceMatcher(None, [x[0] for x in script], [norm(h['w']) for h in heard], autojunk=False)
sid = [None] * len(heard)
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        sid[blk.b + k] = script[blk.a + k][1]
last = 1
for k in range(len(heard)):                       # rijeci koje se ne poklapaju naslijede recenicu prije sebe
    sid[k] = sid[k] or last
    last = sid[k]
    heard[k]['s'] = sid[k]
match = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(script))

D = round(dur(wav), 3)
tp = os.path.join(G, ime + '_timing.json')
if os.path.exists(tp):
    old = json.load(open(tp, encoding='utf-8'))
    shutil.copy(tp, tp + '.bak')
    old['words'] = heard
    T = old
else:
    out = []
    for i, s in enumerate(sents, 1):
        ws = [h for h in heard if h['s'] == i]
        if ws:
            out.append({'i': i, 'start': ws[0]['start'], 'end': ws[-1]['end'], 'text': s})
    for a, b in zip(out, out[1:]):                # bez rupa: recenica traje do pocetka sljedece
        a['end'] = b['start']
    if out:
        out[0]['start'] = 0.0; out[-1]['end'] = D
    T = {'duration': D, 'wpm': round(len(script) / D * 60, 1), 'sentences': out, 'words': heard}
json.dump(T, open(tp, 'w', encoding='utf-8'), indent=1)
print('%d rijeci, %d recenica, poklapanje sa scenarijem %.0f %% -> %s' % (len(heard), len(T['sentences']), match * 100, tp))
if match < 0.85:
    print('PAZNJA: glas se slabo poklapa sa scenarijem - provjeri scenarij.txt')

