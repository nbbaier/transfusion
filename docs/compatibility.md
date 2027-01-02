# Testing Pandoc compatibility

The initial reference is Pandoc 3.15, which emits `pandoc-api-version`
`[1,24]`. Record both versions with fixtures. The executable version and
the document schema version are separate.

## Differences from Pandoc

This is the index of every known difference. Each entry gives a short
summary and links to the section that describes it in full. Update this
list when a difference is added or fixed.

### Markdown input

- **CommonMark**: the reader follows the specification where Pandoc 3.15
  does not, for unclosed fences, single inline tags in lists and quotes,
  lone carriage returns, backticks in info strings, and blank lines after
  a link definition that starts a list item. Code keeps tabs.
  Nested image labels lose the inner image. See
  [CommonMark differences](commonmark.md#differences-from-pandoc).
- **GFM**: tables can interrupt a paragraph, `~text~` is struck out, an
  empty task stays an item, `mailto:` and `xmpp:` autolinks link whole,
  an unbalanced `)` stays in an autolink, a URL or an email address
  after a literal `<` is an autolink, email addresses are found after
  emphasis and escapes are read, and a footnote reference inside a
  bare URL is part of the URL. In footnotes, a tab before
  raw HTML becomes spaces, a link label defined in a note and outside it
  takes the note's definition, and a note that ends in an unclosed code
  or HTML block shares no link labels. YAML metadata differs as it does
  in Pandoc Markdown. See
  [GFM differences](gfm.md#differences-from-pandoc).
- **Pandoc Markdown** (`-f markdown`) reads the default grammar. Its
  extensions can be switched off, and those that Pandoc leaves off
  cannot be switched on yet. What it reads nests at most
  200 deep, and text that would
  take Pandoc very long to read is cut short. Errors in YAML metadata
  are worded differently, and a few odd YAML inputs and a `<![CDATA[`
  after a block tag are read differently. Some broken grid tables that
  stop Pandoc with an error are read, and one whose borders mark out
  far more cells than it has text is read as text. Pandoc's warnings
  about a note defined twice or never used and about a division that
  is not closed are not given. Raw TeX ends in another place
  after some commands, `\xspace` and `\ifstrequal` are not evaluated,
  and a macro parameter such as `#1` outside a definition does not stop
  a command from being raw TeX. See
  [Pandoc Markdown differences](markdown.md#differences-from-pandoc).
- **Format extensions**: `gfm`, `commonmark` and `html` take a switch
  only when it states the format's default, and no output format takes
  another. `--list-extensions` adds a note to each extension that cannot
  be switched. See [Extensions](markdown.md#extensions).

### HTML input

- **Malformed markup** is read as the HTML standard specifies, where
  Pandoc recovers in its own way. The same holds for NUL, invalid
  character references, a line break after `<pre>`, markup in `<title>`
  and the case of `type="checkbox"`.
- **Inline content stays whole.** A paragraph does not end at embedded
  content such as `canvas` or `script`, and an inline element around a
  block keeps all its content.
- **Content Pandoc drops is kept**: a title page, content between head
  tags, content of `dl` outside terms and definitions, and a cell with
  `colspan="0"`. A note inside a note is read back as one.
- **Lists and tables**: `start` is decimal only, `script` before the
  first item is no item, text after a paragraph in an item with an `id`
  is a paragraph, a body of only header rows is a table, and a table
  without rows in a cell does not end the cell.
- **Frames** are left out, and no address is fetched. Tabs in code stay
  tabs.
- **Not supported**: MathML without a TeX annotation, `svg`,
  `<base href>`, encodings other than UTF-8 and format extensions such
  as `html+raw_html`. See
  [HTML input differences](html-reader.md#differences-from-pandoc) and
  [limitations](html-reader.md#limitations).

### JSON input and limits

- Nesting deeper than 128 arrays or objects along one path fails, because
  of Blood 0.0.30. See [Filter limits](#filter-limits).
- Input that is not UTF-8 exits with 92. Pandoc reads it as Latin-1 with a
  warning. See [exit codes](options.md#exit-codes).

### HTML output

- Matches `pandoc -t html --math-method=mathjax --syntax-highlighting=none`
  on the fixtures, except for the cases listed under
  [Output rules and differences](#output-rules-and-differences). Those
  include nested notes, duplicate footnote identifiers, attribute names
  that break out of a tag, media elements and `wrapper="1"` divisions.

### LaTeX output

- Code is never highlighted. A code block containing `\end{verbatim}` is
  refused. Headings with `lang` load Babel. `csquotes: false` means false.
  Beamer, `--listings`, `--natbib`, `--biblatex`, `--number-sections` and
  `--top-level-division` are not supported. See
  [LaTeX differences](latex.md#differences-from-pandoc).

### Typst output

- Math stays TeX source. Tracked in [#35](https://github.com/nbbaier/transfusion/issues/35).
- A bibliography file name is not escaped, and `data:` images keep the
  address as their path. See [Typst differences](typst.md#differences-from-pandoc).

### Templates

- The `left`, `right` and `center` pipes are not supported
  ([#59](https://github.com/nbbaier/transfusion/issues/59)).
- HTML math defaults to TeX in `math` spans, not MathML.
- Variables that Pandoc's default templates read, such as `toc`, `lang`
  and `tables`, are not set. `pandoc-version` and `curdir` are not set.
- A template compile error exits with 5, as in Pandoc, with different
  wording. See [template differences](templates.md#differences-from-pandoc).

### Command line

- An option Transfusion lacks fails with "is not supported yet". The
  planned options are listed in [Planned](options.md#planned).

## Run the compatibility suite

From the repository root with Blood 0.0.30, Clang 17, Python 3 and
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
and unpaired UTF-16 surrogate escapes. Blood 0.0.30 limits JSON nesting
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

The [writer tests](../tests/test_writers.py) compare the output for every
JSON fixture, including the [writer fixtures](../tests/fixtures/writers),
with Pandoc's output stored in [tests/fixtures/html](../tests/fixtures/html).
They cover LaTeX and Typst the same way. See [LaTeX output](latex.md#test-against-pandoc) and
[Typst output](typst.md#test-against-pandoc).

### Output rules and differences

`-t html` writes what `pandoc -t html --math-method=mathjax
--syntax-highlighting=none` writes for every test fixture, in each
`--wrap` mode, except for the differences listed last.

- Only body blocks appear in the fragment. Lines wrap at 72 columns unless
  `--wrap` or `--columns` says otherwise. With `--wrap=none` soft breaks
  become spaces and hard breaks become `<br />` followed by a newline.
  An empty document is one line break. A paragraph that writes nothing is
  left out.
- Each heading and the blocks under it form a section, as in Pandoc's
  `makeSections`. A section is written flat: the heading takes the
  section's identifier. A division that starts with a heading and has
  other attributes than the heading becomes a `<section>` element.
  Headings use levels 1 through 6. Any other level is a paragraph, with
  the `heading` class above level 6. Identifiers are not generated.
- Attributes keep Pandoc's order: identifier, classes, then the rest. A
  name is kept if it is an HTML5 or RDFa attribute, has a namespace, or
  starts with `data-` or `aria-`. Any other name gets a `data-` prefix.
  A repeated name keeps its first value.
- Links retain their inline labels. A link inside a link becomes a span.
  Images flatten formatted labels to alternative text, omitting notes and
  raw markup. An image size in pixels is an attribute. A size in another
  unit joins the `style` attribute.
- Plain blocks have no paragraph wrapper. Lists preserve item blocks,
  start numbers and numbering styles. HTML controls list punctuation.
  An item whose first paragraph starts with `☐` or `☒`, followed by a
  space or nothing, becomes a labelled checkbox. A bullet list of such
  items gets the `task-list` class.
- A division with the `section` class is a `<section>`. A bibliography,
  with the identifier `refs` or the class `csl-bib-body`, gets
  `role="list"` and its `csl-entry` divisions `role="listitem"`. A
  `column` division's `width` becomes a style.
- Spans with the classes `mark`, `kbd`, `dfn` and `abbr` become those
  elements and `underline` becomes `<u>`. The `csl-` classes of a
  formatted bibliography entry become divisions or styles.
- Inline code with the class `sample` anywhere in its list becomes
  `<samp>`, or else with `variable` becomes `<var>`. The first of that
  class is dropped. Lines can wrap inside both, but not inside `<code>`.
- Code keeps its whitespace and escapes markup without syntax highlighting.
  Math preserves escaped TeX inside inline `\(…\)` or display `\[…\]`
  delimiters, as Pandoc's `--math-method=mathjax` does. Pandoc 3.15
  writes MathML by default. The fragment includes no scripts. Supply
  MathJax in the host page to typeset it.
- Raw `html`, `html4` and `html5` pass through in both block and inline
  positions. Raw LaTeX that is a math environment, such as `equation` or
  `align`, or a `\ref` or `\eqref`, is written as math for MathJax.
  Other raw formats are omitted. **Use trusted input.** The
  writer does not sanitize HTML, CSS or URLs.
- Notes are numbered in rendering order with return links in an endnotes
  section.
- Citations use the supplied formatted text and space-separated
  identifiers in `data-cites`. A link to `#ref-…` inside a citation gets
  `role="doc-biblioref"`. No bibliography processor runs.
- Figures place the long caption after the body. Tables place it before
  the column group and rows. Short captions are omitted. Cells inherit
  alignment from their column unless explicitly aligned. A table is laid
  on its grid first, as in Pandoc: spans are cut to fit, short rows are
  filled and extra cells are dropped. Relative column widths that add up
  to less than the page set a width on the table.

The writer differs from Pandoc 3.15 in these cases. The
[writer tests](../tests/test_writers.py) check each one.

- **A note inside a note** gets its own number and entry. Pandoc gives it
  the number of the note that holds it and loses its text.
- **A note inside a link label** has its reference moved to just after the
  link, because a link cannot hold a link.
- **A footnote identifier that is already taken**, such as an explicit
  `fn1`, makes the writer prefix its footnote identifiers and links with
  `tf-` until they are unique. Pandoc writes the identifier twice. Raw
  HTML is opaque and can still introduce duplicate identifiers.
- **An attribute name that would break out of the tag**, with a space,
  quote, `<`, `>`, `/` or `=`, is left out. Pandoc writes it as it is.
- **Small capitals with another class**, as in a span with the classes
  `smallcaps` and `shout`, get one `class` attribute. Pandoc writes two,
  and a browser keeps only the first.
- **A semicolon inside quotes or parentheses in a cell's `style`**, as in
  a `data:` address, stays in the value when the cell's alignment is
  added. Pandoc cuts the value there.
- **A standalone page names Transfusion as its generator**, where
  Pandoc's names Pandoc. `pandoc-version` is not set.
- **Video, audio and other media** are written as `<img>`. Pandoc chooses
  `<video>`, `<audio>` or `<embed>` by the file extension.
- **A division with `wrapper="1"`** stays a division. Pandoc removes it
  and puts its attributes on its one child.
