#!/usr/bin/env python3
# /// script
# requires-python = ">=3.15"
# dependencies = []
# ///
"""Append a line to the Factory's to-do list, or close one, under its lock."""

import argparse
from contextlib import contextmanager
import datetime
import fcntl
import os
from pathlib import Path
import sys


COLUMNS = ("date", "project", "kind", "item", "why", "by", "status")
KINDS = ("delete", "decide", "later", "routine")
DEFAULT_LIST = Path(__file__).resolve().parents[1] / "output" / "todo.tsv"


@contextmanager
def locked(todo):
    """Hold an exclusive lock on the list's lock file; closing it releases the lock."""
    todo.parent.mkdir(parents=True, exist_ok=True)
    with open(todo.with_suffix(".lock"), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def field(name, value):
    value = value.strip()
    if not value:
        raise SystemExit(f"todo.py: {name} is empty")
    if "\t" in value or len((value + "x").splitlines()) != 1:
        raise SystemExit(f"todo.py: {name} holds a tab or a line break")
    return value


def add(todo, args):
    if args.kind not in KINDS:
        raise SystemExit(f"todo.py: kind must be one of {', '.join(KINDS)}")
    row = (
        datetime.date.today().isoformat(),
        field("project", args.project),
        args.kind,
        field("item", args.item),
        field("why", args.why),
        field("by", args.by),
        "open",
    )
    with locked(todo):
        new = not todo.exists() or todo.stat().st_size == 0
        with open(todo, "a", encoding="utf-8") as out:
            if new:
                out.write("\t".join(COLUMNS) + "\n")
            out.write("\t".join(row) + "\n")
    print(f"Added to {todo}: {row[3]}")


def set_status(todo, number, done):
    """Mark the item on line `number` (counted as `cat -n` does, header 1) done or open."""
    with locked(todo):
        if not todo.exists():
            raise SystemExit(f"todo.py: {todo} does not exist")
        lines = todo.read_text(encoding="utf-8").split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        if not 2 <= number <= len(lines):
            raise SystemExit(f"todo.py: no item on line {number} (the header is line 1)")
        cells = lines[number - 1].split("\t")
        if len(cells) != len(COLUMNS):
            raise SystemExit(f"todo.py: line {number} does not have {len(COLUMNS)} columns")
        if done and cells[-1] != "open":
            raise SystemExit(f"todo.py: line {number} is already {cells[-1]}")
        if not done and cells[-1] == "open":
            raise SystemExit(f"todo.py: line {number} is already open")
        cells[-1] = f"done {datetime.date.today().isoformat()}" if done else "open"
        lines[number - 1] = "\t".join(cells)
        temporary = todo.with_name(todo.name + ".new")
        temporary.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.replace(temporary, todo)
    print(f"{'Closed' if done else 'Reopened'} line {number}: {cells[3]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT_LIST, help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)
    adding = commands.add_parser("add", help="append one item (any agent)")
    adding.add_argument("--project", required=True, help="the repository name, or factory")
    adding.add_argument("--kind", required=True, choices=KINDS)
    adding.add_argument("--item", required=True, help="what, in one sentence")
    adding.add_argument("--why", required=True, help="the reason, in one sentence")
    adding.add_argument("--by", required=True, help="the ID of the agent adding it")
    for name, text in (("close", "mark an item done (the FM only)"), ("reopen", "undo a close (the FM only)")):
        command = commands.add_parser(name, help=text)
        command.add_argument("line", type=int, help="the item's line number, as cat -n shows it (the header is 1)")
    args = parser.parse_args()
    if args.command == "add":
        add(args.file, args)
    else:
        set_status(args.file, args.line, args.command == "close")


if __name__ == "__main__":
    sys.exit(main())
