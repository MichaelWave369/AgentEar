"""Local synthetic test fixture generator (no private recordings)."""
import argparse,json,subprocess,wave
from pathlib import Path
import numpy as np

def write(path,x):
    with wave.open(str(path),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(16000);f.writeframes(np.asarray(x,dtype="<i2").tobytes())

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",default="private/g1");a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True);rng=np.random.default_rng(369)
    ref="Agent ear hears words.";speech=out/"clean.wav"
    subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-f","lavfi","-i","flite=text=Agent ear hears words.:voice=slt","-ar","16000","-ac","1","-c:a","pcm_s16le",str(speech)],check=True)
    with wave.open(str(speech),"rb") as f: x=np.frombuffer(f.readframes(f.getnframes()),dtype="<i2")
    x=np.concatenate((np.zeros(8000,np.int16),x,np.zeros(16000,np.int16)));write(speech,x)
    write(out/"noisy.wav",np.clip(x.astype(np.float32)+rng.normal(0,450,len(x)),-32768,32767).astype(np.int16))
    write(out/"silence.wav",np.zeros(48000,np.int16))
    clatter=np.zeros(48000,np.int16)
    for idx in (2000,12000,24000,36000): clatter[idx:idx+300]=rng.integers(-9000,9000,300,dtype=np.int16)
    write(out/"clatter.wav",clatter)
    records=[{"id":i,"path":i+".wav","category":cat,"reference":r,"consented":True} for i,cat,r in
             (("clean","clean",ref),("noisy","noisy",ref),("silence","non_speech",""),("clatter","non_speech",""))]
    (out/"manifest.json").write_text(json.dumps(records,indent=2),encoding="utf-8");print(out/"manifest.json")
if __name__=="__main__": main()
