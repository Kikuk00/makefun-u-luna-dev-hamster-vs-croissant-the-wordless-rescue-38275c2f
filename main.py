#!/usr/bin/env python3
"""The Great Croissant Heist.

Writes the bundled square illustration of a tiny hamster hauling an
enormous croissant across a kitchen counter to /output/entry.png.
The picture is a JPEG (the gate accepts a whole PNG or JPEG); it is
copied byte for byte so every run is identical.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "hamster.jpg")
TARGET = "/output/entry.png"
MAX_BYTES = 1024 * 1024  # the gate's 1 MiB cap


def jpeg_size(data):
    """(width, height) from the JPEG start-of-frame segment, else None."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    return None


def main():
    with open(SOURCE, "rb") as fh:
        picture = fh.read()
    if not picture or len(picture) > MAX_BYTES:
        sys.exit("bundled picture missing or over the 1 MiB gate")
    if picture[:2] != b"\xff\xd8":  # JPEG start-of-image marker
        sys.exit("bundled picture is not a whole JPEG")
    if picture[-2:] != b"\xff\xd9":  # JPEG end-of-image marker: whole file
        sys.exit("bundled picture is truncated")
    if jpeg_size(picture) != (1024, 1024):  # the gate's exact square
        sys.exit("bundled picture is not 1024x1024")
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    with open(TARGET, "wb") as fh:
        fh.write(picture)


if __name__ == "__main__":
    main()
