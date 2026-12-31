from dataclasses import dataclass
import numpy as np
from .config import STTConfig

@dataclass(frozen=True)
class Transcript:
    text: str
    language: str
    confidence: float | None=None

class Transcriber:
    def __init__(self,model_size="base",language=None,device="cpu",*,config=None,model=None):
        self.config=config or STTConfig(model_size=model_size,language=language,device=device)
        if self.config.device!="cpu": raise ValueError("M1 supports CPU only")
        if model is None:
            from faster_whisper import WhisperModel
            model=WhisperModel(self.config.model_size,device="cpu",compute_type=self.config.compute_type,
                               cpu_threads=self.config.cpu_threads,local_files_only=self.config.local_files_only)
        self.model=model
    def transcribe(self,u):
        if u.audio.dtype!=np.int16 or u.audio.ndim!=1: raise ValueError("STT expects mono PCM16")
        segments,info=self.model.transcribe(u.audio.astype(np.float32)/32768.,
            language=self.config.language,beam_size=self.config.beam_size,vad_filter=False,condition_on_previous_text=False)
        return Transcript(" ".join(s.text.strip() for s in segments).strip(),info.language or self.config.language or "und",None)
