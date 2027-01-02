"""Find the Pandoc Markdown fixtures, or rebuild their stored Pandoc 3.15 JSON.

    python3 -B tests/markdown_fixtures.py

The reader is built in slices. Until a slice lands, its extensions are
switched off in Pandoc when the references are made, so that both programs
read the same grammar. Remove an extension from `UNBUILT` when Transfusion
reads it, then rebuild.
"""

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = ROOT / "tests/fixtures/markdown"

# Extensions that are on in Pandoc's `markdown` and not read yet.
UNBUILT = (
    "footnotes", "inline_notes", "pandoc_title_block", "yaml_metadata_block", "table_captions",
    "simple_tables", "multiline_tables", "grid_tables", "pipe_tables", "citations",
    "raw_tex", "raw_html", "tex_math_dollars", "latex_macros", "fenced_code_blocks",
    "fenced_code_attributes", "backtick_code_blocks", "raw_attribute",
    "markdown_in_html_blocks", "native_divs", "fenced_divs", "native_spans",
    "fancy_lists", "startnum", "definition_lists", "example_lists", "blank_before_blockquote",
    "task_lists", "line_blocks",
)

# The format name that makes Pandoc read what Transfusion reads today.
PANDOC_FORMAT = "markdown" + "".join(f"-{name}" for name in UNBUILT)


def sources():
    return sorted(MARKDOWN.glob("*.md"))


def expected(source):
    return source.with_suffix(".json")


def main():
    for source in sources():
        result = subprocess.run(
            ["pandoc", "-f", PANDOC_FORMAT, "-t", "json", str(source)], capture_output=True, check=True,
        )
        expected(source).write_bytes(result.stdout)
        print(expected(source).relative_to(ROOT))


if __name__ == "__main__":
    main()
