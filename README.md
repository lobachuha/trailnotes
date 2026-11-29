# Trailnotes

A small, dependency-free command-line journal. Notes stay on your computer in
`~/.trailnotes/entries.json`.

## Use it

Requires Python 3.10 or newer.

```sh
python3 trailnotes.py add "A thought worth keeping"
python3 trailnotes.py list
python3 trailnotes.py list --limit 5
```

Set `TRAILNOTES_FILE` to save notes somewhere else or keep separate journals:

```sh
TRAILNOTES_FILE=./my-notes.json python3 trailnotes.py add "First entry"
```

Trailnotes has no network access and does not send notes anywhere.
