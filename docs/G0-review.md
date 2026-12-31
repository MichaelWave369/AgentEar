# G0 — Specification verification

**Decision: HOLD.** Documentation only, no construction. The frozen specification was reproduced from the owner-supplied message and verified against its remote copy. The original M1 proposal could not be recovered from available context and file search. This review is not a substitute for that comparison. Owner must supply the proposal or explicitly authorize a baseline amendment; errata must be dispositioned.

## Claim audit

| Claim | Result |
|---|---|
| faster-whisper supports CPU inference | Upstream documents CPU operation and INT8 benchmarks; not a benchmark of WaveLab. |
| Silero is stateless per frame | Incorrect for streaming model; upstream maintainer confirms state. EAR-M1.1 proposed. |
| p95 below two seconds | Inference only; G3 target experiment required. |
| Real environment accuracy | Unknown, G2 required. |

Sources: [Silero streaming](https://github.com/snakers4/silero-vad/discussions/504); [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

## Requirements-to-build register

All entries are **PLANNED / BLOCKED by G0**. No files in the implementation tree have been created.

| Requirements | Planned target | Verification |
|---|---|---|
| R1.1–R1.3 | capture.py; config.py | Microphone device selection, file/stream playback, sample conversion, bounded non-blocking callback, source lifecycle |
| R2.1–R2.3 | vad.py | Stateful frames, pads, short-utterance rejection and count, silence closure, EOF/discontinuity flush |
| R3.1–R3.3 | stt.py | CPU faster-whisper, configurable model/language, consume complete utterance only |
| R4.1–R4.3 | events.py; sinks.py; pipeline.py | Schema, JSONL, WebSocket reconnect/drop, ordered sequence |
| R5.1–R5.2 | pipeline.py; tests/crucible | Real CPU-only fixture and target-machine latency evidence |
| R6.1–R6.3 | config.py; pipeline.py; scripts | Structured metadata logging, validated YAML, signal and cleanup tests |

## Planned implementation milestone

After G0 passes: create M1 candidate v0.1.0 with the specified modules, dependency manifest, config, local scripts and fixture/test harness; default to CPU. Validate individual contracts using deterministic injected fakes, then real Silero/faster-whisper on speech and non-speech audio. Label fake tests as tests of orchestration only; do not conflate with real inference evidence. Collect opt-in, held-out WaveLab recordings separately for G2; collect target latency G3 and microphone soak G4. Keep raw audio, private transcripts, credentials and model caches out of Git.

Do not advance M2 or establish agent-brain integrations before G5. No independent proving-ground handoff exists yet.

## One owner decision

Supply the original proposal or explicitly approve a replacement G0 baseline (EAR-M1.0 plus accepted errata) and resolve the proposal comparison exception. Record the decision and re-evaluate G0 before any implementation.
