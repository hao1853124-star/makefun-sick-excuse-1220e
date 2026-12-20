#!/usr/bin/env python3
"""Ship the sick-day excuse.

The one-line excuse lives in entry.txt beside this script. We check
it is a single clean line within the 160-character cap, then copy
it to the output folder byte for byte.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXCUSE = HERE / "entry.txt"
OUTBOX = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
CAP = 160


def read_excuse():
    raw = EXCUSE.read_bytes()
    if raw[:3] == b"\xef\xbb\xbf":
        raise SystemExit("excuse must not start with a BOM")
    if raw[-1:] in (b"\n", b"\r"):
        raise SystemExit("excuse must not end with a newline")
    if b"\t" in raw:
        raise SystemExit("excuse must not contain tabs")
    return raw.decode("utf-8")


def gate(text):
    faults = []
    if "\n" in text or "\r" in text:
        faults.append("excuse must be one line")
    if text != text.strip() or not text.strip():
        faults.append("excuse has stray outer whitespace")
    if "  " in text:
        faults.append("excuse has double spaces")
    if not text.endswith((".", "!", "?")):
        faults.append("excuse needs terminal punctuation")
    if not 1 <= len(text) <= CAP:
        faults.append(f"excuse is {len(text)} chars, cap {CAP}")
    if len(text.split()) < 5:
        faults.append("excuse needs at least five words")
    return faults


def main():
    text = read_excuse()
    faults = gate(text)
    if faults:
        raise SystemExit("excuse rejected: " + "; ".join(faults))
    OUTBOX.mkdir(parents=True, exist_ok=True)
    landed = OUTBOX / "entry.txt"
    landed.write_text(text, encoding="utf-8")
    if landed.read_bytes() != EXCUSE.read_bytes():
        raise SystemExit("the copied excuse differs from the original")
    print(f"called in sick: {len(text)} chars at {landed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
