from dataclasses import replace
import json, os, platform, sys
from pathlib import Path
from ear.config import load_config,validate
from ear.pipeline import EarPipeline
from ear.stt import Transcriber
from ear.metrics import Log
from ear.sinks import Sink,StdoutSink,WebsocketSink

class Collect(Sink):
    def __init__(self,delegate=None): self.events=[];self.delegate=delegate
    def emit(self,e):
        ok=self.delegate is None or self.delegate.emit(e) is not False
        if ok: self.events.append(e)
        return ok
    def close(self):
        if self.delegate: self.delegate.close()

def manifest_cases(path):
    path=Path(path);cases=json.loads(path.read_text(encoding="utf-8"));ids=set();paths=set()
    if not isinstance(cases,list) or not cases: raise ValueError("nonempty manifest required")
    for c in cases:
        if c["id"] in ids or c["category"] not in ("clean","noisy","non_speech") or c.get("consented") is not True:
            raise ValueError("duplicate case, invalid category or absent consent")
        ids.add(c["id"]);p=(path.parent/c["path"]).resolve()
        if p in paths or not p.is_file(): raise ValueError("duplicate/missing fixture")
        paths.add(p)
        if not isinstance(c["reference"],str) or (not c["reference"].strip())!=(c["category"]=="non_speech"):
            raise ValueError("reference/category mismatch")
        yield {**c,"resolved":p}

def run_cases(config_path,manifest,configured_sink=False):
    cfg=load_config(config_path);transcriber=Transcriber(config=cfg.stt)
    for c in manifest_cases(manifest):
        local=validate(replace(cfg,capture=replace(cfg.capture,kind="file",path=str(c["resolved"]),realtime_file=True),
            operations=replace(cfg.operations,transcript_debug=False)))
        with open(os.devnull,"w") as devnull:
            delegate=None
            if configured_sink:
                delegate=StdoutSink() if cfg.sink.kind=="stdout" else WebsocketSink(cfg.sink,Log(devnull))
            sink=Collect(delegate)
            pipe=EarPipeline(local,transcriber=transcriber,sink=sink,log=Log(devnull));pipe.start()
            try:
                if not pipe.done.wait(300): pipe.mute();raise TimeoutError("fixture timeout")
            finally: ok=pipe.stop()
            if not ok: raise RuntimeError("fixture pipeline unsuccessful")
        yield c,sink.events,pipe.metrics.snapshot(),pipe.metrics.hist

def provenance(config_path):
    import hashlib
    from importlib.metadata import version,PackageNotFoundError
    versions={}
    for package in ("agent-ear","silero-vad","faster-whisper","ctranslate2","torch","av"):
        try: versions[package]=version(package)
        except PackageNotFoundError: versions[package]="unavailable"
    return {"python":sys.version.split()[0],"platform":platform.platform(),"processor":platform.processor(),"packages":versions,
            "config_sha256":hashlib.sha256(Path(config_path).read_bytes()).hexdigest()}
