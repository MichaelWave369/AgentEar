import json, math, sys, threading
from collections import Counter

class Metrics:
    def __init__(self,bin_ms=10,max_ms=60000):
        self.lock=threading.Lock()
        self.counts=Counter()
        self.bin_ms=bin_ms
        self.hist={k:[0]*(math.ceil(max_ms/bin_ms)+2) for k in ("speech_end","vad_close")}
    def note(self,key,n=1):
        with self.lock: self.counts[key]+=n
    def latency(self,key,seconds):
        with self.lock:
            if not math.isfinite(seconds) or seconds<0:
                self.counts["invalid_latency"]+=1
                return
            bins=self.hist[key]
            bins[min(len(bins)-1,math.ceil(seconds*1000/self.bin_ms))]+=1
    def snapshot(self):
        with self.lock:
            result={"counts":dict(self.counts),"latency":{}}
            for key,bins in self.hist.items():
                total=sum(bins);target=math.ceil(.95*total);acc=0;p95=None
                for i,n in enumerate(bins):
                    acc+=n
                    if total and acc>=target:
                        p95=i*self.bin_ms if i<len(bins)-1 else None
                        break
                result["latency"][key]={"n":total,"p95_upper_ms":p95,"overflow":bins[-1]}
            return result

class Log:
    def __init__(self,stream=None):
        self.stream=stream or sys.stderr
        self.lock=threading.Lock()
    def __call__(self,stage,**fields):
        with self.lock:
            print(json.dumps({"stage":stage,**fields},ensure_ascii=False,allow_nan=False),file=self.stream,flush=True)
