#!/usr/bin/env python3
# Smoke-detector restaurant review: persist one validated line, safely.

import os
import sys
from pathlib import Path


REVIEW = (
    "One star: the garlic bread achieved cremation, the chef called it "
    "'charred', and I, the only honest critic in this kitchen, screamed "
    "until someone opened a window."
)
LIMIT = 180


class EntryProblem(Exception):
    """Raised when the review cannot be stored as required."""


def validate(review):
    problems = []
    if not review:
        problems.append("empty")
    if review != review.strip():
        problems.append("surrounding whitespace")
    if any(ch in review for ch in ("\n", "\r")):
        problems.append("not single-line")
    if len(review) > LIMIT:
        problems.append("too long")
    if problems:
        raise EntryProblem(", ".join(problems))
    return review


def output_path():
    base = os.getenv("MAKEFUN_OUTPUT_DIR") or "/output"
    directory = Path(base)
    directory.mkdir(parents=True, exist_ok=True)
    return directory / "entry.txt"


def write_atomically(path, review):
    staging = path.with_name(f".{path.name}.{os.getpid()}.part")
    try:
        with staging.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(review + "\n")
        staging.chmod(0o644)
        staging.replace(path)
    finally:
        if staging.exists():
            staging.unlink()


def run():
    review = validate(REVIEW)
    destination = output_path()
    write_atomically(destination, review)
    with destination.open(encoding="utf-8") as stream:
        confirmed = stream.read()
    if confirmed.rstrip("\n") != review or confirmed.count("\n") != 1:
        raise EntryProblem("stored content does not match")
    sys.stdout.write(f"{len(review)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
