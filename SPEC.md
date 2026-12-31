AGENT EAR — M1: The Ear v1 (Frozen Spec)

Build: Agent Ear (modular auditory pipeline for agent systems)
Milestone: M1 — "Hears words"
Date frozen: 2026-12-31
Spec ID: EAR-M1.0
Status: FROZEN — construction may not begin until Gate G0 passes
Owner: Mikey (ENTER THE FIELD)

---

0. Purpose

M1 delivers a single pipeline: microphone → voice-activity detection →
speech-to-text → transcript delivered to the agent brain as a structured event.
No music, no ambient sound, no diarization, no prosody. Those are M2–M5.
M1 proves the nerve works end-to-end under real conditions.

1. Ledger of Claims

Tag	Claim	Basis	
FACT	faster-whisper runs a small model on CPU in near-real-time	EVIDENCE: widely replicated benchmarks	
FACT	silero-vad is stateless-per-frame and cheap	EVIDENCE: published model card	
INFERENCE	M1 latency budget (<2.0s utterance-to-event) is achievable on modest hardware	from FACT above + buffering design	
UNKNOWN	Actual accuracy on Mikey's real audio environment (mic quality, room noise)	must be measured in Gate G2, not assumed	

2. Frozen Requirements

R1 — Capture
- R1.1 Continuous capture from a configurable audio input (device index or file/stream source).
- R1.2 16 kHz, mono, 16-bit PCM internal format. All other inputs are resampled to this.
- R1.3 Capture must run in its own process/thread and never block downstream stages.

R2 — Voice Activity Detection
- R2.1 silero-vad (or equivalent lightweight VAD) segments audio into utterances.
- R2.2 Tunable: `speech_pad_ms` (default 300), `min_silence_ms` (default 500), `min_utterance_ms` (default 250).
- R2.3 Utterances shorter than `min_utterance_ms` are discarded and counted.

R3 — Speech-to-Text
- R3.1 faster-whisper as the engine. Model size configurable (`tiny`/`base`/`small`), default `base`.
- R3.2 Language: auto-detect with override option.
- R3.3 Transcription is deferred until an utterance is complete (VAD closed the segment).

R4 — Output Event
- R4.1 Each completed utterance emits one HearEvent (contract below).
- R4.2 Transport: pluggable sink. M1 ships two sinks: `stdout` (debug) and `websocket` (for agent brain consumption).
- R4.3 Events are JSON-serializable.

R5 — Latency & Resources
- R5.1 Utterance-to-event latency < 2.0 s p95 on the target machine.
- R5.2 CPU-only operation must be supported (no GPU dependency).

R6 — Operations
- R6.1 Structured logging of every stage (capture chunks, VAD decisions, STT results, dropped segments).
- R6.2 Config via single `config.yaml`; no hardcoded parameters outside defaults.
- R6.3 Clean shutdown on SIGINT/SIGTERM — no orphaned audio device handles.

3. Out of Scope (M1)

- Speaker diarization → M2
- Prosody / tone / emotion → M2
- Music analysis → M3
- Ambient sound events → M4
- Fused multimodal comprehension → M5
- Cloud STT fallback — deferred until a local-accuracy failure is recorded in the ledger

4. Repo Structure

```
agent-ear/
├── SPEC.md                 ← this file (frozen)
├── ERRATA.md               ← numbered errata against this spec
├── LEDGER.md               ← build ledger: failures, fixes, decisions
├── config.yaml
├── pyproject.toml
├── ear/
│   ├── __init__.py
│   ├── capture.py          # R1: audio ingestion, resample, ring buffer
│   ├── vad.py              # R2: silero-vad wrapper, utterance segmentation
│   ├── stt.py              # R3: faster-whisper wrapper
│   ├── events.py           # R4: HearEvent dataclass + serialization
│   ├── sinks.py            # R4: stdout + websocket sinks
│   ├── pipeline.py         # orchestrator: wires capture→vad→stt→sink
│   └── config.py           # R6.2: config loading/validation
├── tests/
│   ├── fixtures/           # audio samples: clean speech, noisy speech,
│   │                       #   non-speech (music, clatter), long silence
│   ├── test_capture.py
│   ├── test_vad.py
│   ├── test_stt.py
│   ├── test_events.py
│   ├── test_pipeline.py    # integration: fixture file → HearEvent stream
│   └── crucible/
│       └── test_latency.py     # R5.1 measurement harness
│       └── test_accuracy.py    # WER against fixture transcripts (Gate G2)
└── scripts/
    ├── run_local.py        # mic → stdout
    └── run_websocket.py    # mic → ws://agent-brain
```

