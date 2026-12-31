"""Generate deterministic, non-private synthetic G1 fixtures. Not G2 data."""
import argparse
import hashlib
import json
import subprocess
import wave
from pathlib import Path
import numpy as np

RATE = 16000
SEED = 369
PHRASES = (
    "Agent ear hears words.",
    "Please record the temperature in the room.",
    "The network is ready for another test.",
)

def write(path, x):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(np.clip(x, -32768, 32767).astype("<i2").tobytes())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="private/g1")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    cases = []

    def add(identifier, category, reference, signal):
        path = out / (identifier + ".wav")
        write(path, signal)
        cases.append({"id": identifier, "path": path.name, "category": category,
                      "reference": reference, "consented": True,
                      "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})

    for i, phrase in enumerate(PHRASES, 1):
        temp = out / f"tts-{i}.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "lavfi",
                        "-i", f"flite=text={phrase}:voice=slt", "-ar", str(RATE), "-ac", "1",
                        "-c:a", "pcm_s16le", str(temp)], check=True)
        with wave.open(str(temp), "rb") as f:
            x = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2")
        x = np.concatenate((np.zeros(RATE//2), x, np.zeros(RATE)))
        add(f"clean-{i:02}", "clean", phrase, x)
        add(f"noisy-{i:02}", "noisy", phrase, x + rng.normal(0, 450, len(x)))
        temp.unlink()

    add("long-silence", "non_speech", "", np.zeros(10 * RATE))
    clatter = np.zeros(4 * RATE)
    for idx in (2000, 12000, 24000, 36000, 52000):
        clatter[idx:idx+300] = rng.integers(-9000, 9000, 300)
    add("clatter", "non_speech", "", clatter)
    # Original technical tonal/percussive instrumental test signal, no vocals.
    # No sample, existing composition, or melody from a protected work.
    t = np.arange(6 * RATE) / RATE
    envelope = np.minimum(1, np.minimum(t * 8, (6 - t) * 8))
    chord = 1100 * sum(np.sin(2*np.pi*f*t) for f in (220, 277.18, 329.63))
    beat = 1250 * np.sin(2*np.pi*70*t) * np.exp(-12*(t % 0.5))
    add("instrumental-tones", "non_speech", "", envelope * (chord + beat))
    (out / "manifest.json").write_text(json.dumps(cases, indent=2), encoding="utf-8")
    print(json.dumps({"manifest": str(out / "manifest.json"), "fixtures": len(cases),
                      "seed": SEED, "sample_rate": RATE}))

if __name__ == "__main__":
    main()
