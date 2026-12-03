"""One-Star Earth entry builder: gate-check entry.txt and stage it for judging."""
import json
import os
from pathlib import Path

LIMIT = 250
MUST_CONTAIN = ("orbit", "water")
SENTENCE_STOPS = ".!?"
CONTEST = "one-star-earth-alien-verdict"


class AlienVerdict:
    pass


def load_entry():
    here = Path(__file__).resolve().parent
    source = here / "entry.txt"
    text = source.read_text(encoding="utf-8").strip()
    return text


def audit(text):
    problems = []
    if not text.strip():
        problems.append("blank entry")
    if len(text) > LIMIT:
        problems.append("over %d char limit" % LIMIT)
    flat = text.replace("!", ".").replace("?", ".")
    sentences = [s for s in flat.split(".") if s.strip()]
    if len(sentences) > 2:
        problems.append("too many sentences")
    for token in MUST_CONTAIN:
        if token not in text.lower():
            problems.append("missing token: " + token)
    return problems


def stage(text):
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "out")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(text + "\n", encoding="utf-8", newline="\n")
    if target.read_text(encoding="utf-8").strip() != text:
        raise SystemExit("roundtrip mismatch")
    return target


def main():
    entry = load_entry()
    issues = audit(entry)
    receipt = {
        "stage": "one-star-earth",
        "chars": len(entry),
        "sentence_stops": SENTENCE_STOPS.count("."),
        "issues": issues,
        "ok": not issues,
    }
    if issues:
        print(json.dumps(receipt))
        raise SystemExit(1)
    placed = stage(entry)
    receipt["placed"] = str(placed)
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
