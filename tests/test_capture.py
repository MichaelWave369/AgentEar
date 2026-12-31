import tempfile, unittest
from pathlib import Path
import numpy as np
from ear.capture import PCMConverter,FileSource
from ear.config import CaptureConfig
from .helpers import write_wave

class CaptureTests(unittest.TestCase):
    def test_mono_mix_and_dtype(self):
        actual=PCMConverter(16000).convert(np.array([[100,300],[-100,-300]],np.int16))
        np.testing.assert_array_equal(actual,np.array([200,-200],np.int16))
        self.assertEqual(actual.dtype,np.int16)
    def test_file_source_exact(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.wav";expected=np.arange(2300,dtype=np.int16);write_wave(p,expected)
            parts=[];indices=[]
            s=FileSource(CaptureConfig(kind="file",path=str(p),realtime_file=False))
            s.on_chunk=lambda x:(parts.append(x.copy()),indices.append(s.last_stamp.index))
            s.start();self.assertTrue(s.done.wait(3));self.assertTrue(s.stop());self.assertIsNone(s.error)
            np.testing.assert_array_equal(np.concatenate(parts),expected)
            self.assertEqual(indices[0],0);self.assertEqual(indices[-1]+len(parts[-1]),len(expected))
    def test_real_resample_if_av_available(self):
        try: import av
        except ImportError: self.skipTest("PyAV unavailable")
        c=PCMConverter(48000)
        a=np.concatenate([c.convert(np.zeros(4800,np.int16)),c.flush()])
        self.assertEqual(len(a),1600)
