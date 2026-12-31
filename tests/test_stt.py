import unittest
from types import SimpleNamespace
import numpy as np
from ear.stt import Transcriber
from ear.vad import Utterance

class STTTests(unittest.TestCase):
    def test_wrapper_consumes_generator_and_null_confidence(self):
        class Fake:
            def transcribe(self,a,**kwargs):
                assert a.dtype==np.float32 and kwargs["language"]=="en" and not kwargs["vad_filter"]
                return iter([SimpleNamespace(text=" hi "),SimpleNamespace(text="world")]),SimpleNamespace(language="en")
        t=Transcriber(language="en",model=Fake()).transcribe(Utterance(np.zeros(8000,np.int16),1.,500))
        self.assertEqual(t.text,"hi world");self.assertIsNone(t.confidence)
