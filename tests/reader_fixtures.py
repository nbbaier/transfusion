"""Find the HTML the writers' tests store, or rebuild Pandoc 3.15's reading of it.

    python3 -B tests/reader_fixtures.py
"""

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
REREAD = FIXTURES / "html-reader/reread"

# `-t html` output for every shared JSON, CommonMark and GFM fixture and
# for the writers' own cases. tests/test_writers.py and
# tests/test_markdown.py hold the HTML writer to these files.
GROUPS = ("html", "commonmark", "gfm")

# Stored HTML that is not compared with Pandoc. See docs/html-reader.md.
NOT_COMPARED = {
    "html/inline-markup": "raw HTML with a tag that is never closed",
    "html/literal-edges": "raw HTML with tags that are never closed",
    "html/table-spans": "Pandoc reads no table where a body has only header rows",
}

# Pandoc's options where the plain command differs for a documented reason.
OPTIONS = {
    # The pandoc command turns tabs into spaces before the reader runs.
    "commonmark/links-code": ("--preserve-tabs",),
}


def written():
    """The name and the path of each stored HTML file."""
    found = []
    for group in GROUPS:
        for path in sorted((FIXTURES / group).glob("*.html")):
            found.append((f"{group}/{path.stem}", path))
    return found


def stored(name):
    return REREAD / f"{name}.json"


def pandoc_reading(name, source):
    command = ["pandoc", "-f", "html", "-t", "json", *OPTIONS.get(name, ())]
    # Pandoc warns about a reference without a note and the like.
    return subprocess.check_output(command, input=source, stderr=subprocess.DEVNULL)


def main():
    for name, path in written():
        if name in NOT_COMPARED:
            continue
        stored(name).parent.mkdir(parents=True, exist_ok=True)
        stored(name).write_bytes(pandoc_reading(name, path.read_bytes()))


if __name__ == "__main__":
    main()
