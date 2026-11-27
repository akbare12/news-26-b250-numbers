#!/usr/bin/env python3
"""Copy entry.png to the grader output directory (stdlib only).

The image is rendered at build time by gen.py (PIL) and committed as
entry.png; this program only copies it, so it runs in the stdlib-only
grader sandbox with no network and no third-party imports.
"""
import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")


def main():
    # The grader runs with a read-only repo and an empty output dir;
    # copyfile keeps mode 0644 so the scorer (another user) can read it.
    os.makedirs(os.path.dirname(DST) or ".", exist_ok=True)
    shutil.copyfile(SRC, DST)
    os.chmod(DST, 0o644)
    assert os.path.getsize(DST) == os.path.getsize(SRC)


if __name__ == "__main__":
    main()
