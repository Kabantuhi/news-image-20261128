#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261128 bounty.

Validates the pre-rendered entry.png (PNG magic, 1024x1024, at most 1 MiB)
and copies it to the harness output directory. Standard library only.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1024 * 1024


def main():
    with open(SRC, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        print("entry.png too large: %d bytes" % len(data), file=sys.stderr)
        return 1
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("entry.png is not a PNG", file=sys.stderr)
        return 1
    if len(data) < 33:
        print("entry.png too short", file=sys.stderr)
        return 1
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        print("entry.png is %dx%d, expected 1024x1024" % (width, height),
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(out_dir, "entry.png"))
    print("entry.png OK: %d bytes, 1024x1024 -> %s" % (len(data), out_dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
