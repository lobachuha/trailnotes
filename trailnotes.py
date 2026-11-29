#!/usr/bin/env python3
"""A tiny, local-first command-line journal."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path


def storage_path() -> Path:
    """Return the journal file path, allowing an override for separate journals."""
    override = os.environ.get("TRAILNOTES_FILE")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".trailnotes" / "entries.json"


def read_entries(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        entries = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Could not read journal at {path}: {error}") from error
    if not isinstance(entries, list) or any(
        not isinstance(entry, dict)
        or not isinstance(entry.get("created_at"), str)
        or not isinstance(entry.get("text"), str)
        for entry in entries
    ):
        raise RuntimeError(f"Journal at {path} has an invalid format")
    return entries


def write_entries(path: Path, entries: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    temporary_path.replace(path)


def add_entry(text: str, path: Path) -> None:
    entries = read_entries(path)
    entries.append({"created_at": datetime.now().astimezone().isoformat(timespec="minutes"), "text": text})
    write_entries(path, entries)
    print("Saved your note.")


def show_entries(limit: int, path: Path) -> None:
    entries = read_entries(path)
    if not entries:
        print('No notes yet. Add one with: python3 trailnotes.py add "A thought for today"')
        return
    for entry in entries[-limit:]:
        print(f"{entry['created_at']}  {entry['text']}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trailnotes",
        description="Keep a small journal in a local JSON file.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="save a note")
    add.add_argument("text", help="the note to save")

    show = commands.add_parser("list", help="show recent notes")
    show.add_argument("--limit", type=int, default=20, help="maximum notes to show (default: 20)")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    path = storage_path()

    try:
        if args.command == "add":
            text = args.text.strip()
            if not text:
                parser.error("note text cannot be empty")
            add_entry(text, path)
        else:
            if args.limit < 1:
                parser.error("--limit must be at least 1")
            show_entries(args.limit, path)
    except (OSError, RuntimeError) as error:
        print(f"trailnotes: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
