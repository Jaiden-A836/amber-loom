"""What Amber Loom does and how it reports.

The job is "Log Scanner" (Parse files for ERROR and WARN lines) and results are handled by
"JSON Report Exporter" (Emit structured execution summaries). Nothing on disk changes unless
`Options.apply` is set.
"""

import json
import shutil
import time
from pathlib import Path

NOTES_LIMIT = 15
NAME_MAX = 63
POLL_TICKS = 2


class Action:
    """One planned or reported step: a move, a rename or a note."""

    def __init__(self, kind, source=None, target=None, text=""):
        self.kind, self.source, self.target, self.text = kind, source, target, text


class Options:
    """Settings of one run."""

    def __init__(self, apply=False, prefix=""):
        self.apply = apply
        self.prefix = prefix


class Report:
    """What a run found and did."""

    def __init__(self):
        self.scanned = 0
        self.actions = []
        self.counts = {}
        self.applied = 0
        self.changes = []

    def count(self, key, amount=1):
        """Add to a named counter."""
        self.counts[key] = self.counts.get(key, 0) + amount


def files_in(root):
    """Regular, non-hidden files directly inside `root`, sorted by name."""
    return sorted(p for p in Path(root).iterdir() if p.is_file() and not p.name.startswith("."))


def format_action(action):
    """One line of text for an action."""
    if action.kind == "note":
        return action.text
    if action.kind == "move":
        return f"move {action.source.name} -> {action.target.parent.name}/{action.target.name}"
    return f"rename {action.source.name} -> {action.target.name}"


def apply_actions(report):
    """Carry out every move and rename, never overwriting an existing file."""
    for action in report.actions:
        if action.kind == "note" or action.target.exists():
            continue
        action.target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(action.source), str(action.target))
        report.applied += 1


TASK = "count errors and warnings in log files"


def analyze(root, options):
    """Read every .log and .txt file and count lines containing ERROR or WARN.
    The first findings are listed as notes; the rest are only counted."""
    report = Report()
    for path in files_in(root):
        if path.suffix.lower() not in (".log", ".txt"):
            continue
        report.scanned += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), 1):
            if "ERROR" in line:
                level = "errors"
            elif "WARN" in line:
                level = "warnings"
            else:
                continue
            report.count(level)
            if len(report.actions) < NOTES_LIMIT:
                report.actions.append(Action("note", text=f"{path.name}:{number}: {line.strip()}"))
    return report



MODE = "structured: prints a JSON report, changes files only with --apply"


def execute(root, report, options):
    if options.apply:
        apply_actions(report)


def render(report):
    """The whole report as one JSON document."""
    return json.dumps(
        {
            "scanned": report.scanned,
            "applied": report.applied,
            "counts": report.counts,
            "actions": [
                {"kind": a.kind, "text": a.text} if a.kind == "note"
                else {"kind": a.kind, "from": str(a.source), "to": str(a.target)}
                for a in report.actions
            ],
        }
    ) + "\n"



def run(root, options):
    """Analyze `root`, execute the pipeline and return the finished report."""
    root = Path(root).expanduser()
    if not root.is_dir():
        raise NotADirectoryError(f"{root} is not a folder")
    report = analyze(root, options)
    execute(root, report, options)
    return report


def create_demo(parent):
    """Make a small folder with messy files to try the tool on."""
    folder = Path(parent) / "amber-loom-demo"
    folder.mkdir(parents=True, exist_ok=True)
    samples = {
        "Holiday Photo 1.PNG": "image",
        "Report FINAL (v2).docx": "document",
        "notes.txt": "2024-01-01 ERROR disk full\n2024-01-01 WARN slow\nok\n",
        "main.py": "print('hi')\n",
        "backup.zip": "zip",
        "server.log": "ERROR boot failed\nWARN retry\n",
    }
    for name, content in samples.items():
        (folder / name).write_text(content, encoding="utf-8")
    return folder
