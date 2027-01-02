# Command-line options

Transfusion takes the options below with Pandoc's names and spellings, so
a script written for `pandoc` needs few changes. `transfusion --help`
prints the same list.

```sh
./transfusion --version
./transfusion --list-output-formats
./transfusion menu.md -o menu.html --quiet
```

## Supported

<!-- Option parsing in cli/main.blood -->
| Option | Notes |
| --- | --- |
| `-f`, `-r`, `--from`, `--read` | `json`, `commonmark`, `gfm`, [`html`](html-reader.md) or [`markdown`](markdown.md). An extension that is on by default for `markdown` can be switched off, as in `markdown-smart`. Other switches fail unless they state the format's default. See [Extensions](markdown.md#extensions) |
| `-t`, `-w`, `--to`, `--write` | `json`, `html` (or `html5`), `latex` or `typst` |
| `-o`, `--output` | A file, or `-` for standard output |
| `-s`, `--standalone` | A complete HTML page, LaTeX document or Typst document from Pandoc's default template. See [Standalone pages](templates.md#standalone-pages) |
| `--template` | See [Templates](templates.md) |
| `-D`, `--print-default-template` | Prints the built-in template for `html`, `latex` or `typst` |
| `-c`, `--css` | A style sheet to link. Repeat it for more. The default styles are then left out |
| `-T`, `--title-prefix` | Text before the page title. Implies `-s` |
| `-H`, `--include-in-header`, `-B`, `--include-before-body`, `-A`, `--include-after-body` | A file to place in the page. Each implies `-s` |
| `--math-method` | `mathjax` or `mathjax:URL`. Other methods are not supported yet |
| `--mathjax` | Accepted with Pandoc's warning that it is deprecated |
| `-M`, `--metadata` | `KEY=VALUE`, `KEY:VALUE` or `KEY` alone. It wins over the document's metadata |
| `--metadata-file` | A YAML or JSON file of metadata, for any input format. Its text is read as Pandoc Markdown. The document's own metadata wins over it, and a later file over an earlier one. A file that is missing ends the run with exit code 98, and YAML that cannot be read with 64 |
| `-V`, `--variable` | The same forms |
| `--wrap` | `auto` breaks lines at spaces and is the default. `none` writes each paragraph on one line. `preserve` keeps the line breaks of the source |
| `--columns` | The line length for `--wrap=auto`. 72 unless set. With `-f markdown`, a pipe table with a longer line gets relative column widths, and the widths of a multiline or grid table are shares of it |
| `--toc`, `--table-of-contents` | A table of contents in a standalone document. HTML gets a list of links. LaTeX and Typst ask the engine for one |
| `--toc-depth` | The deepest heading level listed, 1 to 6. 3 unless set |
| `-N`, `--number-sections` | Numbers headings. `unnumbered` headings are left out |
| `--number-offset` | The numbers before the first headings, for HTML, as in `--number-offset=1,4`. Implies `-N` |
| `--section-divs` | Wraps each HTML section in a `section` element |
| `--top-level-division` | Whether a level-one heading is a `section`, `chapter` or `part` in LaTeX |
| `--shift-heading-level-by` | Moves every heading by a number of levels. A heading that opens the document and would rise above level one becomes the title. Any other becomes a paragraph |
| `--list-input-formats`, `--list-output-formats` | The formats that work today |
| `--list-extensions[=FORMAT]` | The extensions Pandoc lists for the format, `markdown` unless named, each with `+` or `-` for its default. A note follows those that [cannot be switched](markdown.md#extensions) |
| `--quiet` | Hides warnings |
| `--verbose` | Accepted. There is nothing more to report yet |
| `--fail-if-warnings` | Exits with 3 and writes nothing when there was a warning |
| `-v`, `--version`, `-h`, `--help` | |
| `--promote-headings` | Transfusion's own. Raises every heading by one level and leaves level one alone |

A value follows its option after a space or `=`, or directly after a
short option, as in `-thtml`. Long options are not abbreviated: write
`--output`, not `--out`. Short switches are not combined.

## Exit codes

Failures use the codes in the [Pandoc manual](https://pandoc.org/MANUAL.html#exit-codes).
Each prints one message on standard error and writes no output.

| Code | Failure |
| --- | --- |
| 1 | A file cannot be read or written, or the document cannot be written as LaTeX that compiles |
| 3 | A warning with `--fail-if-warnings` |
| 5 | A template does not compile |
| 6 | An unknown option, a missing value, or a Pandoc option that is not supported yet |
| 21 | An unknown input format, or one Pandoc reads and Transfusion does not yet |
| 22 | The same for output formats |
| 23 | A format extension that the format does not have, or a switch that is not supported yet |
| 64 | Input that is not a Pandoc JSON document of API version 1.24 |
| 91 | A TeX macro in Markdown that expands to itself without end |
| 92 | Input that is not UTF-8. Pandoc reads it as Latin-1 with a warning |
| 97 | A template file that cannot be found |

The messages are Transfusion's own. Do not match on their wording.

## Planned

A Pandoc option that Transfusion lacks fails with "is not supported yet",
so a script does not run with an option silently ignored. These are
planned in the [roadmap](roadmap.md).

| Option | Milestone |
| --- | --- |
| `--eol` | v0.6 |
| `--tab-stop`, `-p`, `--preserve-tabs`, `--file-scope` | v0.7 |
| `--mathml`, `--katex`, the other values of `--math-method` | v0.8 |
| `--reference-links`, `--reference-location`, `--markdown-headings` | v0.9 |
| `-C`, `--citeproc`, `--bibliography`, `--csl`, `--citation-abbreviations`, `--natbib`, `--biblatex` | v0.10 |
| `-d`, `--defaults`, `--data-dir`, `--resource-path` | Before 1.0 |
| `--syntax-highlighting`, `--highlight-style`, `--no-highlight`, `-L`, `--lua-filter`, `--pdf-engine` | After 1.0 |

## Out of scope

Options for formats outside the plan fail the same way and are not
planned: slide shows (`-i`, `--slide-level`), EPUB (`--epub-*`), Word and
OpenDocument (`--reference-doc`, `--track-changes`), notebooks
(`--ipynb-output`), fetching from the web (`--request-header`,
`--no-check-certificate`, `--embed-resources`, `--extract-media`) and
JSON filters run by Transfusion itself (`-F`, `--filter`). Transfusion
stays usable as a filter under Pandoc.
