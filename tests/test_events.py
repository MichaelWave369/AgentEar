import unittest,json
from dataclasses import FrozenInstanceError
from ear.events import HearEvent

class EventTests(unittest.TestCase):
    def test_schema(self):
        e=HearEvent(42.,500,"hello","en",None,1,"file")
        self.assertEqual(set(json.loads(e.to_json())),{"type","started_at","duration_ms","text","language","confidence","seq","source"})
        self.assertEqual(json.loads(e.to_json())["type"],"hear.utterance")
        with self.assertRaises(FrozenInstanceError): e.seq=2
    def test_invalid(self):
        with self.assertRaises(ValueError): HearEvent(float("nan"),500,"hi","en",None,1,"file")
