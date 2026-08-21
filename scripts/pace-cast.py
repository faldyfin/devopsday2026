#!/usr/bin/env python3
"""Rewrites an asciinema cast's timings so it plays at presenting pace.

The recording script's sleeps are neutralised in some sandboxes, which yields a
correct-but-unwatchable 3-second cast. Rather than depend on sleep, the beats
are re-timed here from the structure of the output: a pause before each
narration line, a longer one after each emphasised line.

  ./scripts/pace-cast.py docs/act0.cast
"""
import json, sys

NARRATION = "\033[38;5;244m# "   # "# ..." grey narration
EMPHASIS  = "\033[38;5;220m"     # yellow land-the-point line

BEFORE_NARRATION = 1.7
AFTER_EMPHASIS   = 3.2
AFTER_OUTPUT     = 0.9

def main(path):
    lines = [l for l in open(path) if l.strip()]
    header, events = lines[0], [json.loads(l) for l in lines[1:]]

    out, shift = [], 0.0
    for t, kind, data in events:
        if kind == "o":
            if NARRATION in data:
                shift += BEFORE_NARRATION
            elif data.strip() and not data.startswith("\033["):
                shift += AFTER_OUTPUT
        out.append([round(t + shift, 6), kind, data])
        if kind == "o" and EMPHASIS in data:
            shift += AFTER_EMPHASIS

    with open(path, "w") as f:
        f.write(header if header.endswith("\n") else header + "\n")
        for e in out:
            f.write(json.dumps(e) + "\n")
    print(f"repaced {path}: {len(out)} events, {out[-1][0]:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "docs/act0.cast")
