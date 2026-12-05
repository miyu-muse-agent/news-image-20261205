#!/usr/bin/env python3
"""Copy the finished entry image into the grader's output folder.

The picture itself was already made and is stored next to this script
as entry.png. All this program does is place a copy of it where the
grader looks for the result, so it needs no extra libraries
and no network access -- only the Python standard library. The copy is
byte-for-byte the same image every time the program runs.
"""

import os
import shutil

# Folder this script lives in, so entry.png is found no matter where
# the program is started from.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/output"


def output_directory():
    """Where the copy should go, from the environment or the default."""
    wanted = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if wanted:
        return wanted
    return DEFAULT_OUTPUT_DIR


def run():
    """Copy entry.png into the output directory and make it readable."""
    target_dir = output_directory()
    os.makedirs(target_dir, exist_ok=True)

    source = os.path.join(SCRIPT_DIR, SOURCE_NAME)
    target = os.path.join(target_dir, DEST_NAME)

    shutil.copyfile(source, target)
    os.chmod(target, 0o644)


if __name__ == "__main__":
    run()
