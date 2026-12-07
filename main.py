"""Entry program for the Astral Age Sprint bounty.

Copies the eight-still sheet (keyframes.jpg) that the video generator
built into the output directory as entry.png, and prints its path.
Standard library only.
"""

import os
import shutil


def read_jpeg_size(path):
    """Return (width, height) of a JPEG by parsing its SOF marker."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:3] != b"\xff\xd8\xff":
        raise ValueError("not a JPEG file")
    pos = 2
    while pos < len(data) - 1:
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        pos += 2 + length
    raise ValueError("no SOF marker found")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "keyframes.jpg")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, out_path)
    # Read-back validation: the sheet must be a JPEG, 1004x886, under 1 MiB.
    size = os.path.getsize(out_path)
    if size >= 1048576:
        raise SystemExit("entry.png over 1 MiB: %d bytes" % size)
    width, height = read_jpeg_size(out_path)
    if (width, height) != (1004, 886):
        raise SystemExit("entry.png is %dx%d, expected 1004x886" % (width, height))
    print("entry.png OK: 1004x886, %d bytes" % size)
    print(out_path)


if __name__ == "__main__":
    main()
