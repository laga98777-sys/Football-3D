"""Word timings for vo.wav with faster-whisper -> voice/timing.json (words with global times)."""
import json, os, sys
from faster_whisper import WhisperModel
root = sys.argv[1]
V = os.path.join(root, 'voice')
m = WhisperModel('base.en', device='cpu', compute_type='int8')
import subprocess, numpy as np, imageio_ffmpeg
pcm = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', os.path.join(V, 'vo.wav'), '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
segs, _ = m.transcribe(audio, word_timestamps=True, language='en', vad_filter=False,
                       initial_prompt='In this town, everybody goes to university, except me. Huss University. Grandma, mailman, diploma.')
words = []
for s in segs:
    for w in s.words:
        words.append({'w': w.word.strip(), 'start': round(w.start, 3), 'end': round(w.end, 3)})
parts = json.load(open(os.path.join(V, 'parts.json')))
json.dump({'total': parts['total'], 'parts': parts['parts'], 'words': words}, open(os.path.join(V, 'timing.json'), 'w'), indent=0)
print(len(words), 'words')
print(' '.join(f"{w['w']}@{w['start']}" for w in words))
