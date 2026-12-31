"""Find the writer fixtures, or rebuild their stored Pandoc 3.15 output.

    python3 -B tests/writer_fixtures.py
"""

import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
SOURCES = sorted(FIXTURES.glob("*.json")) + sorted((FIXTURES / "writers").glob("*.json"))

# The file extension and Pandoc's options for each output format.
FORMATS = {
    "html": ("html", ("--wrap=none", "--math-method=mathjax", "--syntax-highlighting=none")),
    "latex": ("tex", ("--wrap=none", "--syntax-highlighting=none")),
    "typst": ("typ", ("--wrap=none",)),
}


def stored(source, to):
    return FIXTURES / to / f"{source.stem}.{FORMATS[to][0]}"


def typst_string(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def with_raw_math(node):
    """Replace each formula with the Typst that Transfusion writes for it.

    Pandoc translates TeX math to Typst math. Transfusion keeps the TeX
    source in a raw element. See docs/typst.md.
    """
    if isinstance(node, list):
        return [with_raw_math(item) for item in node]
    if not isinstance(node, dict):
        return node
    if node.get("t") == "Image":
        # Alternative text is plain text, where both programs keep the TeX source.
        attr, alt, target = node["c"]
        return {"t": "Image", "c": [attr, alt, target]}
    if node.get("t") == "Math":
        kind, source = node["c"]
        block = "block: true, " if kind["t"] == "DisplayMath" else ""
        return {"t": "RawInline", "c": ["typst", f'#raw({block}lang: "latex", {typst_string(source)})']}
    return {key: with_raw_math(value) for key, value in node.items()}


def without_nested_notes(node, inside=False):
    """Drop each note inside a note.

    Pandoc numbers such a note like the note that holds it and loses its
    text. Transfusion writes both. See docs/compatibility.md.
    """
    if isinstance(node, list):
        kept = [item for item in node if not (inside and isinstance(item, dict) and item.get("t") == "Note")]
        return [without_nested_notes(item, inside) for item in kept]
    if not isinstance(node, dict):
        return node
    inside = inside or node.get("t") == "Note"
    return {key: without_nested_notes(value, inside) for key, value in node.items()}


def writer_input(document, to):
    """The JSON that both programs write alike: for HTML, without notes in notes."""
    if to != "html":
        return document
    return json.dumps(without_nested_notes(json.loads(document))).encode()


def reference_input(document, to):
    """The JSON for which Pandoc's output is the reference."""
    if to == "html":
        return writer_input(document, to)
    if to != "typst":
        return document
    return json.dumps(with_raw_math(json.loads(document))).encode()


def pandoc(document, to):
    return subprocess.check_output(
        ["pandoc", "-f", "json", "-t", to, *FORMATS[to][1]],
        input=reference_input(document, to),
        # Pandoc warns about language tags it cannot read.
        stderr=subprocess.DEVNULL,
    )


if __name__ == "__main__":
    for to in FORMATS:
        (FIXTURES / to).mkdir(exist_ok=True)
        for source in SOURCES:
            stored(source, to).write_bytes(pandoc(source.read_bytes(), to))
