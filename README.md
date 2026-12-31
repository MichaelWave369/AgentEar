# AgentEar

**PHI369 Labs · ENTER THE FIELD**

A local-first, modular auditory pipeline for agent systems.

```text
Audio input → PCM16 / 16 kHz / mono → VAD → local STT → HearEvent → sink
```

## M1 — Hears words

Status: **G0 HOLD — documentation seed only. No implementation or release.**

The owner-supplied [EAR-M1.0 specification](SPEC.md) is frozen. [ERRATA.md](ERRATA.md) records proposed clarifications; [LEDGER.md](LEDGER.md) records evidence and gate decisions. The original M1 proposal was unavailable for comparison. Construction remains blocked pending its recovery or explicit owner approval of an amended G0 baseline.

| Gate | Status |
|---|---|
| G0 Specification verification | HOLD |
| G1 Unit and fixture integration | Locked |
| G2 Held-out real-environment WER | Locked |
| G3 Target-machine latency | Locked |
| G4 Live microphone soak | Locked |
| G5 M2 handoff | Locked |

See [G0 review](docs/G0-review.md) for requirements and evidence.

### Boundary

AgentEar perceives speech; a downstream brain interprets it. A transcript is untrusted input, never proof of identity or authority to act, persist memory, or invoke tools. No audio collection, cloud transcription, external integration or microphone access has been performed by this documentation seed.

Public visibility does not imply a software license; no license has been selected yet. Scope excludes diarization, prosody, music, ambient classification and multimodal fusion.
