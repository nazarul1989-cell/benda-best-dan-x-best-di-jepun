import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8")
import subprocess, numpy as np
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
audio=np.frombuffer(raw,np.int16).astype(np.float32)/32768
segs, info = m.transcribe(audio, word_timestamps=True, vad_filter=False, beam_size=5, language="ms", initial_prompt="Emm... eh, apa, err... yang, yang pertama. Umm, macam tu la. Shinkansen, 7-Eleven, Lawson, FamilyMart, Gunung Fuji.")
print("lang", info.language, info.language_probability, file=sys.stderr)
out=[]
for s in segs:
    out.append({"start":s.start,"end":s.end,"text":s.text,"words":[{"w":w.word,"s":w.start,"e":w.end} for w in s.words]})
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}")
json.dump(out, open(sys.argv[2],"w"), ensure_ascii=False, indent=1)
