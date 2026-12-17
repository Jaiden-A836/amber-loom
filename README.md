# Amber Loom

Amber Loom is a small tool built in Rust for one job: Log Scanner. Results go through JSON Report Exporter, and nothing on disk changes until you tick the box or pass --apply. It opens in a browser window, also works from the terminal, has no dependencies and is covered by tests.

**Works on:** Linux only. **Edition:** Python, native desktop window (tkinter).

## What it does

| Part | Choice | What it does |
| --- | --- | --- |
| Job | Log Scanner | Parse files for ERROR and WARN lines |
| Output | JSON Report Exporter | Emit structured execution summaries |
| Look | Monospace | Everything in a typewriter face |
| Theme | Ice Console | Accent colour #53CCF8 |

## Use

You need [Python](https://www.python.org/downloads/) 3.9 or newer with tkinter, which is included in the
standard installers for Windows and macOS. On Linux install it with `sudo apt install python3-tk`.
Nothing else is needed. In this folder:

```bash
python3 main.py
```

A window opens. Pick a folder (or press "Use a demo folder"), press Preview to see what would happen,
then press Apply to make the changes. Nothing changes before you press Apply.

For the terminal:

```bash
python3 main.py ./some-folder            # preview, changes nothing
python3 main.py --apply ./some-folder    # carry out the changes
```

Run `python3 main.py --help` for every option.

## Development

```bash
python3 -m unittest discover -s tests
python3 main.py --smoke
```

## License

MIT, see [LICENSE](LICENSE).
