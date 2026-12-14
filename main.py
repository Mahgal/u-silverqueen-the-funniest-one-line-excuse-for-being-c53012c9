"""Entry program for u-silverqueen-the-funniest-one-line-excuse-for-being-c53012c9.

Writes the one funny, believable late excuse to entry.txt
under MAKEFUN_OUTPUT_DIR (default /output). Deterministic,
standard library only, no network, no randomness, no clock.

How the excuse is built:

* This judge weighs believability, so the excuse is a
  true-feeling, checkable chain instead of a tall tale:
  the bus came early, the next one came with a flat tyre,
  and the narrator jogged one stop. Each link is mundane,
  which is exactly why the chain holds together.
* The comedy is in the arrival, not the journey: "the
  confidence of a man who had jogged one stop" is a face
  every late person has actually worn into a room, and
  every reader has seen it across a desk.
* One stop is the honest unit. Jogging the whole way would
  be heroic and unbelievable; one stop is effort with
  witnesses, and the confidence is wildly out of scale
  with it. That mismatch is the joke.
* Revised once before this rewrite: "flat tyre" replaced a
  vaguer "broke down", so the chain has a picture in it.
  British spelling "tyre" is deliberate and pinned below.
* Gate is 140 characters. The line fits, untrimmed, always.
"""
import hashlib
import json
import os
import sys

LINE = (
    "The bus came early, the next one came with a flat tyre, and I "
    "arrived with the confidence of a man who had jogged one stop."
)
LIMIT = 140
EXPECTED_ANCHORS = ("bus came early", "flat tyre", "confidence", "one stop")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """Two commas carry the chain: early bus, flat tyre, arrival."""
    return {
        "commas": line.count(","),
        "periods": line.count("."),
        "exclamations": line.count("!"),
        "questions": line.count("?"),
        "ends_with_period": line.endswith("."),
    }


def clause_profile(line: str) -> dict:
    """Three clauses, in the order the morning actually happened."""
    clauses = [part.strip() for part in line.rstrip(".").split(",")]
    return {
        "clauses": len(clauses),
        "clause_chars": [len(c) for c in clauses],
        "first_clause": clauses[0],
        "last_clause": clauses[-1],
    }


def anchor_check(line: str) -> dict:
    """Both buses, the confidence, the stop must all survive."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "has_digit": any(ch.isdigit() for ch in line),
        "is_ascii": line.isascii(),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(clause_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    assert report_a["clauses"] == 3, "early bus, flat tyre, arrival"
    # Revision pass: the confidence must arrive in the last
    # clause, worn into the room, not announced in advance.
    assert "confidence" in report_a["last_clause"]
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
