from dataclasses import dataclass
from collections import deque
import time
import numpy as np
from .capture import RATE,ChunkStamp

FRAME=512

@dataclass(frozen=True)
class Utterance:
    audio: np.ndarray
    started_at: float
    duration_ms: int
    speech_end_mono: float | None=None
    closed_mono: float | None=None

class Silero:
    def __init__(self):
        import torch
        from silero_vad import load_silero_vad
        self.torch=torch
        self.model=load_silero_vad(onnx=True)
        self.reset()
    def __call__(self,frame):
        return float(self.model(self.torch.from_numpy(frame.astype(np.float32)/32768.),RATE).item())
    def reset(self): self.model.reset_states()

class VADSegmenter:
    def __init__(self,config,detector=None,metrics=None,log=None):
        self.config=config;self.detector=detector if detector is not None else Silero()
        self.metrics=metrics;self.log=log or (lambda *a,**k:None)
        self.pre=deque();self.active=[]
        self.active_samples=self.voiced=self.tail=self.quiet=0
        self.last_speech=None;self.pending=np.empty(0,np.int16)
        self.pending_epoch=self.pending_mono=self.next_epoch=self.next_mono=None
        self.detector.reset()
    def count(self,key,n=1):
        if self.metrics: self.metrics.note(key,n)
    @staticmethod
    def samples(ms): return round(ms*RATE/1000)
    def reset(self):
        if self.active:
            self.count("discontinuity_partial");self.log("drop",reason="discontinuity_partial")
        self.active=[];self.pre.clear();self.active_samples=self.voiced=self.tail=self.quiet=0
        self.last_speech=None;self.pending=np.empty(0,np.int16)
        self.pending_epoch=self.pending_mono=self.next_epoch=self.next_mono=None
        self.detector.reset()
    def push(self,chunk,stamp=None):
        chunk=np.asarray(chunk)
        if chunk.dtype!=np.int16 or chunk.ndim!=1: raise ValueError("VAD expects mono int16")
        if not len(chunk): return []
        if stamp is None:
            stamp=ChunkStamp(self.next_epoch if self.next_epoch is not None else time.time(),
                             self.next_mono if self.next_mono is not None else time.monotonic(),0)
        if stamp.discontinuity: self.reset()
        if not len(self.pending): self.pending_epoch,self.pending_mono=stamp.epoch,stamp.monotonic
        self.next_epoch=stamp.epoch+len(chunk)/RATE;self.next_mono=stamp.monotonic+len(chunk)/RATE
        self.pending=np.concatenate((self.pending,chunk));result=[]
        while len(self.pending)>=FRAME:
            x=self.pending[:FRAME].copy();self.pending=self.pending[FRAME:]
            result.extend(self._frame(x,self.pending_epoch,self.pending_mono))
            self.pending_epoch+=FRAME/RATE;self.pending_mono+=FRAME/RATE
        return result
    def _frame(self,x,epoch,mono):
        f=np.pad(x,(0,FRAME-len(x))) if len(x)<FRAME else x
        prob=float(self.detector(f));speech=prob>=self.config.threshold
        self.log("vad",speech=speech,probability=round(prob,4),samples=len(x));self.count("vad_frames")
        if speech:
            self.quiet=0
            if not self.active:
                self.active=list(self.pre);self.active_samples=sum(len(y[0]) for y in self.active)
                self.pre.clear();self.voiced=0
            self.voiced+=len(x);self.tail=0;self.last_speech=mono+len(x)/RATE
        else:
            self.quiet+=len(x)
            if self.active: self.tail+=len(x)
        if self.active or speech:
            self.active.append((x,epoch,mono));self.active_samples+=len(x)
            if self.active_samples>=self.samples(self.config.max_utterance_ms):
                self.count("forced_boundaries");self.log("vad_boundary",reason="maximum_duration")
                return self._close()
            if self.tail>=self.samples(self.config.min_silence_ms): return self._close()
        else:
            self.pre.append((x,epoch,mono));pad=self.samples(self.config.speech_pad_ms)
            total=sum(len(y[0]) for y in self.pre)
            while self.pre and total>pad:
                old,e,m=self.pre.popleft();excess=total-pad
                if excess<len(old):
                    self.pre.appendleft((old[excess:],e+excess/RATE,m+excess/RATE));total=pad
                else: total-=len(old)
            if self.quiet>=self.samples(self.config.reset_silence_ms):
                self.detector.reset();self.quiet=0
        return []
    def _close(self):
        if not self.active: return []
        frames=self.active;valid=self.voiced>=self.samples(self.config.min_utterance_ms)
        tail=self.tail;speech_end=self.last_speech
        self.active=[];self.voiced=self.tail=self.active_samples=0;self.last_speech=None;self.pre.clear()
        if not valid:
            self.count("short_utterances");self.log("drop",reason="short_utterance");return []
        audio=np.concatenate([f[0] for f in frames])
        trim=max(0,tail-self.samples(self.config.speech_pad_ms))
        if trim: audio=audio[:-trim]
        self.count("closed_utterances")
        return [Utterance(audio,frames[0][1],round(len(audio)*1000/RATE),speech_end,time.monotonic())]
    def flush(self):
        result=[]
        if len(self.pending):
            result.extend(self._frame(self.pending,self.pending_epoch,self.pending_mono));self.pending=np.empty(0,np.int16)
        result.extend(self._close());self.pre.clear()
        return result
