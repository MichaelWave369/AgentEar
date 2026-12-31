# Proposed errata — EAR-M1.0

**All proposals below are PENDING owner disposition.** SPEC.md remains untouched. No implementation authorization is implied. Identifiers become normative only once explicitly accepted in the ledger. If accepted, the original clauses remain preserved for audit.

| ID | Affected clauses | Proposed resolution | Classification |
|---|---|---|---|
| EAR-M1.1 | Claims; R2.1 | Correct the VAD claim: Silero maintains streaming model state. Use per-source state; reset at stream boundaries and discontinuities, and test reset policy. Use appropriate 512-sample frames at 16 kHz for the selected version. | Claim |
| EAR-M1.2 | R5.1; G3 | Record monotonic end-of-speech to actual successful emission and VAD-close to successful emission separately. Require both p95 < 2.0 s; report misses and sink failures rather than excluding them silently. Use a bounded histogram and report sample count. | Verification |
| EAR-M1.3 | R4; G1/G4 | Allocate per-run seq from 1 once per generated event, no silent reuse. Treat generated continuity separately from delivery continuity; log failed delivery by seq. WebSocket success means transport send completed, not receipt acknowledgement. G4 requires gapless observed output for the configured sink, no unexplained drops. | Architecture |
| EAR-M1.4 | R1–R3; R6 | Separate capture, segmentation and STT/sink consumers with bounded queues; never run model or network work in a device callback. Configure capacity and maximum utterance length. Explicitly log/count overflow; reset segmentation on missing frames; split long speech with a logged boundary rather than unbounded growth. | Architecture |
| EAR-M1.5 | R3/R4 | Use null confidence by default: model scores are not calibrated transcript correctness probabilities. Preserve the schema. | Contract |
| EAR-M1.6 | R6.1 | Metadata-only structured logs on stderr by default: stage, timing, counts, lengths, error codes. Transcript debug logging must be explicit opt-in; never log raw audio or secret-bearing URLs. stdout is reserved for event JSON. No telemetry or default disk recording. | Privacy |
| EAR-M1.7 | R6.3 | Stop source and release device first, then drain queued frames, flush VAD, drain closed utterances, close sink; configurable bounded timeouts, log abandoned work, report failed shutdown. Handle SIGINT/SIGTERM. | Operations |
| EAR-M1.8 | G2 | Held-out minimum 20 utterances per category (clean and noisy). Record reference transcripts, source consent, hardware/config and corpus-level WER = (S+D+I)/N. Normalize consistently (Unicode NFKC, casefold, punctuation to spaces, whitespace collapse); count missing output as deletions and extra output as insertions. Hold private real-world recordings outside public Git. | Verification |
| EAR-M1.9 | R2/R3/R4; G1 | Measure false speech segment, blank STT result and hallucinated non-speech event separately. Successful blank transcript does not become an actionable event; log/count the suppression. G1 still requires no non-speech fixture events and all speech fixtures to produce events. | Contract |

Additional pending decision: the owner must either provide the original M1 proposal or explicitly amend the G0 baseline to EAR-M1.0 plus accepted errata. The absence of the original proposal is not evidence of agreement.

Evidence sources:
- [Silero maintainer streaming explanation](https://github.com/snakers4/silero-vad/discussions/504)
- [faster-whisper upstream benchmarks and CPU usage](https://github.com/SYSTRAN/faster-whisper)

These upstream references establish behavior in their reported contexts, not this project's CPU performance, accuracy, resource usage, or gate results.
