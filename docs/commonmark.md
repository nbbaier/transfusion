# CommonMark support

`-f commonmark` reads UTF-8 CommonMark from stdin and emits Pandoc
JSON (API `[1,24]`), or an HTML fragment with `-t html`. Pandoc is not needed.
Blood's `md` package parses CommonMark 0.31.2. Transfusion turns its events
into the same [document model](../lib/document.blood) that the filter uses.

## Supported syntax

| Syntax | Notes |
| --- | --- |
| Paragraphs and line breaks | Soft breaks and both hard break forms |
| Headings | ATX levels 1 to 6 and setext, without generated identifiers |
| Emphasis and strong text | `*` and `_`, nested and combined |
| Links and images | Inline, reference and autolink forms, with optional titles |
| Code | Spans, fenced blocks and indented blocks. The first word of an info string becomes the class |
| Lists | Bullet and ordered (`1.` and `1)`), tight and loose, any starting number |
| Block quotes | Including lazy continuation lines |
| Thematic breaks | `***`, `---` and `___` |
| Raw HTML | Blocks and inlines pass through unchanged |
| Escapes and entities | Decoded in text, targets, titles and info strings |

Tested nesting includes bullet and ordered lists inside each other,
quotations in lists, lists in quotations, quotations in both, and code or
headings as list items. Tight items contain `Plain` blocks and loose
items contain `Para` blocks.

## Limitations

- Tables, strikeout, task lists and bare URL links need [`-f gfm`](gfm.md).
  Pandoc Markdown extensions are not read. This includes footnotes, math,
  attributes, metadata and smart punctuation.
- Text is not converted to Unicode's composed form (NFC) as Pandoc does.
  `e` followed by a combining acute accent stays two characters.
- Input must be valid UTF-8. The command reads the whole document before
  writing anything.
- **Use trusted input.** Raw HTML, `javascript:` and other targets are kept.
- Thousands of nested containers or emphasis levels can exhaust the stack.
  In testing, HTML output handled 5,000 nested quotes and crashed at 10,000.
  A crash exits nonzero with nothing on stdout. Pandoc JSON read back into
  Transfusion has a [lower nesting limit](compatibility.md#filter-limits).

## Known parser defect

A list item that starts with a link reference definition loses the content
after its next blank line, and the list splits in two. Pandoc is correct. This
comes from the `md` package in Blood 0.0.22 and is tracked as
[anomalyco/blood#2260](https://github.com/anomalyco/blood/issues/2260).
Move the definition outside the list to avoid it.

## Differences from Pandoc

All differences are also listed in [Testing Pandoc compatibility](compatibility.md#differences-from-pandoc).

The reader follows the CommonMark specification where Pandoc 3.15 does not.

- An unclosed fence ends without an extra newline. The same applies to an
  HTML block such as `<style>` left open at the end of the document.
- A line holding a single inline tag, such as `<b>`, continues a list item's
  or quotation's paragraph. Pandoc closes the container and starts a raw block.
- A blank line after an indented code block counts when deciding whether a
  list is loose.

- A lone carriage return is a line ending. Pandoc drops it.
- A backtick fence cannot have a backtick in its info string, even escaped.
  Pandoc opens a code block.

Two more differences come from the parser and the writer.

- An image whose whole label is another image, `![![alt](inner)](outer)`,
  keeps only the outer image and the inner text.
- Code blocks have no syntax highlighting. Other [HTML output rules](compatibility.md#output-rules-and-differences)
  apply too.

Pandoc's command line expands tabs before parsing. Transfusion keeps tabs in
code, like Pandoc with `--preserve-tabs`.

## Test against Pandoc

The [specification test](../tests/test_spec.py) reads all 652 examples of
CommonMark 0.31.2. Four differ from Pandoc, all for the unclosed fence and
HTML block rule above. See the [stored examples](../tests/fixtures/spec/README.md).

The [fixture tests](../tests/test_markdown.py) convert each
[fixture](../tests/fixtures/commonmark) in an empty environment and compare
the result with stored output. A separate class checks the stored output
against Pandoc. To regenerate it after editing a source, run the following.

```sh
for source in tests/fixtures/commonmark/*.md; do
  base="${source%.md}"
  pandoc -f commonmark --preserve-tabs -t json "$source" | jq . > "$base.json"
  pandoc -f commonmark --preserve-tabs -t html5 --wrap=none \
    --syntax-highlighting=none "$source" > "$base.html"
done
```
