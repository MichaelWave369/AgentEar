# Fixture protocol

No private audio or transcript belongs in Git. Generate public-safe synthetic fixtures with `python scripts/make_fixtures.py --out private/g1` (FFmpeg with flite). It creates clean speech, noisy speech, silence and synthetic non-vocal clatter. Add permitted non-vocal music and other negatives separately. Synthetic recordings cannot pass G2.

Use disjoint, consented held-out WaveLab set at least 20 clean + 20 noisy utterances, one per file. Verify references with human listeners. Manifest JSON array: {"id":"clean-01","path":"clean-01.wav","category":"clean","reference":"The ear hears words.","consented":true}. Non-speech reference empty. Keep private.

G1 requires unit checks and real-model fixtures. Vocal music is speech-like, not negative. G4 requires actual 60-minute mic run, RSS baseline/end (<=10% growth), observed gapless event delivery, device release and explained drops. Use local monitoring; do not run unattended or preserve unwanted transcripts.
