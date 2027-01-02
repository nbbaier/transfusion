# Changelog

Changes that affect people who use Transfusion. The newest release is first.

## Unreleased

### Changed

- Building needs Blood 0.0.30.
- `-f gfm` links a URL or an email address that follows a literal `<`, as
  in `<http://example.com/a b>`. GitHub does the same. Pandoc keeps the
  text. See [GFM differences](docs/gfm.md#differences-from-pandoc).
- `-f gfm` links an email address inside `_emphasis_`, and one written
  with an escape or a character reference, as GitHub does.

### Fixed

- `-f gfm` links an email address inside square brackets, as Pandoc does.
- With `-f commonmark` and `-f gfm`, a list item that starts with a link
  reference definition keeps the content after its next blank line, and
  the list no longer splits in two.

## v0.7.0 — 2027-01-02

### Changed, and may break scripts

- **Markdown files are read as Pandoc's Markdown.** Without `-f`, a
  `.md`, `.markdown`, `.txt` or other Markdown file, standard input
  named `-`, and a file with an unknown extension are now read as
  `markdown`, as in Pandoc. They were read as `gfm`. Pass `-f gfm` for
  the earlier result. The two differ: Pandoc's Markdown has footnotes,
  citations, definition lists, metadata blocks, smart punctuation and
  raw TeX, reads `a_b_c` without emphasis, and gives headings
  identifiers by other rules. See
  [Pandoc Markdown support](docs/markdown.md#markdown-gfm-or-commonmark).

### Fixed

- The Markdown reader no longer takes very long on a long run of `&` or
  of backticks, or on many link addresses in `<` that have no end.
- A `\def` with a very long parameter text no longer stops the run, and
  a damaged grid table with borders but no cells no longer uses up
  memory. Both are read as text.
- A line after a definition list no longer applies a TeX macro that it
  defines to the math before the definition.
- Math is no longer left as text in a long document that has raw TeX
  but no macros.
- A metadata file larger than about 1 MB is read.

### Added

- `-f gfm` reads footnotes, as Pandoc's `gfm` does: `[^label]` and its
  definition `[^label]: text`, with continuation lines, several blocks in
  a note, and definitions in quotations and list items. Before,
  `[^label]` was read as a link or as text. `-f commonmark` does not
  change. See [GFM footnotes](docs/gfm.md#footnotes).
- `-f gfm` reads a block of YAML at the start of the document as
  metadata, as Pandoc's `gfm` does. The text of each value is read as
  GFM. Before, the block became a rule and a heading. YAML that cannot
  be read ends the run with exit code 64. In Blood, `read_gfm` now fails
  with `BadMetadata` for such YAML, so a call needs `?` or `catch`. See
  [GFM metadata](docs/gfm.md#yaml-metadata).
- `-f html` reads HTML. The source is parsed as the HTML standard
  specifies, and paragraphs, headings, inline formatting, links, images,
  code, lists, quotations, tables, figures, footnotes, divisions and metadata become the tree
  Pandoc's `html` reader builds. A `.html`, `.htm` or `.xhtml` input
  file is now read as HTML, where it was refused before.
  See [HTML input](docs/html-reader.md).
- `-f markdown` reads the first part of Pandoc's Markdown: paragraphs,
  headings with identifiers and attributes, emphasis, code spans, escapes,
  character references, line breaks and horizontal rules. Other syntax is
  read as plain text for now.
  See [Pandoc Markdown support](docs/markdown.md).
- `-f markdown` reads links, images and reference links with their
  definitions, links to headings by their text, autolinks, figures,
  bracketed spans, attributes on links, images and code, strikeout,
  superscript and subscript, and smart punctuation.
- `-f markdown` reads bullet lists, ordered lists with their start
  number, style and delimiter, check boxes, block quotes and indented
  code, with Pandoc's rules for indentation and for tight and loose lists.
- `-f markdown` reads fenced code blocks with a language and attributes,
  and raw blocks and raw inlines marked with `{=format}`.
- `-f markdown` reads math between dollar signs, raw TeX commands and
  environments, and TeX macro definitions, which it expands in math and
  raw TeX as Pandoc does. Where raw TeX ends follows Pandoc for the
  commands in general use. A macro that expands to itself without end is
  an error with exit code 91. See
  [the differences](docs/markdown.md#differences-from-pandoc).
- `-f markdown` reads raw HTML, Markdown inside HTML block elements,
  `<div>` and `<span>` with their attributes, and fenced divisions
  between lines of colons.
- `-f markdown` reads pipe tables, and table captions that start with
  `Table:` or `:`, with attributes for the table in braces at the end
  of the caption. `--columns` decides when a pipe table gets relative
  column widths.
- Extensions of `markdown` can be switched off by name, as in
  `-f markdown-smart-implicit_figures`. Every extension that Pandoc has
  on by default can be. Those it has off cannot be switched on yet.
  `--list-extensions[=FORMAT]` prints Pandoc's list for a format.
  See [Extensions](docs/markdown.md#extensions).
- `-f markdown` reads grid tables: cells with any blocks in them,
  cells that span rows and columns, header and footer rows, and
  alignments. With this the reader reads all that is on in Pandoc's
  `markdown` by default.
- `-f markdown` reads simple and multiline tables, with and without a
  header. Columns and alignments come from the lines of dashes, and
  the widths of a multiline table are shares of `--columns`.
- `-f markdown` reads metadata: blocks of YAML between `---` lines,
  anywhere in the document, and Pandoc's title block of `%` lines.
  YAML that cannot be read ends the run with exit code 64.
- `--metadata-file` reads metadata from a YAML or JSON file, for any
  input format. The document's own metadata wins over it, and `-M` over
  both.
- `-f markdown` reads footnotes, notes written in the text as `^[text]`,
  and citations such as `[see @key, p. 3]` and `@key [p. 3]`. Citations
  become `Cite` elements and are not formatted.
- `-f markdown` reads definition lists, example lists that number
  through the document with `@label` references, and line blocks.
- `-f markdown` is tested against Pandoc's own Markdown tests: its eight
  test documents and 722 cases from its command tests. All but five
  cases give the same tree, and those five are
  [listed](docs/markdown.md#differences-from-pandoc).
  `tools/fuzz_markdown.py` reads damaged input to look for crashes.

### Fixed

- `-t html` writes inline code with the class `sample` or `variable` as
  `<samp>` or `<var>`, as Pandoc does, where it wrote `<code>`.
- A byte-order mark at the start of an input is dropped, as in Pandoc.
  Before, a JSON document with one was refused, and several Markdown files
  kept the mark of each file after the first as text.

## v0.6.0 — 2027-01-01

### Changed, and may break scripts

- **Lines wrap at 72 columns.** `-t html`, `-t latex` and `-t typst` now
  break lines as `pandoc` does by default. Pass `--wrap=none` for the
  earlier output, with each paragraph on one line. `render_html`,
  `render_latex` and `render_typst` in Blood still write unwrapped lines.
- **HTML output follows Pandoc more closely.** A heading in a division
  can now make that division a `<section>`. Attributes come in Pandoc's
  order, and more names are written without a `data-` prefix. An empty
  paragraph is left out and an empty document is one line break. Image
  sizes, table spans and bibliography markup match Pandoc.
  See [HTML output rules](docs/compatibility.md#output-rules-and-differences).
- **Positional arguments are input files.** `transfusion a.md` reads the
  file. With no options, one argument without a dot or slash is still the
  format name Pandoc passes to a filter.
- **Exit codes follow Pandoc.** A bad option exits with 6, an unknown
  format with 21 or 22, and invalid JSON input with 64. Each was 1 before.
  See [Command-line options](docs/options.md#exit-codes).
- **Error messages changed.** Invalid JSON input prints one line that starts
  with `JSON parse error`. A bad option points to `--help` and no longer
  prints the usage line.

- **LaTeX output is refused when it would not compile.** A code block
  that contains `\end{verbatim}` makes `-t latex` fail with a message
  where it wrote broken LaTeX before.

### Added

- `--toc`, `--toc-depth`, `-N`, `--number-offset`, `--section-divs`,
  `--top-level-division` and `--shift-heading-level-by`, as in Pandoc.
  See [Command-line options](docs/options.md).
- `-s -t typst` writes a Typst document from Pandoc's default template,
  with the title block, authors and affiliations, language and region,
  page and font settings and the bibliography.
  See [Standalone documents](docs/typst.md#standalone-documents).
- `tools/compile_typst.py` compiles the Typst for every fixture.
- A language tag written with an underscore, such as `de_AT`, now finds
  the word for "Abstract" in that language.
- `-s -t latex` writes a LaTeX document that is ready to compile, from
  Pandoc's default template. The writer reports the packages the body
  needs. `documentclass`, `classoption`, `geometry`, `fontsize`, `lang`
  and the other template variables work as in Pandoc.
  See [Standalone documents](docs/latex.md#standalone-documents).
- `tools/compile_latex.py` compiles the LaTeX for every fixture with
  pdflatex and lualatex.
- `-s` writes a standalone HTML page from Pandoc's default template, with
  `-c`, `-T`, `-H`, `-B`, `-A`, `--math-method=mathjax[:URL]` and `-D`.
  See [Standalone pages](docs/templates.md#standalone-pages).
- Raw LaTeX math environments, `\ref` and `\eqref` are written for
  MathJax in HTML, as Pandoc does. They were left out before.
- **A license.** Transfusion is now under the GNU General Public License,
  version 2 or later, as Pandoc is. See [LICENSE](LICENSE) and
  [Third-party notices](THIRD-PARTY-NOTICES.md).
- Pandoc's default templates for HTML, LaTeX and Typst, in
  [data/templates](data/templates). Nothing uses them yet.
- `--template`, `-M` and `-V` fill Pandoc templates. See [Templates](docs/templates.md).
- Input files, `-o`, and formats chosen by file extension.
- `--wrap`, `--columns`, `--version`, `--help`, `--quiet`,
  `--fail-if-warnings` and the format lists.
