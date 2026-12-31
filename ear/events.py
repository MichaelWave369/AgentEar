from dataclasses import dataclass, asdict, field
from typing import Literal
import json, math

@dataclass(frozen=True)
class HearEvent:
    started_at: float
    duration_ms: int
    text: str
    language: str
    confidence: float | None
    seq: int
    source: str
    type: Literal["hear.utterance"] = field(default="hear.utterance",init=False)
    def __post_init__(self):
        if self.seq<1 or self.duration_ms<0 or not math.isfinite(self.started_at): raise ValueError("invalid event")
        if self.confidence is not None and not 0<=self.confidence<=1: raise ValueError("invalid confidence")
    def to_json(self):
        return json.dumps(asdict(self),ensure_ascii=False,allow_nan=False,separators=(",",":"))
