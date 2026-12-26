#!/usr/bin/env python3
# /// script
# requires-python = ">=3.15"
# dependencies = []
# ///
"""Append one JSON object, as one line, to a ledger in the Factory's ledger folder."""

import argparse
import datetime
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys


LEDGER_NAME = re.compile(r"[a-z][a-z0-9-]*")
# JSON allows these inside a string, but some readers split lines on them.
LINE_BREAKS = {"\u0085": "\\u0085", "\u2028": "\\u2028", "\u2029": "\\u2029"}


def factory_root():
    """The Factory's main checkout, even when this file runs from one of its worktrees."""
    here = Path(__file__).resolve().parent
    own = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    git = subprocess.run(
        ["git", "-C", str(here), "worktree", "list", "--porcelain"], capture_output=True, text=True, env=own,
    )
    first = git.stdout.partition("\n")[0]
    if git.returncode == 0 and first.startswith("worktree "):
        return Path(first.removeprefix("worktree "))
    return here.parent


def stop(message):
    raise SystemExit(f"ledger.py: {message}")


def refuse_constant(name):
    raise ValueError(f"{name} is not JSON")


def parse(text):
    """Return the object in `text`; stop unless it is exactly one JSON object."""
    try:
        record = json.loads(text, parse_constant=refuse_constant)
    except ValueError as error:
        stop(f"not valid JSON: {error}")
    if not isinstance(record, dict):
        stop("the line must be one JSON object")
    if "ts" in record:
        stop("leave out ts: the script stamps it")
    return record


def append(root, ledger, text):
    if not LEDGER_NAME.fullmatch(ledger):
        stop("a ledger's name is lowercase letters, digits and hyphens, starting with a letter")
    now = datetime.datetime.now().astimezone()
    record = {"ts": now.isoformat(timespec="seconds"), **parse(text)}
    try:
        line = json.dumps(record, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        line.encode("utf-8")
    except ValueError as error:  # a number too large for JSON, or text that is not Unicode
        stop(f"cannot be stored as JSON: {error}")
    for character, escaped in LINE_BREAKS.items():
        line = line.replace(character, escaped)
    file = root / "ledger" / ledger / f"{now:%Y-%m}.jsonl"
    file.parent.mkdir(parents=True, exist_ok=True)
    with open(file, "a+", encoding="utf-8", newline="") as out:
        fcntl.flock(out, fcntl.LOCK_EX)  # one writer at a time, so the line number is exact
        out.seek(0)
        before = out.read()
        if before and not before.endswith("\n"):
            out.write("\n")
            before += "\n"
        out.write(line + "\n")
    number = before.count("\n") + 1
    print(f"ledger/{ledger}/{file.name} line {number}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)
    appending = commands.add_parser("append", help="append one line to this month's file (any agent)")
    appending.add_argument("ledger", help="the ledger's folder name, such as owner-todo")
    appending.add_argument("json", help="one JSON object, without ts")
    args = parser.parse_args()
    append(args.root or factory_root(), args.ledger, args.json)


if __name__ == "__main__":
    sys.exit(main())
