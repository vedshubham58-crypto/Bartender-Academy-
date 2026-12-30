# Kokoro (Apache-2.0) British male blend 50% bm_george, 30% bm_lewis, 20% bm_daniel; one WAV per line
import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("/tmp/kok/kokoro-v1.0.onnx","/tmp/kok/voices-v1.0.bin")
v=0.5*k.get_voice_style("bm_george")+0.3*k.get_voice_style("bm_lewis")+0.2*k.get_voice_style("bm_daniel")
lines=json.load(open(sys.argv[1])); out=sys.argv[2]; info=[]
for i,t in enumerate(lines):
    a,sr=k.create(t,voice=v,speed=1.08,lang="en-gb"); sf.write(f"{out}/l{i:02d}.wav",a,sr); info.append(round(len(a)/sr,2))
print(info, sum(info))
