"""FR01: supervised local stdout soak evidence. Never promotes G4."""
import argparse
import json
import signal
import sys
import threading
import time
from pathlib import Path

DURATION = 3600
FAIL_COUNTERS = (
    "stt_failures", "delivery_failures", "capture_queue_drops",
    "utterance_queue_drops", "raw_capture_drops", "device_overruns",
    "capture_discontinuities", "unstamped_chunks", "shutdown_timeouts",
    "discontinuity_partial", "missing_latency", "invalid_latency",
)

class ObserveStdout:
    """Count successful configured stdout emissions; retain no event objects."""
    def __init__(self, delegate):
        self.delegate = delegate
        self.observed = self.sequence_errors = 0

    def emit(self, event):
        if self.delegate.emit(event) is False:
            return False
        self.observed += 1
        if event.seq != self.observed:
            self.sequence_errors += 1
        return True

    def close(self):
        self.delegate.close()


def assess(*, elapsed, rss_start, rss_peak, rss_end, observed, sequence_errors,
           counts, stop_ok, reason, samples, max_sample_gap):
    """Conservative candidate criteria, not proof of independent device release."""
    failures = []
    if reason != "duration" or elapsed < DURATION:
        failures.append("incomplete_duration")
    if not stop_ok:
        failures.append("shutdown_failed")
    if (rss_start <= 0 or rss_end <= 0 or
            rss_peak < max(rss_start, rss_end) or rss_end > rss_start * 1.10):
        failures.append("rss_boundary")
    if samples < 2 or max_sample_gap > 5:
        failures.append("insufficient_rss_sampling")
    if observed < 1 or sequence_errors or counts.get("generated", 0) != observed or counts.get("delivered", 0) != observed:
        failures.append("sequence_or_delivery_accounting")
    if not counts.get("capture_chunks"):
        failures.append("no_capture")
    failures.extend(key for key in FAIL_COUNTERS if counts.get(key, 0))
    return failures


