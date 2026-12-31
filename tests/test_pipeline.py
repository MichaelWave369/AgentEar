import io,json,tempfile,unittest
from pathlib import Path
import numpy as np
from ear.config import Config,CaptureConfig
from ear.pipeline import EarPipeline
from ear.vad import VADSegmenter
from ear.stt import Transcript
from ear.sinks import StdoutSink,Sink
from .helpers import Detector,quiet_log,write_wave

class FakeSTT:
    def transcribe(self,u): return Transcript("test words","en")

class PipelineTests(unittest.TestCase):
    def run_file(self,x,sink=None):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixture.wav";write_wave(p,x)
            cfg=Config(capture=CaptureConfig(kind="file",path=str(p),realtime_file=False,queue_size=256))
            stream=io.StringIO()
            pipe=EarPipeline(cfg,segmenter=VADSegmenter(cfg.vad,detector=Detector()),transcriber=FakeSTT(),
                             sink=sink or StdoutSink(stream),log=quiet_log())
            pipe.start();self.assertTrue(pipe.done.wait(5));self.assertTrue(pipe.stop())
            return pipe,[json.loads(l) for l in stream.getvalue().splitlines()]
    def test_fixture_to_events_fake_models(self):
        speech=np.full(8192,2000,np.int16);silence=np.zeros(12000,np.int16)
        _,out=self.run_file(np.concatenate([speech,silence,speech,silence]))
        self.assertEqual([e["seq"] for e in out],[1,2]);self.assertEqual(out[0]["text"],"test words")
    def test_negative_silence_fake_models(self):
        _,out=self.run_file(np.zeros(32000,np.int16));self.assertEqual(out,[])
    def test_delivery_loss_does_not_reuse_sequence(self):
        class FailFirst(Sink):
            def __init__(self): self.seqs=[]
            def emit(self,e): self.seqs.append(e.seq);return len(self.seqs)>1
        s=FailFirst();speech=np.full(8192,2000,np.int16);silence=np.zeros(12000,np.int16)
        p,_=self.run_file(np.concatenate([speech,silence,speech,silence]),s)
        self.assertEqual(s.seqs,[1,2]);self.assertEqual(p.metrics.snapshot()["counts"]["delivery_failures"],1)
        self.assertEqual(p.metrics.snapshot()["counts"]["generated"],2)
    def test_consent_rejected_before_model_initialization(self):
        with self.assertRaises(PermissionError): EarPipeline(Config())
