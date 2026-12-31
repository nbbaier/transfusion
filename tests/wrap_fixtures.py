"""Find the line-wrapping fixtures, or rebuild their stored Pandoc 3.15 output.

    python3 -B tests/wrap_fixtures.py
"""

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
WRAP = ROOT / "tests/fixtures/wrap"
DOCUMENT = WRAP / "document.json"

# Pandoc's options for each output format.
FORMATS = {
    "html": ("--math-method=mathjax", "--syntax-highlighting=none"),
    "latex": ("--syntax-highlighting=none",),
    "typst": (),
}

# The options that both programs take. `default` is Pandoc's `--wrap=auto`
# at 72 columns.
MODES = {
    "default": (),
    "columns-30": ("--columns=30",),
    "columns-1": ("--wrap=auto", "--columns", "1"),
    "preserve": ("--wrap=preserve",),
    "none": ("--wrap=none", "--columns=30"),
}


def stored(mode, to):
    return WRAP / "expected" / f"{mode}.{to}"


def arguments(mode, to):
    return ["-f", "json", "-t", to, *MODES[mode]]


def pandoc(mode, to, document=None):
    source = DOCUMENT.read_bytes() if document is None else document
    return subprocess.check_output(["pandoc", *arguments(mode, to), *FORMATS[to]], input=source)


if __name__ == "__main__":
    for mode in MODES:
        for to in FORMATS:
            stored(mode, to).write_bytes(pandoc(mode, to))
