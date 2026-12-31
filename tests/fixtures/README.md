# Pandoc JSON fixtures

The reference for all JSON files here is Pandoc 3.15, document API
`[1,24]`. The corpus includes Pandoc output and hand-built cases for
values that Markdown alone cannot express, such as distinct citation
hashes, empty short captions and complex table sections.

<!-- Fixture discovery and assertions in tests/test_filter.py -->
The [identity test](../test_filter.py) runs every JSON file in this directory through the
compiled filter, rereads the result with Pandoc and runs Pandoc with
the filter attached. See the [compatibility plan](../../docs/compatibility.md)
for the comparison rules.

## API 1.24 constructor inventory

<!-- Fixture mapping in tests/test_coverage.py and the typed document model in lib/ -->
The [executable inventory](../test_coverage.py) assigns each of the 64
tagged constructors in [pandoc-types 1.24](https://github.com/jgm/pandoc-types/blob/1.24/src/Text/Pandoc/Definition.hs)
to one representative fixture. The identity test passes every fixture
through the typed Blood decoder and encoder.

Some constructors and newtypes have no JSON tag of their own. The table
shows where to inspect their representation.

| Pandoc constructor | Blood representation | Representative fixture |
| --- | --- | --- |
| Pandoc, Meta | Document and its metadata map | [metadata](metadata.json) |
| Format | Format string in a raw block or inline | [literal content](literal-content.json) |
| Citation | Citation record in a Cite node | [citations](citations.json) |
| Caption | Optional short inlines and long blocks | [figures](blocks-figures.json) |
| TableHead, TableFoot | TableSection in the head and foot positions | [table](blocks-table.json) |
| TableBody, RowHeadColumns | TableBody and its row header count | [table](blocks-table.json) |
| Row, Cell, RowSpan, ColSpan | Row and Cell records with integer spans | [table](blocks-table.json) |

The [nested heading fixture](headings.json) combines multiple containers
in one document. Its level-one title stays fixed while the eight other
headings move up one level. The [rewrite test](../test_headings.py) checks
the complete output, including the original attributes and inline content.

## Writer output

<!-- Stored and live comparisons in tests/test_writers.py -->
The [html](html), [latex](latex) and [typst](typst) directories hold Pandoc 3.15's output
for every JSON file here and in [writers](writers), which adds cases for
the writers alone. The HTML files are Pandoc's output after
`without_nested_notes` has dropped each note inside a note, which Pandoc
loses and Transfusion writes. The Typst files are Pandoc's output
after `with_raw_math` in [writer_fixtures.py](../writer_fixtures.py) has
replaced each formula with the raw element Transfusion writes, because
Pandoc translates math and Transfusion does not yet. The [writer tests](../test_writers.py)
use them without Pandoc. Run `python3 -B tests/writer_fixtures.py` to
regenerate them.

## Templates

<!-- Stored and live comparisons in tests/test_templates.py -->
The [templates](templates) directory holds one document, a template for
each part of Pandoc's template language, and Pandoc 3.15's output for
each in HTML, LaTeX and Typst. The [template tests](../test_templates.py)
use them without Pandoc. Run `python3 -B tests/template_fixtures.py` to
regenerate the stored output. See [Templates](../../docs/templates.md).

## Line wrapping

<!-- Stored and live comparisons in tests/test_wrap.py -->
The [wrap](wrap) directory holds one document with long lines and Pandoc
3.15's output for it in each format with the default wrapping, two line
lengths, `--wrap=preserve` and `--wrap=none`. The [wrap tests](../test_wrap.py)
use them without Pandoc. Run `python3 -B tests/wrap_fixtures.py` to
regenerate the stored output. The other stored fixtures are unwrapped, and
their tests pass `--wrap=none`.

## Markdown sources

<!-- Stored and live comparisons in tests/test_markdown.py -->
The [commonmark](commonmark) and [gfm](gfm) directories pair each Markdown
source with Pandoc 3.15's JSON and HTML output for that dialect. The
[reader tests](../test_markdown.py) use them without Pandoc. See
[CommonMark support](../../docs/commonmark.md#test-against-pandoc) for the
commands that regenerate them. The [spec](spec/README.md) directory holds every
example from the CommonMark and GFM specifications.
