import io, wave
import numpy as np
from ear.metrics import Log

class Detector:
    """Injected deterministic detector, not Silero."""
    def __init__(self): self.resets=0
    def reset(self): self.resets+=1
    def __call__(self,x): return float(np.max(np.abs(x.astype(np.int32)))>1000)

def write_wave(path,a,rate=16000,channels=1):
    with wave.open(str(path),"wb") as f:
        f.setnchannels(channels);f.setsampwidth(2);f.setframerate(rate)
        f.writeframes(np.asarray(a,dtype="<i2").tobytes())

def quiet_log(): return Log(io.StringIO())
