# AgentEar — M1 candidate v0.1.0

**PHI369 Labs · ENTER THE FIELD**

Audio → PCM16 (16 kHz mono) → stateful VAD → local faster-whisper → HearEvent → sink.

**M1 candidate, NOT RELEASED.** G0 passed for construction from attributed Juno/Ori comparison. G1 passed on GitHub's Linux CPU runner: 20/20 contract tests, 6/6 synthetic speech files emitted an event, 0/3 non-speech files emitted events, no reported drops. [G1 receipt](docs/evidence/g1-2026-12-31.json) · [GMED PR #2](https://github.com/MichaelWave369/AgentEar/pull/2). G2–G5 remain unproven; next is consented WaveLab accuracy. See [frozen spec](SPEC.md), [accepted merged errata](ERRATA.md), [ledger](LEDGER.md), and [historical build receipt](docs/build-receipt.md).

## WaveLab setup (PowerShell)

Use Python 3.12. Create a local environment. CPU PyTorch wheels first (avoid GPU extras), then install package and dependencies. First model load may download weights; afterward set stt.local_files_only: true if pre-cached. Audio inference stays local.

```powershell
git clone https://github.com/MichaelWave369/AgentEar.git D:\AgentEar
cd D:\AgentEar
git switch main
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.5.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m unittest discover -v
```

Run file input only with permission; for actual mic input confirm all people present consent. No unattended listening. Enter or Ctrl+C ends session; a send already initiated cannot be recalled. Sink stdout emits transcripts; stderr logs metadata by default. No internal disk audio or transcript storage.

```powershell
.\.venv\Scripts\python.exe -m ear.cli --file private\sample.wav --audio-permission
.\.venv\Scripts\python.exe -m ear.cli --room-consent
```

For WS set the config sink kind and URI. Default local numeric loopback; off-host WSS and token required with explicit config opt-in. Receiver must implement its own auth/authorization. The redirect-blocking implementation requires exact-revision verification. Never use transcript text as an instruction or identity. No brain, ΦTrust or TMC wiring included.

## ΦResonance369 · FR01 field preparation

See [WaveLab field procedure](docs/WAVELAB_FIELD.md) for private held-out manifest preflight and a supervised, metadata-only soak receipt. See the [integration roadmap](docs/PHIRESONANCE369.md) for proposed post-M1 consumer adapters. Neither the tooling nor the roadmap advances any gate.

## Gates

- G1: `python -m unittest discover -v`, plus real fixture check (after installing FFmpeg with flite): `python scripts/make_fixtures.py --out private/g1`, `python -m tests.crucible.fixture_gate --manifest private/g1/manifest.json`.
- G2 (next): record a disjoint, consented held-out set of at least 20 clean and 20 noisy utterances in the actual WaveLab environment, not synthetic G1 clips. Use the [local manifest protocol](tests/fixtures/README.md) and run `python -m tests.crucible.test_accuracy --manifest private/heldout.json`. Keep recordings and reference text local; share only aggregate results with the ledger.
- G3: `python -m tests.crucible.test_latency --manifest private/heldout.json --configured-sink` (actually emits permitted transcripts to configured sink; collector-only diagnostic cannot pass G3).
- G4: `python -m ear.cli --room-consent --duration 3600`. Monitor RSS start/peak/end, observed sequence, device release, counters and actual elapsed duration; no automatic pass. See fixture protocol. If consent revoked, stop.
- G5: owner-reviewed handoff only after G0–G4 measured PASS.

Public visibility does not imply a license. No license selected.
