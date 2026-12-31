import unittest
import numpy as np
from ear.vad import VADSegmenter
from ear.config import VADConfig
from ear.metrics import Metrics
from .helpers import Detector

class VADTests(unittest.TestCase):
    def setUp(self):
        self.m=Metrics();self.d=Detector()
        self.v=VADSegmenter(VADConfig(),detector=self.d,metrics=self.m)
    def test_segment_padding_and_closure(self):
        x=np.concatenate([np.zeros(6400,np.int16),np.full(8192,2000,np.int16),np.zeros(10240,np.int16)])
        out=[]
        for i in range(0,len(x),333): out+=self.v.push(x[i:i+333])
        out+=self.v.flush()
        self.assertEqual(len(out),1);self.assertGreaterEqual(out[0].duration_ms,1000)
        self.assertLessEqual(out[0].duration_ms,1200);self.assertIsNotNone(out[0].closed_mono)
    def test_short_count(self):
        self.assertEqual(self.v.push(np.full(512,2000,np.int16)),[])
        self.assertEqual(self.v.flush(),[])
        self.assertEqual(self.m.snapshot()["counts"]["short_utterances"],1)
    def test_silence(self):
        self.assertEqual(self.v.push(np.zeros(16000,np.int16))+self.v.flush(),[])
    def test_discontinuity_discards_partial(self):
        self.v.push(np.full(8192,2000,np.int16));self.v.reset()
        self.assertEqual(self.v.flush(),[])
        self.assertEqual(self.m.snapshot()["counts"]["discontinuity_partial"],1)
        self.assertGreaterEqual(self.d.resets,2)
    def test_forced_boundary(self):
        v=VADSegmenter(VADConfig(max_utterance_ms=512),detector=self.d,metrics=self.m)
        out=v.push(np.full(16384,2000,np.int16))+v.flush()
        self.assertEqual(len(out),2);self.assertEqual(self.m.snapshot()["counts"]["forced_boundaries"],2)
