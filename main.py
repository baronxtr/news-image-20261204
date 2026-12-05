#!/usr/bin/env python3
"""Entrypoint: copy the committed entry.png to the output folder.

The image is rendered ahead of time by draw.py and committed to the
repository, so this script needs only the standard library.
"""

import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, out_dir / "entry.png")
    print(f"wrote {out_dir / 'entry.png'}")


if __name__ == "__main__":
    main()
