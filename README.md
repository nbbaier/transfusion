# Transfusion

Transfusion is a project to port the core of [Pandoc](https://pandoc.org/) to
[Blood](https://github.com/anomalyco/blood). The first goal is a library and
JSON filter that can transform a document between any reader and writer
provided by Pandoc.

<!-- Supported document variants and public functions in lib/document.blood -->
By default the filter reads a Pandoc JSON document (API 1.24) and writes
it back unchanged. The Blood library exposes `transfusion.decode` and
`transfusion.encode` for working with typed metadata, blocks and inlines,
including lists, tables, figures, notes, citations and literal content.

## Build and run

<!-- Workspace entry point in cli/package.blood, integration test in tests/test_filter.py, versions in .github/workflows/ci.yml -->
Tested with Blood 0.0.30, Clang 17, Pandoc 3.15 (JSON API 1.24) and Python 3.
The [CI workflow](.github/workflows/ci.yml) is the reference environment. It
pins those versions and runs every check below on each push and pull request.
Run these commands from the repository root. The workspace
pins its Blood version, and the first build downloads the Blood packages
pinned in `package.lock`.

```sh
blood build filter.main -o ./transfusion
printf 'A *word*.^[A **note**.]\n' | pandoc -f markdown --filter ./transfusion -t html
```

## Promote headings

<!-- Heading visitor in lib/walk.blood and examples/promote -->
The example filter moves each heading up one level, leaving level one
unchanged. Pandoc handles Markdown input and HTML output.

```sh
printf '# Title\n\n### Section\n' | pandoc -f markdown --filter ./examples/promote -t html
```

In Blood, `transfusion.walk_headings` visits metadata first, then body blocks,
including nested notes. The callback receives a mutable level and read-only
attributes and inlines. It can collect information or edit levels in place.

## Convert Markdown without Pandoc

<!-- Readers in lib/commonmark*.blood, options in cli/main.blood -->
Choose formats with `-f` (`--from`) and `-t` (`--to`), as in Pandoc. Both
default to `json`. Transfusion reads `json`, `markdown`, `commonmark`, `gfm` and `html`, and
writes `json`, `html`, `latex` and `typst`. None of the commands below runs Pandoc.

```sh
printf '# Menu\n\n- *café*\n- **tea**\n' | ./transfusion -f commonmark -t html
printf '# Menu\n\nA *café*.\n' | ./transfusion -f commonmark -t latex
printf '# Menu\n\nA *café*.\n' | ./transfusion -f gfm -t typst
printf '# Menu\n' | ./transfusion -f commonmark | pandoc -f json -t docx -o menu.docx
printf '| Drink | Hot |\n|:--|:-:|\n| ~~tea~~ | yes |\n\n- [x] order\n' | ./transfusion -f gfm -t html
```

In Blood, call `transfusion.read_commonmark(source)` or
`transfusion.read_gfm(source)`. See [CommonMark support](docs/commonmark.md)
and [GFM support](docs/gfm.md) for the supported syntax, limitations and
differences from Pandoc. Use trusted input because raw HTML and link
targets pass through unchanged.

`-f html` reads HTML, parsed as the HTML standard specifies, into the
tree Pandoc's `html` reader builds: text, lists, tables, figures,
footnotes and metadata. It reads back the HTML that Transfusion and
Pandoc write. See [HTML input](docs/html-reader.md).

```sh
printf '<h1>Menu</h1><p>A <em>café</em>.</p>' | ./transfusion -f html -t typst
```

`-f markdown` reads Pandoc's own Markdown, with the extensions that are
on by default. Each can be switched off, as in `-f markdown-smart`. It
is what a Markdown file is read as without `-f`. Use `-f gfm` for text
written for GitHub and `-f commonmark` for plain CommonMark. See
[Pandoc Markdown support](docs/markdown.md).

## Render HTML fragments

<!-- HTML mode in cli/main.blood and supported nodes in lib/html.blood -->
Pipe a Pandoc JSON document into `./transfusion -t html` or call
`transfusion.render_html(doc)` in Blood. Both render the document body
without a page shell. A bare `html` argument, which Pandoc passes to
every filter, still selects the JSON identity filter.

Use trusted input. The writer passes raw HTML through and does not sanitize
URLs. See [HTML compatibility](docs/compatibility.md#test-html-fragments)
for math, citations and other output rules.

```sh
printf '# Menu\n\nA *café* and **tea**.^[Served hot.]\n' | pandoc -f markdown -t json | ./transfusion -t html
```

## Write LaTeX and Typst fragments

<!-- Writers in lib/latex*.blood and lib/typst*.blood -->
`-t latex` and `-t typst` write the document body as Pandoc 3.15 does,
byte for byte on the test corpus, except that Typst formulas stay TeX
source. In Blood, call
`transfusion.render_latex(doc)` or `transfusion.render_typst(doc)`.

```sh
printf 'A *café* and **tea**.^[Served hot.]\n' | pandoc -f markdown -t json | ./transfusion -t latex
printf '| Drink | Hot |\n|:--|:-:|\n| tea | yes |\n' | ./transfusion -f gfm -t typst
```

The output has no preamble. [LaTeX output](docs/latex.md) lists the
packages and macros your document must load. [Typst output](docs/typst.md)
explains why math stays TeX source for now. Use trusted input because raw
LaTeX and Typst pass through unchanged.

## Convert files

<!-- File arguments and format inference in cli/main.blood -->
Name input files and an output file as in Pandoc. Several inputs are read
in order as one document, and `-` is standard input.

```sh
./transfusion intro.md menu.md -o menu.html
./transfusion menu.md -o menu.tex
./transfusion menu.md -t typst
```

Without `-f` or `-t`, the file extension chooses the format, and files
are converted to HTML when nothing else says. Markdown files (`.md`,
`.markdown`, `.txt` and Pandoc's other Markdown extensions) are read as
`markdown`, as are standard input named `-` and a file with an unknown
extension. One thing differs from Pandoc:

- With no file arguments and no options, Transfusion stays a JSON filter.
  A single argument without a dot or slash is taken as the format name
  Pandoc passes to a filter, so name such a file `./notes`.

Lines wrap at 72 columns, as in Pandoc. `--wrap=none` writes each
paragraph on one line, and `--columns` sets another length.

`--version`, `--help`, `--quiet` and the format lists work as in Pandoc, and
failures exit with Pandoc's codes. See [Command-line options](docs/options.md).

## Fill a template

<!-- Template engine in lib/template*.blood and lib/standalone.blood -->
`--template FILE` fills a Pandoc template with the body and metadata. The
template language is Pandoc's, so existing templates work unchanged.
`-M` sets metadata and `-V` sets variables, as in Pandoc.

```sh
printf '<title>$title$</title>\n<main>\n  $body$\n</main>\n' > page.html
printf '# Tea\n\nServed *hot*.\n' | ./transfusion -f gfm -t html --template page.html -M title=Menu
```

`-s` writes a complete HTML page from Pandoc's default template, which is
built in. `-c` links a style sheet in place of the default styles.

```sh
printf '# Tea\n\nServed *hot*.\n' | ./transfusion -f gfm -t html -s -M title=Menu -o menu.html
```

See [Templates](docs/templates.md) for the syntax, the variables and the
differences from Pandoc. `-s -t latex` writes a document that is ready
to compile, and `-s -t typst` does the same for Typst. See
[LaTeX](docs/latex.md) and [Typst](docs/typst.md).

`--toc` adds a table of contents, `-N` numbers the sections and
`--shift-heading-level-by` moves every heading, as in Pandoc.

```sh
./transfusion report.md -s --toc -N -o report.html
```

## Verify

<!-- Integration suite in tests/test_*.py -->

After building, run the Blood checks and the Python integration suite.
The suite compares parsed JSON directly, after Pandoc rereads the output,
and with Pandoc invoking the filter itself.

```sh
blood check
blood lint
blood test
python3 -B -m unittest discover -s tests
```

## Project plans

<!-- Project planning documents in docs/ -->
- [Roadmap](docs/roadmap.md) lists released milestones and the formats planned next.
- [CommonMark support](docs/commonmark.md) lists the syntax the reader accepts.
- [GFM support](docs/gfm.md) covers tables, task lists, footnotes and the other GitHub extensions.
- [HTML input](docs/html-reader.md) lists the elements the HTML reader accepts.
- [Pandoc Markdown support](docs/markdown.md) lists what `-f markdown` reads so far.
- [LaTeX output](docs/latex.md) lists the packages a fragment needs and the differences from Pandoc.
- [Typst output](docs/typst.md) covers Typst markup and how math is written.
- [Templates](docs/templates.md) covers `--template`, the template syntax and the variables.
- [Changelog](CHANGELOG.md) records what changes between releases.
- [Command-line options](docs/options.md) lists the Pandoc options that work, the exit codes and what is planned.
- [Compatibility plan](docs/compatibility.md) describes how to test the filter and the HTML, LaTeX and Typst writers against Pandoc.

## License

Transfusion is free software under the GNU General Public License, version
2 or later. See [LICENSE](LICENSE). It is a port of parts of Pandoc, which
uses the same license. [Third-party notices](THIRD-PARTY-NOTICES.md) lists
the other work it includes.

Copyright (C) 2026 Nico Baier.
