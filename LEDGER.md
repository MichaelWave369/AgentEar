# AgentEar build ledger

Append-only entry convention: retain failures, decisions, evidence, changed requirements and gate transitions.

| ID | Date | Entry |
|---|---|---|
| EAR-L001 | 2026-12-31 | Owner authorized public AgentEar repository and requested M1 construction subject to the frozen G0 gate. |
| EAR-L002 | 2026-12-31 | Repository created and public visibility verified. Frozen SPEC.md committed at 09c4c13f4d28624548bf123f431439233340fefb; remote readback matched the local reproduction exactly. |
| EAR-L003 | 2026-12-31 | G0 HOLD: original M1 proposal not recovered; no comparison asserted. Silero upstream maintainer confirms streaming VAD statefulness. faster-whisper upstream documents CPU benchmark and INT8 support; target latency remains unmeasured. |
| EAR-L004 | 2026-12-31 | EAR-M1.1–EAR-M1.9 proposed, not approved. G0 decision requested. No source code, dependencies, microphone activation or external sink operation begun. |

| EAR-L005 | 2026-12-31 | Owner supplied merged Ori/Juno packet and directed review, use and continuation; adopted 13 errata with explicit technical refinements, plus EAR-M1.14 deferral (noise filtering and echo cancellation). Prior proposals preserved in Git history. |
| EAR-L006 | 2026-12-31 | G0 PASS for bounded construction: frozen spec exact readback; comparison supplied by Juno (reported two-text review; original proposal not independently available to builder); all reported discrepancies resolved in errata. If primary evidence later conflicts, reopen G0. No implementation begun in this commit. |

| EAR-L007 | 2026-12-31 | Local Forge authored pipeline, tests and real-model harnesses. Local pre-recovery draft: unittest discover ran 20 tests, 19 passed, one PyAV skip; fake models used for orchestration. Real loopback WebSocket delivered JSON. FFmpeg/flite generated four synthetic fixtures. No target/hardware inference. |
| EAR-L008 | 2026-12-31 | Dependency installation attempted; pip attempted large GPU-enabled torch dependency downloads, no required packages became importable; two workspace-targeted attempts exited 137. Workspace ran out of temporary resources, then exec-server disconnected and environment marked offline. Cache cleanup was not authorized and not performed. |
| EAR-L009 | 2026-12-31 | Recovered a draft candidate from the working-session source via GitHub connector, including unverified redirect rejection and configured-sink latency harness. No exact byte comparison against offline tested draft possible. Re-run checks on this commit; do not inherit prior results. |

## Gate register

- G0: PASS for M1 construction — attributed comparison and owner-directed errata adoption; see docs/G0-review.md.
- G1: HOLD — prior draft unit evidence exists, exact candidate and real-model fixture results pending.
- G2: LOCKED — no held-out recordings or WER.
- G3: LOCKED — no WaveLab latency.
- G4: LOCKED — no live soak.
- G5: LOCKED — no handoff or release.

## Freeze receipt

- Controlling baseline: EAR-M1.0 + approved ERRATA.md.
- Source artifact: SPEC.md; SHA-256 `36243de2442d0538c9c8f0aea3248981dfc4684e180a643957b654300e967202`.
- Scope: M1 only; owner Mikey retains release authority.
- Status: reconstructed M1 draft candidate; not independently proven or released.
