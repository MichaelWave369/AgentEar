import queue,threading,time
from .capture import MicSource,FileSource,ChunkStamp
from .config import validate
from .events import HearEvent
from .metrics import Metrics,Log
from .sinks import StdoutSink,WebsocketSink
from .stt import Transcriber
from .vad import VADSegmenter

class EarPipeline:
    def __init__(self,config,*,source=None,segmenter=None,transcriber=None,sink=None,log=None,room_consent=False):
        self.config=validate(config)
        if config.capture.kind=="mic" and not room_consent: raise PermissionError("affirmative room consent required")
        self.log=log or Log();o=config.operations
        self.metrics=Metrics(o.latency_bin_ms,o.latency_max_ms)
        self.audio_queue=queue.Queue(config.capture.queue_size);self.utterance_queue=queue.Queue(o.utterance_queue)
        self.source=source or (MicSource(config.capture) if config.capture.kind=="mic" else FileSource(config.capture))
        self.source.on_chunk=self._capture
        self.segmenter=segmenter or VADSegmenter(config.vad,metrics=self.metrics,log=self.log)
        self.transcriber=transcriber or Transcriber(config=config.stt)
        self.sink=sink or (StdoutSink() if config.sink.kind=="stdout" else WebsocketSink(config.sink,self.log))
        self.cancel=threading.Event();self.vad_done=threading.Event();self.done=threading.Event()
        self.seq=0;self.fatal=None;self.started=False;self.threads=[];self.expected_index=None
    def _capture(self,chunk):
        stamp=self.source.last_stamp
        if self.cancel.is_set(): self.metrics.note("muted_chunks");return
        if stamp is None: self.metrics.note("unstamped_chunks");return
        try: self.audio_queue.put_nowait((chunk,stamp))
        except queue.Full:
            self.metrics.note("capture_queue_drops");self.log("drop",reason="capture_queue_full",samples=len(chunk))
    def _enqueue(self,u):
        if self.cancel.is_set(): self.metrics.note("muted_utterances");return
        try: self.utterance_queue.put_nowait(u)
        except queue.Full:
            self.metrics.note("utterance_queue_drops");self.log("drop",reason="utterance_queue_full",duration_ms=u.duration_ms)
    def _vad_worker(self):
        try:
            while not (self.source.done.is_set() and self.audio_queue.empty()):
                try: chunk,stamp=self.audio_queue.get(timeout=.05)
                except queue.Empty: continue
                if self.cancel.is_set(): self.metrics.note("muted_chunks");continue
                gap=stamp.discontinuity or (self.expected_index is not None and stamp.index!=self.expected_index)
                self.expected_index=stamp.index+len(chunk)
                if gap: self.metrics.note("capture_discontinuities")
                self.metrics.note("capture_chunks");self.log("capture",samples=len(chunk),discontinuity=gap)
                for u in self.segmenter.push(chunk,ChunkStamp(stamp.epoch,stamp.monotonic,stamp.index,gap)): self._enqueue(u)
            if not self.cancel.is_set():
                for u in self.segmenter.flush(): self._enqueue(u)
            else: self.segmenter.reset()
        except Exception as exc:
            self.fatal=type(exc).__name__;self.cancel.set();self.source.halt.set()
            self.log("error",stage_name="vad",reason=self.fatal)
        finally: self.vad_done.set()
    def _stt_worker(self):
        try:
            while not (self.vad_done.is_set() and self.utterance_queue.empty()):
                try: u=self.utterance_queue.get(timeout=.05)
                except queue.Empty: continue
                if self.cancel.is_set(): self.metrics.note("muted_utterances");continue
                try: t=self.transcriber.transcribe(u)
                except Exception as exc:
                    self.metrics.note("stt_failures");self.log("drop",reason="stt_failure",error=type(exc).__name__);continue
                self.metrics.note("transcribed");self.log("stt",characters=len(t.text),language=t.language)
                if self.cancel.is_set(): self.metrics.note("muted_utterances");continue
                if not t.text.strip(): self.metrics.note("blank_transcripts");self.log("drop",reason="blank_transcript");continue
                if self.config.operations.transcript_debug: self.log("transcript_debug",text=t.text)
                self.seq+=1;self.metrics.note("generated")
                source=("mic:"+str(self.config.capture.device if self.config.capture.device is not None else "default")
                        if self.config.capture.kind=="mic" else self.config.capture.kind)
                e=HearEvent(u.started_at,u.duration_ms,t.text,t.language,t.confidence,self.seq,source)
                if self.cancel.is_set():
                    self.metrics.note("delivery_failures");self.log("drop",reason="consent_revoked",seq=e.seq);continue
                try: ok=self.sink.emit(e) is not False
                except Exception as exc: ok=False;self.log("sink_error",seq=e.seq,reason=type(exc).__name__)
                if not ok:
                    self.metrics.note("delivery_failures");self.log("drop",reason="delivery_failure",seq=e.seq);continue
                self.metrics.note("delivered");now=time.monotonic()
                for name,stamp in (("speech_end",u.speech_end_mono),("vad_close",u.closed_mono)):
                    if stamp is None: self.metrics.note("missing_latency")
                    else: self.metrics.latency(name,now-stamp)
                self.log("emitted",seq=e.seq)
        except Exception as exc:
            self.fatal=type(exc).__name__;self.cancel.set();self.source.halt.set()
            self.log("error",stage_name="stt_or_sink",reason=self.fatal)
        finally:
            try: self.sink.close()
            except Exception as exc: self.fatal=type(exc).__name__;self.log("error",stage_name="sink_close",reason=self.fatal)
            self.done.set()
    def start(self):
        if self.started: raise RuntimeError("pipeline is single-use")
        self.started=True
        for target,name in ((self._vad_worker,"ear-vad"),(self._stt_worker,"ear-stt")):
            t=threading.Thread(target=target,name=name,daemon=True);self.threads.append(t);t.start()
        self.source.start()
    def mute(self):
        self.cancel.set();self.source.halt.set()
    def stop(self,*,discard=False):
        if not self.started: return True
        if discard: self.mute()
        deadline=time.monotonic()+self.config.operations.shutdown_timeout
        released=self.source.stop(max(0,deadline-time.monotonic()))
        for t in self.threads: t.join(max(0,deadline-time.monotonic()))
        complete=released and all(not t.is_alive() for t in self.threads)
        if not complete:
            self.mute();self.metrics.note("shutdown_timeouts")
            self.log("shutdown_failure",queued_chunks=self.audio_queue.qsize(),queued_utterances=self.utterance_queue.qsize())
        if self.source.error:
            self.fatal=self.source.error;self.log("error",stage_name="capture",reason=self.fatal)
        if not getattr(self,"source_counts_reported",False):
            self.metrics.note("raw_capture_drops",self.source.drops);self.metrics.note("device_overruns",self.source.overruns)
            self.source_counts_reported=True
        self.log("stopped",clean=complete and self.fatal is None,metrics=self.metrics.snapshot())
        return complete and self.fatal is None
