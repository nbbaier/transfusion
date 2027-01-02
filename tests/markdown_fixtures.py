"""Find the Pandoc Markdown fixtures, or rebuild their stored Pandoc 3.15 JSON.

    python3 -B tests/markdown_fixtures.py

`tests/fixtures/markdown` holds documents read with every default extension
on. `tests/fixtures/markdown-switches/switches.md` uses every extension that
can be switched off, and is stored once for each one, read without it.
"""

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = ROOT / "tests/fixtures/markdown"

SWITCHED = ROOT / "tests/fixtures/markdown-switches/switches.md"

# The format name that makes Pandoc read what Transfusion reads.
PANDOC_FORMAT = "markdown"

# The extensions that are on in Pandoc's `markdown`. Each can be switched off.
SWITCHES = (
    "all_symbols_escapable", "auto_identifiers", "backtick_code_blocks", "blank_before_blockquote",
    "blank_before_header", "bracketed_spans", "citations", "definition_lists", "escaped_line_breaks",
    "example_lists", "fancy_lists", "fenced_code_attributes", "fenced_code_blocks", "fenced_divs", "footnotes",
    "grid_tables", "header_attributes", "table_attributes", "implicit_figures", "implicit_header_references",
    "inline_code_attributes", "inline_notes", "intraword_underscores", "latex_macros", "line_blocks",
    "link_attributes", "markdown_in_html_blocks", "multiline_tables", "native_divs", "native_spans",
    "pandoc_title_block", "pipe_tables", "raw_attribute", "raw_html", "raw_tex", "shortcut_reference_links",
    "simple_tables", "smart", "space_in_atx_header", "startnum", "strikeout", "subscript", "superscript",
    "task_lists", "table_captions", "tex_math_dollars", "yaml_metadata_block",
)


def sources():
    return sorted(MARKDOWN.glob("*.md"))


def expected(source):
    return source.with_suffix(".json")


def without(name):
    """Where `SWITCHED` is stored as Pandoc reads it without one extension."""
    return SWITCHED.with_name(f"{name}.json")


def main():
    for source in sources():
        result = subprocess.run(
            ["pandoc", "-f", PANDOC_FORMAT, "-t", "json", str(source)], capture_output=True, check=True,
        )
        expected(source).write_bytes(result.stdout)
        print(expected(source).relative_to(ROOT))
    for name in SWITCHES:
        result = subprocess.run(
            ["pandoc", "-f", f"markdown-{name}", "-t", "json", str(SWITCHED)], capture_output=True, check=True,
        )
        without(name).write_bytes(result.stdout)
        print(without(name).relative_to(ROOT))


if __name__ == "__main__":
    main()
