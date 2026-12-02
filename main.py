"""Cutest Kitten Picture Showdown — account A entry.

Writes the AI-generated kitten picture shipped beside this program
(kitten.png) to /output/entry.png, the single image the judge compares.

The picture: a tiny cream-and-ginger tabby kitten fast asleep on a
mustard-yellow knitted blanket in warm golden-hour window light, one
paw tucked under its chin. Warmth first: a sleeping kitten, soft fur,
soft light.

Only the Python standard library is used. No network, no secrets, no
input files besides kitten.png in this repository.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "kitten.png")
DEST_DIR = "/output"
DEST = os.path.join(DEST_DIR, "entry.png")

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Return (width, height) read from the PNG IHDR chunk."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def file_sha256(path):
    """SHA-256 of a file's bytes, for comparing source and copy."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not os.path.isfile(SOURCE):
        print(f"missing image asset: {SOURCE}", file=sys.stderr)
        return 1
    width, height = png_dimensions(SOURCE)
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"image too large: {width}x{height}", file=sys.stderr)
        return 1
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print(f"image over 1 MiB: {size} bytes", file=sys.stderr)
        return 1
    os.makedirs(DEST_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    written = os.path.getsize(DEST)
    if written != size:
        print(f"copy incomplete: wrote {written} of {size} bytes",
              file=sys.stderr)
        return 1
    if file_sha256(DEST) != file_sha256(SOURCE):
        print("copy failed verification: entry.png differs from kitten.png",
              file=sys.stderr)
        return 1
    print(f"wrote {DEST}: {width}x{height} PNG, {written} bytes (verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
