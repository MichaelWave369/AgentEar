from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit
import ipaddress
import yaml

@dataclass(frozen=True)
class CaptureConfig:
    kind: str = "mic"
    device: int | None = None
    path: str | None = None
    sample_rate: int | None = None
    channels: int = 1
    chunk_ms: int = 32
    raw_queue: int = 64
    queue_size: int = 128
    realtime_file: bool = True

@dataclass(frozen=True)
class VADConfig:
    threshold: float = .5
    speech_pad_ms: int = 300
    min_silence_ms: int = 500
    min_utterance_ms: int = 250
    max_utterance_ms: int = 20000
    reset_silence_ms: int = 30000

@dataclass(frozen=True)
class STTConfig:
    model_size: str = "base"
    language: str | None = None
    device: str = "cpu"
    compute_type: str = "int8"
    cpu_threads: int = 4
    beam_size: int = 1
    local_files_only: bool = False

@dataclass(frozen=True)
class SinkConfig:
    kind: str = "stdout"
    uri: str = "ws://127.0.0.1:8765"
    allow_remote: bool = False
    token_env: str = "AGENT_EAR_TOKEN"
    connect_timeout: float = 2.
    close_timeout: float = 1.
    backoff_initial: float = .25
    backoff_max: float = 5.

@dataclass(frozen=True)
class OpsConfig:
    utterance_queue: int = 8
    shutdown_timeout: float = 15.
    transcript_debug: bool = False
    latency_bin_ms: int = 10
    latency_max_ms: int = 60000

@dataclass(frozen=True)
class Config:
    capture: CaptureConfig = field(default_factory=CaptureConfig)
    vad: VADConfig = field(default_factory=VADConfig)
    stt: STTConfig = field(default_factory=STTConfig)
    sink: SinkConfig = field(default_factory=SinkConfig)
    operations: OpsConfig = field(default_factory=OpsConfig)

def is_loopback(host):
    try: return ipaddress.ip_address(host).is_loopback
    except ValueError: return False

def validate(c):
    a,v,s,k,o = c.capture,c.vad,c.stt,c.sink,c.operations
    if any(type(flag) is not bool for flag in (a.realtime_file,s.local_files_only,k.allow_remote,o.transcript_debug)):
        raise ValueError("invalid boolean configuration")
    if a.kind not in ("mic","file","stream") or (a.kind != "mic" and not a.path):
        raise ValueError("invalid capture kind/path")
    if a.device is not None and a.device < 0: raise ValueError("invalid device")
    if a.sample_rate is not None and not 8000 <= a.sample_rate <= 192000: raise ValueError("invalid sample rate")
    if not 1 <= a.channels <= 8 or not 10 <= a.chunk_ms <= 200: raise ValueError("invalid capture dimensions")
    if not 1 <= a.raw_queue <= 4096 or not 1 <= a.queue_size <= 4096: raise ValueError("invalid capture queue")
    if not 0 < v.threshold < 1 or min(v.min_utterance_ms,v.min_silence_ms)<=0 or v.speech_pad_ms<0:
        raise ValueError("invalid VAD thresholds")
    if not v.speech_pad_ms<=v.min_silence_ms or not v.min_utterance_ms<=v.max_utterance_ms<=120000 or v.reset_silence_ms<v.min_silence_ms:
        raise ValueError("invalid VAD durations")
    if s.model_size not in ("tiny","base","small") or s.device!="cpu" or s.compute_type not in ("int8","float32"):
        raise ValueError("M1 CPU models only")
    if not 1<=s.cpu_threads<=128 or not 1<=s.beam_size<=10: raise ValueError("invalid STT controls")
    if k.kind not in ("stdout","websocket"): raise ValueError("invalid sink")
    if k.kind=="websocket":
        u=urlsplit(k.uri)
        _=u.port
        if u.scheme not in ("ws","wss") or not u.hostname or u.username or u.password or u.query or u.fragment:
            raise ValueError("invalid websocket URI")
        if not is_loopback(u.hostname) and (not k.allow_remote or u.scheme!="wss"):
            raise ValueError("remote sink requires opt-in and WSS")
    if not 0<k.connect_timeout<=60 or not 0<k.close_timeout<=60 or not 0<k.backoff_initial<=k.backoff_max<=300:
        raise ValueError("invalid sink timings")
    if not 1<=o.utterance_queue<=1024 or not 0<o.shutdown_timeout<=300 or not 1<=o.latency_bin_ms<=1000 or not 1000<=o.latency_max_ms<=120000:
        raise ValueError("invalid operations bounds")
    return c

def load_config(path="config.yaml"):
    data=yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    classes={"capture":CaptureConfig,"vad":VADConfig,"stt":STTConfig,"sink":SinkConfig,"operations":OpsConfig}
    if not isinstance(data,dict) or set(data)-set(classes): raise ValueError("invalid config mapping")
    return validate(Config(**{key:cls(**data.get(key,{})) for key,cls in classes.items()}))
