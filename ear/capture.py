from abc import ABC, abstractmethod
from dataclasses import dataclass
import queue, threading, time, wave
import numpy as np

RATE=16000

@dataclass(frozen=True)
class ChunkStamp:
    epoch: float
    monotonic: float
    index: int
    discontinuity: bool=False

class PCMConverter:
    def __init__(self,rate):
        self.rate=rate
        self._resampler=None
    def convert(self,samples):
        a=np.asarray(samples,dtype=np.int16)
        if a.ndim==2: a=np.rint(a.astype(np.float32).mean(axis=1)).astype(np.int16)
        a=np.ascontiguousarray(a.reshape(-1))
        if self.rate==RATE: return a
        import av
        if self._resampler is None: self._resampler=av.AudioResampler(format="s16",layout="mono",rate=RATE)
        f=av.AudioFrame.from_ndarray(a.reshape(1,-1),format="s16",layout="mono")
        f.sample_rate=self.rate
        return self._collect(self._resampler.resample(f))
    @staticmethod
    def _collect(frames):
        parts=[f.to_ndarray().reshape(-1).astype(np.int16,copy=False) for f in frames]
        return np.concatenate(parts) if parts else np.empty(0,np.int16)
    def flush(self):
        return self._collect(self._resampler.resample(None)) if self._resampler else np.empty(0,np.int16)

class AudioSource(ABC):
    def __init__(self,config,on_chunk=None):
        self.config=config
        self.on_chunk=on_chunk or (lambda _:None)
        self.done=threading.Event();self.halt=threading.Event()
        self.error=None;self.thread=None;self.last_stamp=None
        self.index=0;self.drops=0;self.overruns=0
    def publish(self,data,epoch,mono,discontinuity=False):
        if len(data):
            self.last_stamp=ChunkStamp(epoch,mono,self.index,discontinuity)
            self.index+=len(data)
            self.on_chunk(data)
    def _run(self):
        try: self.run()
        except Exception as exc: self.error=type(exc).__name__
        finally: self.done.set()
    def start(self):
        if self.thread is not None: raise RuntimeError("source is single-use")
        self.thread=threading.Thread(target=self._run,name="ear-capture",daemon=True)
        self.thread.start()
    def stop(self,timeout=5):
        self.halt.set()
        if self.thread: self.thread.join(timeout)
        return self.done.is_set()
    @abstractmethod
    def run(self): ...

class MicSource(AudioSource):
    def run(self):
        import sounddevice as sd
        rate=self.config.sample_rate or int(sd.query_devices(self.config.device,"input")["default_samplerate"])
        channels=self.config.channels
        converter=PCMConverter(rate);raw=queue.Queue(self.config.raw_queue)
        serial=expected=output_count=0;pending_gap=False
        epoch_origin=mono_origin=None
        def callback(indata,frames,time_info,status):
            nonlocal serial
            serial+=1
            if status.input_overflow: self.overruns+=1
            mono=time.monotonic()-frames/rate;epoch=time.time()-frames/rate
            try: raw.put_nowait((serial,bytes(indata),epoch,mono,bool(status.input_overflow)))
            except queue.Full: self.drops+=1
        def process(item):
            nonlocal expected,converter,epoch_origin,mono_origin,output_count,pending_gap
            n,b,epoch,mono,overrun=item
            gap=n!=expected+1 or overrun;expected=n
            if gap or epoch_origin is None:
                converter=PCMConverter(rate);epoch_origin,mono_origin=epoch,mono;output_count=0;pending_gap|=gap
            pcm=converter.convert(np.frombuffer(b,dtype=np.int16).reshape(-1,channels))
            if len(pcm):
                self.publish(pcm,epoch_origin+output_count/RATE,mono_origin+output_count/RATE,pending_gap)
                pending_gap=False;output_count+=len(pcm)
        with sd.RawInputStream(device=self.config.device,samplerate=rate,channels=channels,dtype="int16",
                               blocksize=round(rate*self.config.chunk_ms/1000),callback=callback):
            while not self.halt.is_set():
                try: process(raw.get(timeout=.05))
                except queue.Empty: continue
        while True:
            try: process(raw.get_nowait())
            except queue.Empty: break
        if epoch_origin is not None:
            self.publish(converter.flush(),epoch_origin+output_count/RATE,mono_origin+output_count/RATE,pending_gap)

class FileSource(AudioSource):
    def run(self):
        if self.config.kind=="file" and str(self.config.path).lower().endswith(".wav"):
            try:
                with wave.open(self.config.path,"rb") as f:
                    if f.getsampwidth()==2:
                        self._wav(f);return
            except wave.Error: pass
        self._av()
    def _emit(self,pcm,epoch,mono):
        if self.halt.is_set(): return False
        if self.config.realtime_file and self.halt.wait(max(0,mono+(self.index+len(pcm))/RATE-time.monotonic())): return False
        self.publish(pcm,epoch+self.index/RATE,mono+self.index/RATE)
        return True
    def _wav(self,f):
        rate=f.getframerate();converter=PCMConverter(rate);epoch,mono=time.time(),time.monotonic()
        while not self.halt.is_set():
            data=f.readframes(max(1,round(rate*self.config.chunk_ms/1000)))
            if not data: break
            if not self._emit(converter.convert(np.frombuffer(data,dtype="<i2").reshape(-1,f.getnchannels())),epoch,mono): return
        if not self.halt.is_set(): self._emit(converter.flush(),epoch,mono)
    def _av(self):
        import av
        epoch,mono=time.time(),time.monotonic()
        r=av.AudioResampler(format="s16",layout="mono",rate=RATE)
        size=max(1,round(RATE*self.config.chunk_ms/1000))
        with av.open(self.config.path,mode="r",timeout=(5.,2.)) as container:
            for frame in container.decode(audio=0):
                if self.halt.is_set(): return
                for out in r.resample(frame):
                    pcm=out.to_ndarray().reshape(-1).astype(np.int16,copy=False)
                    for i in range(0,len(pcm),size):
                        if not self._emit(pcm[i:i+size],epoch,mono): return
            for out in r.resample(None):
                if not self._emit(out.to_ndarray().reshape(-1),epoch,mono): return
