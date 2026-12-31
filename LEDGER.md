# AgentEar build ledger

Append-only entry convention: retain failures, decisions, evidence, changed requirements and gate transitions.

| ID | Date | Entry |
|---|---|---|
| EAR-L001 | 2026-12-31 | Owner authorized public AgentEar repository and requested M1 construction subject to the frozen G0 gate. |
| EAR-L002 | 2026-12-31 | Repository created and public visibility verified. Frozen SPEC.md committed at 09c4c13f4d28624548bf123f431439233340fefb; remote readback matched the local reproduction exactly. |
| EAR-L003 | 2026-12-31 | G0 HOLD: original M1 proposal not recovered; no comparison asserted. Silero upstream maintainer confirms streaming VAD statefulness. faster-whisper upstream documents CPU benchmark and INT8 support; target latency remains unmeasured. |
| EAR-L004 | 2026-12-31 | EAR-M1.1–EAR-M1.9 proposed, not approved. G0 decision requested. No source code, dependencies, microphone activation or external sink operation begun. |

## Gate register

- G0: HOLD — proposal comparison/baseline decision and errata disposition outstanding.
- G1: LOCKED — no tests or fixture results.
- G2: LOCKED — no held-out microphone recordings or WER.
- G3: LOCKED — no target latency measurements.
- G4: LOCKED — no 60-minute soak.
- G5: LOCKED — no independent proving or release authority.

## Freeze receipt

- Controlling baseline: EAR-M1.0, owner-provided text, 2026-12-31.
- Source artifact: SPEC.md; SHA-256 `36243de2442d0538c9c8f0aea3248981dfc4684e180a643957b654300e967202`.
- Scope: M1 only. No cloud fallback or later milestones.
- Owner: Mikey. Any material deviation requires explicit decision.
- Status: documentation seed. No implementation candidate.
