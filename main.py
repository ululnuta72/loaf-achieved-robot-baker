"""Deliver the robot-baker picture to the grader.

The entry is the PNG sitting next to this script: a tiny flour-dusted
kitchen robot proudly holding a lopsided sourdough loaf. The script
verifies the file is a complete 1024x1024 PNG within the size limit,
then copies its bytes unchanged into the output folder, so every
grader run writes exactly the same image.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.png"
MAX_BYTES = 1_048_576
EDGE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_END = b"IEND\xaeB`\x82"


def fail(reason):
    print("entry.png:", reason, file=sys.stderr)
    return 1


def inspect(data):
    if not data.startswith(PNG_MAGIC):
        return "not a PNG file"
    if data[12:16] != b"IHDR":
        return "missing IHDR chunk"
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if (width, height) != (EDGE, EDGE):
        return f"is {width}x{height}, expected {EDGE}x{EDGE}"
    if not data.endswith(PNG_END):
        return "truncated, no IEND chunk"
    if len(data) > MAX_BYTES:
        return f"is {len(data)} bytes, over the {MAX_BYTES} limit"
    return None


def main():
    data = PICTURE.read_bytes()
    problem = inspect(data)
    if problem:
        return fail(problem)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    if target.read_bytes() != data:
        return fail("the written copy differs from the source")
    print(f"loaf achieved: wrote {target} ({len(data)} bytes, {EDGE}x{EDGE})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