5. Component Contracts

5.1 `capture.py`

```
AudioSource (ABC)
  start() / stop()
  on_chunk: Callable[[np.ndarray], None]   # int16, 16000 Hz, mono

MicSource(AudioSource)      # sounddevice-based, device-index configurable
FileSource(AudioSource)     # loops/walks a fixture file — test path
```

5.2 `vad.py`

```
VADSegmenter
  __init__(config: VADConfig)
  push(chunk: np.ndarray) -> list[Utterance]
    # buffers internally; returns closed utterances only
  flush() -> list[Utterance]   # drain at shutdown

Utterance
  audio: np.ndarray   # int16 16kHz
  started_at: float   # epoch seconds
  duration_ms: int
```

5.3 `stt.py`

```
Transcriber
  __init__(model_size: str = "base", language: str | None = None, device: str = "cpu")
  transcribe(u: Utterance) -> Transcript

Transcript
  text: str
  language: str
  confidence: float | None
```

5.4 `events.py`

```
HearEvent (frozen dataclass)
  type: Literal["hear.utterance"] = "hear.utterance"
  started_at: float
  duration_ms: int
  text: str
  language: str
  confidence: float | None
  seq: int            # monotonically increasing, gapless
  source: str         # e.g. "mic:0"
to_json() -> str
```

`seq` gaplessness is a hard invariant — the pipeline asserts it in tests.

5.5 `sinks.py`

```
Sink (ABC): emit(e: HearEvent) -> None
StdoutSink(Sink)        # one JSON line per event
WebsocketSink(Sink)     # reconnect w/ backoff; drops logged, never crashes pipeline
```

5.6 `pipeline.py`

```
EarPipeline
  __init__(config)      # wires source→segmenter→transcriber→sink
  start() / stop()      # R6.3 clean shutdown
  # owns the seq counter, the drop counter, and the latency histogram
```

6. Test Gates

Gate G0 — Spec verification (pre-construction). Spec reproduced and
cross-checked against the M1 proposal; discrepancies resolved via errata
before code. Pass = may construct.

Gate G1 — Unit + integration. All unit tests pass; `test_pipeline.py`
integration passes on fixtures: 100% of fixture speech files produce
HearEvents with `seq` gapless; 100% of non-speech fixtures produce zero
utterance events above the min-utterance threshold.

Gate G2 — Crucible: accuracy. Word error rate measured on a held-out
fixture set (min 20 utterances, recorded in Mikey's actual environment):
- WER ≤ 0.10 on clean speech
- WER ≤ 0.20 on noisy speech
If failed → decision point: tune VAD → swap model size → record failure in
ledger → only then consider cloud STT.

Gate G3 — Crucible: latency. Harness measures utterance-close →
HearEvent-emitted on target hardware: p95 < 2.0 s (R5.1).

Gate G4 — Soak. 60 minutes continuous run on live mic: no memory growth

> 10%, no orphaned handles, no `seq` gaps, zero unexplained dropped segments.

Gate G5 — Handoff. M2 construction may begin only when G0–G4 are all
recorded as PASS in LEDGER.md with measurements attached.

7. Errata

None yet. Numbering format: Errata EAR-M1.1, EAR-M1.2, ...

8. Build Ledger

Open ledger — failures and fixes are first-class entries, recorded at the
time they happen, not retroactively sanitized.

ID	Date	Entry	
—	—	awaiting first entry
