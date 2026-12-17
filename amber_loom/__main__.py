"""Command line entry of Amber Loom: opens the window, or runs on a folder."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

from . import __version__, core

SUPPORTED_PLATFORMS = ("linux",)


def smoke():
    """Run the tool on a demo folder in a temporary place; used by `--smoke`."""
    with tempfile.TemporaryDirectory() as parent:
        folder = core.create_demo(parent)
        preview = core.run(folder, core.Options())
        applied = core.run(folder, core.Options(apply=True))
    return {"project": "amber-loom", "scanned": preview.scanned, "planned": len(preview.actions), "applied": applied.applied}


def main(argv=None):
    """Run the program and return the exit code."""
    parser = argparse.ArgumentParser(prog="amber-loom", description="Amber Loom - Amber Loom is a small tool built in Rust for one job: Log Scanner. Results go through JSON Report Exporter, and nothing on disk changes until you tick the box or pass --apply. It opens in a browser window, also works from the terminal, has no dependencies and is covered by tests.")
    parser.add_argument("folder", nargs="?", help="folder to work on; leave out to open the window")
    parser.add_argument("--apply", action="store_true", help="change files instead of only previewing")
    parser.add_argument("--prefix", default="", help="text put in front of renamed files")
    parser.add_argument("--smoke", action="store_true", help="run on a demo folder and print a JSON summary")
    parser.add_argument("--version", action="version", version="amber-loom " + __version__)
    args = parser.parse_args(argv)
    if SUPPORTED_PLATFORMS and not sys.platform.startswith(SUPPORTED_PLATFORMS):
        print("Amber Loom supports Linux only only.", file=sys.stderr)
        return 2
    if args.smoke:
        print(json.dumps(smoke()))
        return 0
    if args.folder:
        try:
            print(core.render(core.run(Path(args.folder), core.Options(apply=args.apply, prefix=args.prefix))), end="")
        except (OSError, ValueError) as error:
            print(f"error: {error}", file=sys.stderr)
            return 1
        return 0
    try:
        from . import ui

        ui.run()
    except ImportError:
        print("The window needs tkinter. On Linux install it with: sudo apt install python3-tk", file=sys.stderr)
        return 1
    except Exception as error:  # a missing display raises tkinter.TclError
        print(f"Cannot open the window: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
