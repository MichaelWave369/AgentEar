# G0 — Specification verification

**Disposition: PASS for bounded M1 construction using reviewer-supplied comparison.** Not independent retrieval of original proposal. The owner supplied Juno's merged Ori/Juno review and directed its adoption where useful and continuation. The comparison below is attributed to Juno, who reports holding both proposal and spec; the original proposal itself remains unavailable to this builder. This is the evidence basis accepted for this construction decision, not an assertion that the builder directly compared original files. If later primary-source comparison disagrees, halt and reopen G0.

## Comparison and resolution

- Reported faithful carryover: mic → VAD → fast local STT → structured event; CPU-only support; M2–M5 and cloud fallback boundaries.
- Reported additions: fixture/file/stream support, WebSocket sink, sequence invariant, gates, drop accounting, config discipline. Retained and clarified by merged register.
- Reported omitted capabilities: noise filtering and echo cancellation. Explicitly deferred (EAR-M1.14); no noisy WER guarantees.
- Alternative music-first preference is not an M1 requirement. M2–M5 remain locked.
- All 13 merged errata reviewed and adopted with bounded implementation refinements; the additional deferral is numbered 14. Earlier conflicting proposal IDs are preserved via Git history rather than silently rewritten. No personal household details published.

## Claim audit

| Claim | Result |
|---|---|
| faster-whisper CPU | Upstream documents CPU operation and INT8 benchmarks, not WaveLab measurements. |
| Silero stateless | Incorrect; streaming state documented; fixed in EAR-M1.1. |
| p95 below 2 seconds | Inference, requires G3 measurement of both endpoints. |
| Accuracy | Unknown pending G2. |

Sources: [Silero streaming](https://github.com/snakers4/silero-vad/discussions/504); [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

## Requirements-to-build register

| Requirements | Target | Verification |
|---|---|---|
| R1.1–R1.3, .7/.12 | capture.py; config.py; CLI | Consent, PCM, device/file/stream, bounded callback, lifecycle |
| R2.1–R2.3 | vad.py | Real model state, padding, frame boundaries, short segment accounting, flush |
| R3.1–R3.3 | stt.py | Local CPU model, language, completed utterances |
| R4.1–R4.3 | events.py; sinks.py; pipeline.py | JSONL, loopback/remote transport policy, failures and sequence |
| R5.1–R5.2 | pipeline.py; crucible | CPU real fixtures, both target latency endpoints |
| R6.1–R6.3 | config.py; pipeline.py; CLI | Logging, consent, YAML, signals and cleanup |

## Boundary

Candidate v0.1.0 only. Actual target inference, G2–G4 and independent proving are still outstanding. G1 only passes with real-model fixture evidence (not fake test results). Do not advance M2 or deploy integrations. Owner retains release authority.