def private_output(path):
    """Require an exclusive, new report under this checkout's ignored private/."""
    root = Path.cwd().resolve()
    private = root / "private"
    target = Path(path).resolve()
    if private.resolve() != private or not target.is_relative_to(private) or target == private:
        raise ValueError("output must be inside local private/")
    if target.suffix != ".json":
        raise ValueError("output must be JSON")
    if not target.parent.is_dir():
        raise ValueError("create the private output directory first")
    return target


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", default="config.yaml")
    p.add_argument("--out", required=True)
    p.add_argument("--room-consent", action="store_true")
    a = p.parse_args(argv)
    if not a.room_consent or not all(s.isatty() for s in (sys.stdin, sys.stdout, sys.stderr)):
        p.error("supervised room consent and an interactive terminal are required")
    from ear.config import load_config
    from ear.pipeline import EarPipeline
    from ear.sinks import StdoutSink
    from ear.metrics import Log
    from tests.crucible.common import provenance
    import psutil
    try:
        target = private_output(a.out)
        cfg = load_config(a.config)
        if (cfg.capture.kind != "mic" or cfg.sink.kind != "stdout" or
                cfg.sink.allow_remote or cfg.operations.transcript_debug or
                not cfg.stt.local_files_only):
            raise ValueError("local cached CPU model, mic, stdout and metadata-only logs required")
        prov = provenance(a.config)
        if target.exists():
            raise FileExistsError("choose a fresh receipt")
    except Exception as exc:
        print("Preflight rejected:", type(exc).__name__, file=sys.stderr)
        return 1
    print("60-minute supervised microphone run. Transcripts appear on screen only; disable terminal recording. All present must consent. Enter ends the run immediately.", file=sys.stderr)
    if input("Type CONSENT to proceed: ") != "CONSENT":
        return 1
    # Reserve a new receipt before model initialization; never overwrite prior evidence.
    try:
        report_file = target.open("x", encoding="utf-8")
    except OSError:
        print("Cannot reserve fresh receipt.", file=sys.stderr)
        return 1

    with report_file:
        receipt = {"gate": "G4", "status": "INCOMPLETE", "pass": False,
                   "scope": "supervised local stdout; manual independent review required",
                   "provenance": prov}
        # Flush a conservative marker so aborted initialization cannot look like a pass.
        report_file.write(json.dumps(receipt, indent=2) + "\n")
        report_file.flush()
        stop = threading.Event()
        pipe = None
        def request_stop(*_):
            stop.set()
            if pipe is not None:
                pipe.mute()
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, request_stop)
        try:
            observer = ObserveStdout(StdoutSink())
            pipe = EarPipeline(cfg, room_consent=True, sink=observer, log=Log())
            proc = psutil.Process()
            rss_start = rss_peak = proc.memory_info().rss
            samples = 1
            max_gap = 0.0
            last_sample = time.monotonic()
            elapsed = 0.0
            started = last_progress = None
            previous_chunks = 0
            reason = "cancelled"
            def keyboard():
                try:
                    sys.stdin.readline()
                finally:
                    request_stop()
            threading.Thread(target=keyboard, daemon=True).start()
            print("LISTENING — Enter or Ctrl+C to MUTE / END.", file=sys.stderr, flush=True)
            if not stop.is_set():
                pipe.start()
                startup = time.monotonic()
                while True:
                    now = time.monotonic()
                    if stop.is_set():
                        reason = "cancelled"
                        break
                    if pipe.done.is_set() or pipe.source.done.is_set() or pipe.fatal:
                        reason = "unexpected_pipeline_exit"
                        break
                    counts = pipe.metrics.snapshot()["counts"]
                    chunks = counts.get("capture_chunks", 0)
                    if chunks > previous_chunks:
                        if started is None:
                            started = now  # conservative: first processed audio, not start request
                        last_progress = now
                        previous_chunks = chunks
                    if started is None and now-startup > 15:
                        reason = "capture_start_timeout"
                        break
                    if last_progress is not None and now-last_progress > 5:
                        reason = "capture_stalled"
                        break
                    if now-last_sample >= 1:
                        max_gap = max(max_gap, now-last_sample)
                        last_sample = now
                        rss_peak = max(rss_peak, proc.memory_info().rss)
                        samples += 1
                    if started is not None:
                        elapsed = now-started
                        if elapsed >= DURATION:
                            reason = "duration"
                            break
                    stop.wait(.1)
            pipe.mute()
            print("MUTED — releasing microphone.", file=sys.stderr, flush=True)
            stop_ok = pipe.stop(discard=True)
            rss_end = proc.memory_info().rss
            rss_peak = max(rss_peak, rss_end)
            max_gap = max(max_gap, time.monotonic()-last_sample)
            counts = pipe.metrics.snapshot()["counts"]
            failures = assess(elapsed=elapsed, rss_start=rss_start, rss_peak=rss_peak,
                rss_end=rss_end, observed=observer.observed,
                sequence_errors=observer.sequence_errors, counts=counts,
                stop_ok=stop_ok, reason=reason, samples=samples,
                max_sample_gap=max_gap)
            if counts.get("muted_chunks", 0) or counts.get("muted_utterances", 0):
                # These are explicit consent-revocation discards; final reviewer checks accounting.
                receipt["consent_stop_discards"] = {k: counts.get(k, 0) for k in ("muted_chunks", "muted_utterances")}
            receipt.update(status="REVIEW_REQUIRED" if not failures else "FAILED_OR_INCOMPLETE",
                elapsed_seconds=elapsed, stop_reason=reason, shutdown_clean=stop_ok,
                rss_bytes={"start": rss_start, "peak_sampled": rss_peak, "end": rss_end},
                rss_samples=samples, max_sample_gap_seconds=max_gap,
                successful_stdout_emissions=observer.observed,
                sequence_errors=observer.sequence_errors, counts=counts,
                failures=failures, manual_checks=["operator witnessed stdout sequence and consent",
                    "independent mic reopen/release check", "review all drop counters and target provenance"])
        except BaseException as exc:
            request_stop()
            if pipe is not None:
                try:
                    pipe.stop(discard=True)
                except Exception:
                    pass
            receipt.update(status="FAILED_OR_INCOMPLETE", error_type=type(exc).__name__)
        report_file.seek(0)
        report_file.write(json.dumps(receipt, indent=2, allow_nan=False) + "\n")
        report_file.truncate()
        report_file.flush()
    print("G4 evidence:", receipt["status"], "(not a gate pass)", file=sys.stderr)
    return 0 if receipt["status"] == "REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
