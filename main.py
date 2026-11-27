#!/usr/bin/env python3
"""Entry point for the 26 Nov 2026 world-news-in-one-image submission.

Copies the pre-rendered entry.png (shipped in this repo) into the output
directory the grader requests: argv[1], else $MAKEFUN_OUTPUT_DIR, else
./output. Standard library only; no image work happens here.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def resolve_outdir():
    if len(sys.argv) > 1 and sys.argv[1]:
        return sys.argv[1]
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    return os.path.join(HERE, "output")


def main():
    if not os.path.isfile(SRC):
        print("error: entry.png missing from repo", file=sys.stderr)
        sys.exit(1)
    outdir = resolve_outdir()
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(SRC, dst)
    # integrity check: the grader must receive the exact shipped image
    if os.path.getsize(dst) != os.path.getsize(SRC):
        print("error: copied entry.png size mismatch", file=sys.stderr)
        sys.exit(1)
    print("wrote", dst)


if __name__ == "__main__":
    main()
