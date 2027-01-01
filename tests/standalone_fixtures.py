"""Find the standalone fixtures, or rebuild their stored Pandoc 3.15 output.

    python3 -B tests/standalone_fixtures.py
"""

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
STANDALONE = ROOT / "tests/fixtures/standalone"

# Pandoc's own options. Transfusion writes math as MathJax expects, which
# is not Pandoc's default.
PANDOC = ("--math-method=mathjax", "--syntax-highlighting=none")

# Each case is the options that both programs take, run in the fixture
# directory. `document.json` has a title block, math, a note and a
# bibliography. `plain.json` has one paragraph and no metadata.
CASES = {
    "page": ("document.json", "-s", "-t", "html", "--wrap=none"),
    "page-wrapped": ("document.json", "-s", "-t", "html"),
    "untitled": ("plain.json", "-s", "-t", "html", "--wrap=none"),
    "options": (
        "plain.json", "-t", "html", "--wrap=none", "-c", "a.css", "--css=b's.css", "-T", "Pre & fix",
        "-H", "header.html", "-B", "before.html", "--include-after-body=after.html",
    ),
    "mathjax-address": (
        "document.json", "-s", "-t", "html", "--wrap=none", "--math-method=mathjax:https://example.org/mathjax.js?config=x",
    ),
    "overrides": (
        "document.json", "--standalone", "-t", "html", "--wrap=none",
        "-M", "pagetitle=Custom", "-V", "lang=de", "-M", "date=2020-01-01", "-M", "author=Solo",
    ),
    "two-inputs": ("plain.json", "document.json", "-s", "-t", "html", "--wrap=none", "-M", "title="),
    "named-template": ("plain.json", "-t", "html", "--wrap=none", "--template", "default.html5"),
}


def stored(name):
    return STANDALONE / "expected" / f"{name}.html"


def pandoc(name):
    options = [option for option in CASES[name] if not option.startswith("--math-method")]
    methods = [option for option in CASES[name] if option.startswith("--math-method")]
    return subprocess.check_output(["pandoc", *options, *(methods or PANDOC[:1]), PANDOC[1]], cwd=STANDALONE)


if __name__ == "__main__":
    (STANDALONE / "expected").mkdir(exist_ok=True)
    for name in CASES:
        stored(name).write_bytes(pandoc(name))
