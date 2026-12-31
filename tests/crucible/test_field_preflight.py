import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from .field_preflight import validate_manifest

class FieldPreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()
        patcher=patch("pathlib.Path.cwd",return_value=self.root)
        patcher.start();self.addCleanup(patcher.stop)
        self.private=self.root/"private";self.private.mkdir()
        self.manifest=self.private/"heldout.json"
        self.cases=[]
        for category in ("clean","noisy"):
            for i in range(20):
                name=f"{category}-{i}.wav"
                (self.private/name).write_bytes(name.encode())
                self.cases.append({"id":name,"path":name,"category":category,
                                   "reference":"Synthetic text","consented":True})

    def validate(self):
        self.manifest.write_text(json.dumps(self.cases),encoding="utf-8")
        return validate_manifest(self.manifest)

    def test_counts_not_gate_pass(self):
        result=self.validate()
        self.assertEqual(result["cases"],{"clean":20,"noisy":20})
        self.assertNotIn("pass",result)

    def test_duplicate_bytes(self):
        (self.private/self.cases[1]["path"]).write_bytes((self.private/self.cases[0]["path"]).read_bytes())
        with self.assertRaises(ValueError): self.validate()

    def test_missing_consent(self):
        self.cases[0]["consented"]=False
        with self.assertRaises(ValueError): self.validate()

    def test_escape(self):
        outside=self.root/"outside.wav";outside.write_bytes(b"outside")
        self.cases[0]["path"]="../outside.wav"
        with self.assertRaises(ValueError): self.validate()

    def test_empty_normalized_and_insufficient(self):
        self.cases[0]["reference"]="!!!"
        with self.assertRaises(ValueError): self.validate()
        self.cases.pop(0)
        with self.assertRaises(ValueError): self.validate()
