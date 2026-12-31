# FR01 — WaveLab M1 field procedure

This is field tooling, not field evidence. No microphone is opened during unit tests. The existing G2/G3 harnesses remain authoritative. The optional supervised G4 harness adds aggregate observation, not automated G4 promotion. Run only after reviewing the exact candidate and on the actual target machine.

## 1. Prepare

Use the README setup on an owner-approved checkout on D:. Do not overwrite an existing installation or change other projects. Verify Git commit and a clean tracked tree before the attempt; record Python, dependency versions, CPU, RAM, Windows version, chosen audio device and model identifier locally. Create private/ (ignored by Git) and copy config.yaml to local-config.yaml (ignored). Review device and source; select mic and stdout, keep transcript_debug false. Prefetch the selected model with explicit operator authorization as described in the README; then set stt.local_files_only: true. No automatic download or remote sink in the soak harness.

Record consent from everyone who may be captured. Do not record private conversation, non-consenting people or background speech without permission. Keep permission, references, configuration, audio and raw outputs privately on the target; do not upload or commit them. Disable terminal transcript capture and screen recording before any live test. The stdout sink deliberately shows text in the terminal.

## 2. G2 held-out accuracy

Collect at least 20 distinct clean AND 20 distinct noisy speech utterances in the actual environment, one per file. Use independently checked references and a private manifest (tests/fixtures/README.md). Keep the set held out from model or VAD tuning. If a setting changes after observing results, retain the failed result and prepare a new disjoint target set for the final evaluation.

From the reviewed checkout, in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m tests.crucible.field_preflight --manifest private/heldout.json
.\.venv\Scripts\python.exe -m tests.crucible.test_accuracy --manifest private/heldout.json --config local-config.yaml
```

Preflight rejects duplicate IDs, paths and exact audio bytes, missing consent flags, empty normalized references, paths outside private/, and insufficient category counts. It does not decode audio or establish actual consent, environment, distinct semantic material or reference correctness. The result is structural only. Review the unchanged held-out corpus locally before inference. Record aggregate WER, numerator/denominator and failures. Select another configuration only by recorded decision rather than silently retuning against the held-out set.

## 3. G3 real configured sink

Only after G2 passes, use the same verified configuration and reviewed corpus. For the first local proof use stdout; do not connect a real agent or remote network receiver. This command emits transcript text to stdout: keep it in the live terminal, not an uploaded log.

```powershell
.\.venv\Scripts\python.exe -m tests.crucible.test_latency --manifest private/heldout.json --config local-config.yaml --configured-sink
```

Inspect both p95 upper bins, each < 2,000 ms, event/sample counts, errors and provenance. Collector-only results cannot pass. If stderr is saved, review the file privately for unexpected content before sharing any aggregate receipt.

## 4. G4 supervised live soak

Only after G3 passes; use the same approved local configuration. A supervised sixty-minute run requires ongoing room consent and periodic voluntary speech. Do not leave the device unattended. If consent changes or anyone enters who has not consented, immediately press Enter or Ctrl+C; an aborted run cannot pass. Choose a fresh filename each attempt.

```powershell
.\.venv\Scripts\python.exe -m tests.crucible.soak_gate --config local-config.yaml --out private/g4-attempt-01.json --room-consent
```

The runner requires interactive stdin/stdout/stderr and a typed CONSENT confirmation; it selects no remote sink and refuses uncached model configuration. It samples process RSS after model initialization, throughout capture and at shutdown; peak is sampled, not an exact high-water mark. Timing begins after first processed audio, checks progress, and requires 3,600 seconds of capture observation. Successful stdout print sequence is counted without retaining event objects; this is not an independent downstream observer or proof of WS delivery. It writes a private aggregate JSON marker/result with no transcript text. A receipt is never a gate pass: pass is always false. REVIEW_REQUIRED means automated criteria did not raise a failure; no release follows.

Review all counters, clean shutdown, >0 observed events, gapless emitted sequence, elapsed duration, process RSS growth <= 10%, capture progress and sampling. Explicit consent-stop discards are counted and must be reviewed. An independent operator must witness the configured output and confirm release/reopen of the audio device (after separate consent for any new capture); report the result rather than inferring it from a thread exit. Record lock/sleep/power interruptions or unexplained drops as failures. Retain failed attempts.

## 5. G5 boundary

Attach reviewed aggregate measurements to the ledger, including exact revision/config provenance and the owner-reviewed environment details. Never publish private fixture data or transcripts. Only mark G0–G4 PASS on appropriate evidence and then separately approve G5. The FR01 utilities and synthetic unit tests do not advance any gate, and no host or sensory integration is enabled.
