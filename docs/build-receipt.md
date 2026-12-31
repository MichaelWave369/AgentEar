# Forge receipt — M1 candidate v0.1.0

Controlling spec EAR-M1.0 + 14 errata; prerequisite G0 commit f81a6b44cf1e08cde2f7a60506b2a0d7a8fc5910. User directed adoption of useful merged packet and continuation. Original proposal comparison attributed to Juno; not retrieved directly.

## Prior local working-session evidence (NOT exact published revision)
- Python 3.12.16; numpy 2.3.5, PyYAML 6.0.3, websockets 16.0.
- `python -m unittest discover -v`: 20 tests collected, 19 passed, 1 skipped (PyAV unavailable).
- Mock detector and mock STT verified orchestration only; not real recognition.
- Separately real loopback WS message observed: seq 1, text "loopback proof". No remote endpoint or live microphone touched.
- FFmpeg/flite generated synthetic clean, noisy, silence, clatter WAVs outside Git.
- Dependency attempts failed: initial torch resolution included CUDA packages and did not yield importable dependencies; later separate lightweight and official CPU wheel attempts killed with exit 137. No dependency installation success claimed.
- Environment disconnected and went offline before exact candidate hash, real inference run or copy-out. Source reconstructed from tool session; not byte-verified. Connector writes are distinct from tests.

## Requirement register
R1 capture: authored mic, WAV/PyAV file/stream, PCM and bounded queue; live mic and actual resampling unverified.
R2 VAD: authored stateful Silero wrapper/segmenter. Prior fake-detector checks only.
R3 STT: authored CPU faster-whisper wrapper; prior fake generator check only, actual model unverified.
R4 events/sinks: authored; prior serializer and actual local loopback evidence only. New redirect-blocking subclass unverified; test denial of redirects before remote use. No agent-brain connection.
R5: bounded histograms and actual configured-sink harness authored; no WaveLab latency or CPU inference proof. Speech-end is a VAD estimate; capture timestamp is approximate. File stream clock may drift.
R6: YAML, structured logs, consent-gated interactive foreground, stop/mute and timeout. Native device cleanup/in-flight cancellation unverified. Mute cannot retract an already initiated transport send. Shutdown timeout reports failure; native model work may continue until process exit. No private audio persisted by this project by default.

Known remaining work: strict config negative tests, overflow/backpressure and mute race tests, redirect/TLS and failure injection, file stream/resampling on target, real fixture verification, G2/G3/G4, independent review. G4 requires manual resource measurement and observed sink continuity; not automated. No license chosen.

## Wayne handoff

Candidate is unsigned draft, not release. Reviewer should pin exact PR SHA, re-run contract tests, challenge security boundaries and real-model fixture path, then run target crucibles with consent. No model integration or deployment. Human release authority remains Mikey.
