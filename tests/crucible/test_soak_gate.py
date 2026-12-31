import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from .soak_gate import assess, ObserveStdout, private_output

class SoakEvidenceTests(unittest.TestCase):
    def baseline(self, **changes):
        result = dict(elapsed=3600, rss_start=100, rss_peak=110, rss_end=110,
            observed=5, sequence_errors=0, counts={"generated": 5, "delivered": 5,
            "capture_chunks": 100}, stop_ok=True, reason="duration", samples=3600,
            max_sample_gap=1.1)
        result.update(changes)
        return assess(**result)

    def test_complete_candidate(self):
        self.assertEqual(self.baseline(), [])

    def test_short_cancel_stall(self):
        for changes in ({"elapsed":3599}, {"reason":"cancelled"}, {"reason":"capture_stalled"}):
            self.assertIn("incomplete_duration", self.baseline(**changes))

    def test_memory_growth_and_sampling(self):
        self.assertIn("rss_boundary", self.baseline(rss_end=111,rss_peak=111))
        self.assertIn("insufficient_rss_sampling",self.baseline(max_sample_gap=6))
        self.assertIn("insufficient_rss_sampling",self.baseline(samples=1))

    def test_drops_and_shutdown(self):
        self.assertIn("shutdown_failed", self.baseline(stop_ok=False))
        self.assertIn("device_overruns", self.baseline(counts={"generated":5,"delivered":5,
            "capture_chunks":100,"device_overruns":1}))

    def test_zero_and_gap(self):
        self.assertIn("sequence_or_delivery_accounting", self.baseline(observed=0))
        self.assertIn("sequence_or_delivery_accounting", self.baseline(sequence_errors=1))

    def test_observer_keeps_counts_not_text(self):
        class Delegate:
            def emit(self, event): return event.seq != 2
            def close(self): pass
        o = ObserveStdout(Delegate())
        for seq in (1,2,3): o.emit(SimpleNamespace(seq=seq,text="private"))
        self.assertEqual((o.observed,o.sequence_errors),(2,1))
        self.assertNotIn("private", repr(vars(o)))

    def test_private_path(self):
        with tempfile.TemporaryDirectory() as tmp, patch("pathlib.Path.cwd",return_value=Path(tmp)):
            root=Path(tmp); (root/"private").mkdir()
            self.assertEqual(private_output(root/"private"/"receipt.json"),root/"private"/"receipt.json")
            with self.assertRaises(ValueError): private_output(root/"receipt.json")
            with self.assertRaises(ValueError): private_output(root/"private"/"receipt.txt")
