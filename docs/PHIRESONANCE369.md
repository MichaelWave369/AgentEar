# Operation ΦResonance369 — integration roadmap

Status: proposed integration program; FR01 field tooling candidate only. No live consumer adapters or new milestone authority. The frozen [SPEC](../SPEC.md), [ERRATA](../ERRATA.md) and [LEDGER](../LEDGER.md) control M1.

AgentEar is a speech-perception engine. PHIAudio is a sibling audio-processing/rendering engine. Consuming applications own their own permissions, routing, session lifecycles and visible user interaction. No ambient household microphone service, shared transcript store, or new identity system.

| Proposed rung | Destination / minimum deliverable | Gate |
|---|---|---|
| FR00 | Public architecture / integration map | Review only |
| FR01 | WaveLab M1 G2 accuracy, G3 latency, G4 soak, G5 handoff | Measured gates, owner review |
| FR02 | Versioned receiver-side observation contract and synthetic negative tests | Separate design review; no live routing |
| FR03 | Commonline bounded PCM16 recognition provider | Host lease/consent and existing pilot freeze; post-M1 |
| FR04 | PHircQ editable chat draft; PhiMadaPrime editable office brief | Separate explicit Send/Submit; post-M1 |
| FR05 | Vessie SOMA selected-context intake, Infinite Home read-only status | No auto-start or ambient listening; current host manifest and authorization |
| FR06 | PHIAudio shared formats, PhiAgora authorized-file transcription, ParaCut/WaveForge captions | Separate file rights, batch timing and processing qualification |
| FR07 | Infinite Porch trusted-peer routing / Infinite Commons approved artifact exchange; InfiniteInterconnects research | Explicit per-hop grants, no implicit fanout; security and peer qualification |
| FR08 | Selective TMC/remembered notes, PhiOS proposals, PhiVoice AAC drafts, further modalities | Independent retention/actuation grants; no automatic execution |

Additional potential consumers: JukeBot (reviewed request draft), PhiTrip (existing playback-analysis interoperability), Pulse369 and YOU DON'T KNOW Φ (explicit spoken choices). Each is independently optional.

## First adapter, after release

Commonline's documented P0-p listening flow already accepts a five-second bounded 16 kHz mono PCM16 clip under a one-use listening lease; P0-q requires distinct reply authorization. Test an optional local AgentEar transcriber for an already authorized clip, not a second microphone or a replacement conversation stack. Clip mode must be separately qualified: bypassing streaming VAD changes the measurement scope. Keep the existing recognizer(s) and frozen pilot intact. Before implementing, inspect and pin the actual host interface and obtain separate scoped approval.

## Contract design requirements (not implementation)

- Keep the M1 HearEvent unchanged. A receiver-side host may later bind a run identifier, exact recipient/session scope, consent lease, purpose and expiration using independently validated session state.
- Treat text as inert untrusted sensory data: not identity, authority, executable instructions, or retention consent.
- Reject stale, duplicate, oversized, malformed, wrong-recipient and revoked observations; bounded queues and replay state.
- Distinguish generated, emitted, received and admitted. WebSocket send completion is not a receiver acknowledgement.
- No transcript by default in logs, public CI, receipts or memory. No silent fallback, auto-reply, remote processing, tool call, file write, publication, or transitive authority.
- Mock and negative tests precede actual audio; target latency and host isolation must be separately measured.

## Present work

See [WaveLab field protocol](WAVELAB_FIELD.md). G1 historical evidence is unchanged; no integration, G2–G5 or M2 claim follows from this document. Every integration begins with a scoped PR, exact source and destination revision, test evidence and human review.
