"""Entry program for the Astral Age Sprint bounty.

Copies the eight-still sheet (keyframes.jpg) that the video generator
built into the output directory as entry.png, and prints its path.
Standard library only.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "keyframes.jpg")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, out_path)
    print(out_path)


if __name__ == "__main__":
    main()
