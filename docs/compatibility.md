# Testing Pandoc compatibility

The initial reference is Pandoc 3.15, which emits `pandoc-api-version`
`[1,24]`. Record both versions with fixtures. The executable version and
the document schema version are separate.

## Run the compatibility suite

From the repository root with Blood 0.0.22, Clang 17, Python 3 and
Pandoc 3.15 on the path, run the following commands.

```sh
pandoc --version
blood check
blood lint
blood test
blood build filter.main -o ./transfusion
python3 -B -m unittest discover -s tests -v
```

The final command checks the [constructor inventory](../tests/fixtures/README.md),
every identity round trip, the external heading filter, invalid input,
HTML, LaTeX and Typst fragments for every fixture and every
[specification example](../tests/fixtures/spec/README.md), [templates](templates.md)
filled in each format, and the Markdown fixtures read and written without Pandoc. The comparisons preserve numeric tokens so a
boolean cannot silently become a number. Use the reference Pandoc version
for reproducibility because newer releases may emit another API version.

## Filter limits

The CLI accepts API `[1,24]`. It rejects unknown tags, unexpected fields
and unpaired UTF-16 surrogate escapes. Blood 0.0.22 limits JSON nesting
to 128 arrays and objects along one path. A valid Pandoc document with
64 nested block quotes can exceed this limit. The filter exits nonzero
without emitting a partial document.

## Reproduce the first fixture

Run this with Pandoc alone to see the expected tree.

```sh
printf 'A *word*.^[A **note**.]\n' | pandoc -f markdown -t json
```

The outer paragraph contains an emphasized word and a note. The note
contains a second paragraph with strong text. A walker that visits only
the top-level paragraphs will miss the strong text.

## Test the identity filter

1. Generate a reference document with Pandoc and save its JSON.
2. Decode it into Blood values, then encode it without edits.
3. Compare parsed JSON values. Ignore object key order and whitespace
   between tokens. Preserve array order, string contents, and the API version.
4. Read the result with `pandoc -f json -t json` and compare again.
   Check the direct output first so normalization cannot hide lost data.

The corpus includes metadata with inline and block content, Unicode, links
with attributes, citations, raw content, figures and tables with spanning cells.

## Test a real transformation

Run the filter through [Pandoc's JSON filter interface](https://pandoc.org/filters.html).
Pass the target format as an argument, read one JSON document from stdin,
and reserve stdout for the transformed document. Compare against a fixture
where only the selected heading levels change.

For malformed input, unknown tags, and unsupported API versions, test for
a nonzero exit, a useful diagnostic on stderr, and no partial document on
stdout. Decide which additional API versions to support before accepting them.

## Test HTML fragments

Pipe Pandoc JSON into Transfusion with `-t html`.

```sh
printf 'A *café* and **tea**.\n' | pandoc -f markdown -t json | ./transfusion -t html
```

The [CLI tests](../tests/test_cli.py) compare every shared JSON fixture
byte for byte with Pandoc 3.15 using this command.

```sh
pandoc -f json -t html5 --wrap=none --math-method=mathjax < tests/fixtures/literal-content.json
./transfusion -t html --wrap=none < tests/fixtures/literal-content.json
```

The [Markdown tests](../tests/test_markdown.py) cover the standalone
readers. See [CommonMark support](commonmark.md#test-against-pandoc) and
[GFM support](gfm.md#test-against-pandoc).

The [writer tests](../tests/test_writers.py) cover LaTeX and Typst the
same way. See [LaTeX output](latex.md#test-against-pandoc) and
[Typst output](typst.md#test-against-pandoc).

### Output rules and differences

- Only body blocks appear in the fragment. Lines wrap at 72 columns unless
  `--wrap` or `--columns` says otherwise, as in Pandoc. With `--wrap=none`
  soft breaks become spaces and hard breaks become `<br />` followed by a newline.
  An empty document produces no bytes. An explicitly empty paragraph produces
  `<p></p>`. Pandoc omits empty paragraphs and ends an empty fragment with
  a newline.
- Headings use levels 1 through 6 and fall back to paragraphs outside
  that range. The writer preserves explicit identifiers and classes.
  It keeps common HTML attributes such as `lang`, `dir`, `title`, `style`,
  `role`, `aria-*` and `data-*`, prefixes other names with `data-` and
  skips malformed names. It does not perform Pandoc's full section
  restructuring or generate identifiers.
- Links retain their inline labels. Images flatten formatted labels to
  alternative text, omitting notes and raw markup. Pixel dimensions use
  HTML attributes and percentages use CSS. Unit conversion and CSS
  formatting may differ from Pandoc.
- Plain blocks have no paragraph wrapper. Lists preserve item blocks,
  start numbers and numbering styles. HTML controls list punctuation.
  An item whose first paragraph starts with `☐` or `☒`, followed by a
  space or nothing, becomes a labelled checkbox. A bullet list of such
  items gets the `task-list` class.
  Divisions with the `section` class become sections.
- Code keeps its whitespace and escapes markup without syntax highlighting.
  Math preserves escaped TeX inside inline `\(…\)` or display `\[…\]`
  delimiters instead of Pandoc 3.15's default MathML. The fragment
  includes no scripts. Supply MathJax in the host page to typeset it.
- Raw `html`, `html4` and `html5` pass through in both block and inline
  positions. Other raw formats are omitted. **Use trusted input.** The
  writer does not sanitize HTML, CSS or URLs.
- Notes are numbered in rendering order with return links in an endnotes
  section. Unlike Pandoc 3.15, the writer gives nested notes distinct
  numbers and moves references inside link labels just after the link.
  If generated IDs collide with explicit Pandoc identifiers, the writer
  prefixes the footnote IDs and links with `tf-` until they are unique.
  Raw HTML is opaque and can still introduce duplicate IDs.
- Citations use the supplied formatted text and space-separated
  identifiers in `data-cites`. No bibliography processor runs.
- Figures place the long caption after the body. Tables place it before
  the column group and rows. Short captions are omitted. Cells inherit
  alignment from their column unless explicitly aligned. The writer expects
  a valid table grid and does not repair missing or overlapping cells.
