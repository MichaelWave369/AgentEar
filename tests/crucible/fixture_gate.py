"""G1 real-model fixture gate. Never uses fake VAD or STT."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from .common import run_cases, provenance

# A gate must not pass on an empty or incomplete corpus.
REQUIRED = {"clean": 3, "noisy": 3, "non_speech": 3}
NEGATIVES = {"long-silence", "clatter", "instrumental-tones"}
FAIL_COUNTERS = ("delivery_failures", "stt_failures", "capture_queue_drops",
                 "utterance_queue_drops", "raw_capture_drops", "device_overruns",
                 "capture_discontinuities", "unstamped_chunks", "shutdown_timeouts",
                 "discontinuity_partial", "forced_boundaries", "muted_chunks",
                 "muted_utterances")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--config", default="config.yaml")
    args = parser.parse_args()
    counts = Counter()
    failures = []
    rows = []
    negatives = set()
    for case, events, metrics, _ in run_cases(args.config, args.manifest):
        cat = case["category"]
        counts[cat] += 1
        seq = [event.seq for event in events]
        counters = metrics["counts"]
        actual_hash = hashlib.sha256(case["resolved"].read_bytes()).hexdigest()
        reasons = []
        if case.get("sha256") != actual_hash:
            reasons.append("fixture_hash_missing_or_mismatch")
        if cat == "non_speech":
            negatives.add(case["id"])
            counts["non_speech_vad_segments"] += counters.get("closed_utterances", 0)
            counts["non_speech_blank_transcripts"] += counters.get("blank_transcripts", 0)
            counts["non_speech_emitted_events"] += len(events)
        if bool(events) != (cat != "non_speech"):
            reasons.append("unexpected_event_presence")
        if seq != list(range(1, len(events)+1)):
            reasons.append("sequence_gap")
        if any(not e.text.strip() or e.confidence is not None or e.type != "hear.utterance" for e in events):
            reasons.append("invalid_event_contract")
        if counters.get("generated", 0) != len(events) or counters.get("delivered", 0) != len(events):
            reasons.append("delivery_accounting")
        reasons.extend(k for k in FAIL_COUNTERS if counters.get(k, 0))
        if reasons:
            failures.append({"id": case["id"], "reasons": reasons})
        rows.append({"id": case["id"], "category": cat, "sha256": actual_hash,
                     "events": len(events), "seq": seq, "counts": counters,
                     "latency_diagnostic": metrics["latency"], "pass": not reasons})
    if not NEGATIVES <= negatives:
        failures.append({"id": "manifest", "reasons": ["required_negative_fixtures_missing"]})
    if any(counts[k] < n for k, n in REQUIRED.items()):
        failures.append({"id": "manifest", "reasons": ["insufficient_category_coverage"]})
    report = {"gate": "G1-real-fixtures", "pass": not failures, "counts": dict(counts),
              "cases": rows, "failures": failures, "provenance": provenance(args.config),
              "manifest_sha256": hashlib.sha256(Path(args.manifest).read_bytes()).hexdigest(),
              "scope": "synthetic fixture event coverage; not WER, G3, real microphone or release proof"}
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
