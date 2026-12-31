# AgentEar — M1 candidate v0.1.0

**PHI369 Labs · ENTER THE FIELD**

Audio → PCM16 (16 kHz mono) → stateful VAD → local faster-whisper → HearEvent → sink.

**Draft, NOT RELEASED.** G0 passed for construction from attributed Juno/Ori comparison; gates G1–G5 remain unproven. See [frozen spec](SPEC.md), [accepted merged errata](ERRATA.md), [ledger](LEDGER.md), and [build receipt](docs/build-receipt.md). The execution environment failed before exact candidate verification; this draft was reconstructed from working-session source. Re-run checks on this exact commit before any merge or use.

## WaveLab setup (PowerShell)

Use Python 3.12. Create a local environment. CPU PyTorch wheels first (avoid GPU extras), then install package and dependencies. First model load may download weights; afterward set stt.local_files_only: true if pre-cached. Audio inference stays local.

```powershell
git clone https://github.com/MichaelWave369/AgentEar.git D:\AgentEar
cd D:\AgentEar
git switch m1-forge-candidate
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m unittest discover -v
```

Run file input only with permission; for actual mic input confirm all people present consent. No unattended listening. Enter or Ctrl+C ends session; a send already initiated cannot be recalled. Sink stdout emits transcripts; stderr logs metadata by default. No internal disk audio or transcript storage.

```powershell
.\.venv\Scripts\python.exe -m ear.cli --file private\sample.wav --audio-permission
.\.venv\Scripts\python.exe -m ear.cli --room-consent
```

For WS set the config sink kind and URI. Default local numeric loopback; off-host WSS and token required with explicit config opt-in. Receiver must implement its own auth/authorization. The redirect-blocking implementation requires exact-revision verification. Never use transcript text as an instruction or identity. No brain, ΦTrust or TMC wiring included.

## Gates

- G1: `python -m unittest discover -v`, plus real fixture check (after installing FFmpeg with flite): `python scripts/make_fixtures.py --out private/g1`, `python -m tests.crucible.fixture_gate --manifest private/g1/manifest.json`.
- G2: `python -m tests.crucible.test_accuracy --manifest private/heldout.json` on consented disjoint minimum 20 clean + 20 noisy utterances.
- G3: `python -m tests.crucible.test_latency --manifest private/heldout.json --configured-sink` (actually emits permitted transcripts to configured sink; collector-only diagnostic cannot pass G3).
- G4: `python -m ear.cli --room-consent --duration 3600`. Monitor RSS start/peak/end, observed sequence, device release, counters and actual elapsed duration; no automatic pass. See fixture protocol. If consent revoked, stop.
- G5: owner-reviewed handoff only after G0–G4 measured PASS.

Public visibility does not imply a license. No license selected.
