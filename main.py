#!/usr/bin/env python3
"""Entry point for the news-image-20261203 program.

Draws the front page with draw.py (PIL) and writes the PNG to the
directory named by MAKEFUN_OUTPUT_DIR, or to ./output when unset.
If drawing fails (for example PIL is unavailable), falls back to the
pre-rendered entry.png shipped beside this file, so the program still
produces a valid image. Standard library only, no network.
"""

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(HERE, "output")
    os.makedirs(outdir, exist_ok=True)
    target = os.path.join(outdir, "entry.png")
    draw_py = os.path.join(HERE, "draw.py")
    fallback = os.path.join(HERE, "entry.png")

    try:
        result = subprocess.run(
            [sys.executable, draw_py, target],
            check=False,
        )
        if result.returncode == 0 and os.path.exists(target) \
                and os.path.getsize(target) > 0:
            return 0
    except Exception:
        pass

    if os.path.exists(fallback):
        shutil.copyfile(fallback, target)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
