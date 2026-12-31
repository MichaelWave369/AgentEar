"""Validate a private held-out corpus before model load; no audio is played or decoded."""
import argparse
import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()

def validate_manifest(path):
    path = Path(path).resolve()
    private = Path.cwd().resolve() / "private"
    if private.resolve() != private or not path.is_relative_to(private):
        raise ValueError("manifest outside private directory")
    cases = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(cases, list) or not cases:
        raise ValueError("empty or invalid manifest")
    counts = Counter()
    ids, paths, hashes = set(), set(), set()
    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("invalid case")
        key, category, relative, reference = (case.get(k) for k in ("id","category","path","reference"))
        if (not isinstance(key, str) or not key.strip() or key in ids or
                category not in ("clean","noisy") or case.get("consented") is not True or
                not isinstance(relative,str) or not relative or Path(relative).is_absolute() or
                not isinstance(reference,str)):
            raise ValueError("invalid case metadata")
        normalized = "".join(" " if unicodedata.category(c).startswith("P") else c
                             for c in unicodedata.normalize("NFKC",reference).casefold()).split()
        if not normalized:
            raise ValueError("empty normalized reference")
        audio = (path.parent / relative).resolve()
        if not audio.is_relative_to(private) or not audio.is_file() or audio in paths:
            raise ValueError("missing, duplicate or external audio")
        if audio.stat().st_size == 0:
            raise ValueError("empty audio")
        checksum = digest(audio)
        if checksum in hashes or ("sha256" in case and case["sha256"] != checksum):
            raise ValueError("duplicate bytes or hash mismatch")
        ids.add(key);paths.add(audio);hashes.add(checksum);counts[category] += 1
    if any(counts[k] < 20 for k in ("clean","noisy")):
        raise ValueError("insufficient held-out cases")
    return {"status":"REVIEW_REQUIRED","cases":dict(counts),
            "scope":"structural preflight only; operator must verify consent, held-out origin, real audio and references"}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",required=True)
    a=p.parse_args(argv)
    try:
        report=validate_manifest(a.manifest)
    except (ValueError,OSError,TypeError) as exc:
        # Do not expose potentially private filenames or reference text.
        print(json.dumps({"status":"REJECTED","error_type":type(exc).__name__}))
        return 1
    print(json.dumps(report,indent=2))
    return 0

if __name__=="__main__": raise SystemExit(main())
