import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[2], device="cpu", compute_type="int8")
import numpy as np, wave
w=wave.open(sys.argv[1]); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
segs, info = m.transcribe(a, word_timestamps=True, vad_filter=False, beam_size=5)
print("lang", info.language, info.language_probability)
out=[]
for s in segs:
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}")
    out.append({"start":s.start,"end":s.end,"text":s.text,"words":[[w.start,w.end,w.word,round(w.probability,2)] for w in s.words]})
json.dump(out, open(sys.argv[3],"w"), indent=1)
