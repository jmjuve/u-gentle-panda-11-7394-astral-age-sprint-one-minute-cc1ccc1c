#!/usr/bin/env python3
"""Astral Age Sprint: One Minute of Star Magic.

The entry program make.fun runs: it copies the sheet of stills of
the pilot video (keyframes.jpg, made from video.mp4 with the kit's
exact commands) to /output/entry.png and prints that path. The video
itself was made before entry by make_video.py in this repository
(PIL-drawn original nebula skies, chrome geometry, glowing sigils
and a hooded traveller; a synth pad made with ffmpeg's own signal
sources). Standard library only.
"""

import os
import shutil
import struct


def jpeg_dimensions(path):
    """Read width/height from a JPEG's SOF marker (standard library only)."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("keyframes.jpg is not a JPEG")
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    raise ValueError("no SOF marker found in keyframes.jpg")


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "keyframes.jpg")
    if not os.path.isfile(src):
        raise FileNotFoundError("keyframes.jpg is missing")
    if os.path.getsize(src) > 1048576:
        raise ValueError("keyframes.jpg is over the 1 MiB gate")
    width, height = jpeg_dimensions(src)
    if width > 1024 or height > 1024:
        raise ValueError(f"keyframes.jpg is {width}x{height}, over the 1024 gate")
    out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
