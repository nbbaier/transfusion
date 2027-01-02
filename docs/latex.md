# LaTeX output

`-t latex` writes the LaTeX that Pandoc 3.15's `latex` writer produces for
the document body, without running Pandoc.

```sh
printf '# Tea\n\nA *hot* drink with a [menu](https://example.com).\n' | ./transfusion -f gfm -t latex
```

Add `-s` for a document that is ready to compile.

Lines wrap at 72 columns, as in Pandoc. `--wrap` and `--columns` change
that.

Use trusted input. Raw `latex` and `tex` content passes through unchanged,
and LaTeX can read files and run commands when shell escape is on. Link
and image targets are not checked.

## Standalone documents

<!-- Writer variables in lib/latex_meta.blood -->
`-s` fills Pandoc's default LaTeX template, which is built in. The result
has the preamble, the title block and the `document` environment, and
loads only the packages the body needs.

```sh
./transfusion report.md -s -t latex -o report.tex
./transfusion report.md -s -t latex -V documentclass=report -V geometry=margin=1in -M lang=de -o report.tex
pdflatex report.tex
```

Metadata fields and `-V` variables fill the template as in Pandoc. The
[Pandoc manual](https://pandoc.org/MANUAL.html#variables-for-latex)
lists them all. The most used:

| Variable | Sets |
| --- | --- |
| `title`, `subtitle`, `author`, `date`, `abstract` | The title block |
| `documentclass`, `classoption` | The class and its options. A class with chapters, such as `book` or `report`, makes each level-one heading a chapter |
| `geometry`, `margin-left`, `margin-right`, `margin-top`, `margin-bottom`, `papersize` | The page |
| `fontsize`, `fontfamily`, `mainfont`, `linestretch` | The type |
| `lang`, `dir` | The Babel language and the text direction |
| `header-includes` | Lines for the preamble. `-H FILE` adds a file's |
| `csquotes` | Quotations as `\enquote`, for the `csquotes` package |
| `colorlinks`, `linkcolor`, `urlcolor` | Coloured links |

The writer sets the rest from the body: `tables`, `multirow`, `graphics`,
`svg`, `strikeout`, `url`, `cancel`, `verbatim-in-note`, `deferred-notes`,
`subfigure`, `csl-refs`, `has-chapters`, `babel-lang` and
`babel-otherlangs`.

`documentclass` and `csquotes` change the body too, so they also apply
without `-s`.

`--toc` adds `\tableofcontents`, `--toc-depth` sets its depth and `-N`
numbers the sections. `--top-level-division=chapter` or `part` makes a
level-one heading a chapter or a part and uses the `book` class unless
you name another.

### Check that it compiles

`tools/compile_latex.py` writes the standalone LaTeX for every JSON
fixture and compiles it with pdflatex and lualatex. It needs a TeX
installation and is not part of CI.

```sh
python3 -B tools/compile_latex.py
```

Of the 32 fixtures, 17 compile in both engines and one more in lualatex
alone. The other 14 do not, and Pandoc writes the same LaTeX for each.
The script lists the cause of each. Most are input made to test edges,
such as raw LaTeX that names an unknown command. Four could meet real
documents:

- A captioned table that is not numbered.
- A note of two paragraphs in a heading.
- A block quote in a table cell that spans rows.
- Lists nested more than four deep.

## In Blood

Call `transfusion.render_latex(doc)` for unwrapped lines or
`transfusion.render_latex_with(doc, transfusion.writer_options())` to wrap
as the command line does. `transfusion.render_latex_document` fills a
template, and `transfusion.compile_default_template("latex")` gives the
built-in one.

## What a fragment needs

Without `-s` the output is a fragment. It has no preamble and no
`document` environment, so you supply both.

<!-- Macro definitions in Pandoc's data/templates/common.latex -->
The fragment uses the packages and macros that Pandoc's default template
loads. Load a package only if your documents use the feature. Copy the
macro definitions from [Pandoc's template](https://github.com/jgm/pandoc/blob/3.15/data/templates/common.latex).

| Feature | Needs |
| --- | --- |
| Links, heading labels, span and division identifiers | `hyperref` |
| Tight lists | `\tightlist`, defined in Pandoc's template |
| Task lists | `amssymb`, for `\square` and `\boxtimes` |
| Strikeout, underline and the `mark` class | `soul`, or `lua-ul` with its `soul` option in LuaLaTeX |
| Images | `graphicx` and `\pandocbounded`, defined in Pandoc's template. `svg` for SVG files |
| Tables | `longtable`, `booktabs` and `array`. `calc` for columns with widths. `multirow` for cells that span rows |
| Tables without a caption, which includes every GFM table | `\newcounter{none}`, as in Pandoc's template. The table sets `\LTcaptype` to `none` so that it is not numbered |
| Notes in tables, captions and other places `\footnote` fails | `\pandocfootnotemark` and `\pandocfootnotetext`, defined in Pandoc's template |
| Code blocks in notes | `fancyvrb` |
| Figures inside figures | `subcaption` |
| `lang` attributes | `babel` with each language loaded. A tag Pandoc cannot map to a Babel name, such as `zh-yue`, adds no command |
| `dir` attributes | `bidi`, or another package that defines `RTL` and `LTR` |
| Bibliographies from citeproc | The `CSLReferences` environment and `\citeproc` macros in Pandoc's template |
| Math | `amsmath` for the environments your formulas use |

## What the writer does

| Document content | LaTeX |
| --- | --- |
| Headings | `\section` to `\subparagraph` for levels 1 to 5, with `\label`. A deeper level becomes a paragraph. `unnumbered` adds the star and `unlisted` leaves the heading out of the contents |
| Text | Special characters are escaped. Quotation marks, dashes and ellipses become TeX ligatures |
| Notes | `\footnote`, or a mark and a deferred text inside tables, captions and other notes |
| Citations | The citation's rendered text. A link into a citeproc bibliography becomes `\citeproc` |
| Lists | `itemize`, `enumerate` with the list's number style and start, and `description` |
| Code | `\texttt` and `verbatim`, without syntax highlighting |
| Math | `\( \)` and `\[ \]`. A formula that is one AMS environment stands alone |
| Tables | `longtable`, or `table` and `tabular` with the `float` class. Spans, column widths, alignment, captions and repeated headers are kept |
| Figures | `figure` with `\caption`. Figures inside become `subfigure` |
| Raw content | `latex` and `tex` pass through. Other formats are dropped |

## Differences from Pandoc

All differences are also listed in [Testing Pandoc compatibility](compatibility.md#differences-from-pandoc).

Output is otherwise the same, byte for byte, as this command.

```sh
pandoc -f json -t latex --syntax-highlighting=none
```

- Code is never highlighted. Pandoc highlights by default, so pass
  `--syntax-highlighting=none` to compare.
- A code block that contains `\end{verbatim}` is refused: Transfusion
  prints why, writes nothing and exits with 1. LaTeX would end the block
  at that line. Pandoc switches to highlighted output for such a block,
  which Transfusion does not write yet. Code in a note is refused for
  `\end{Verbatim}` in the same way. `latex_problems` in Blood reports
  these before `render_latex` is called.
- A formula whose last line ends in a comment gets a line break before
  its closing delimiter, so the comment does not swallow it. Pandoc does
  the same but misses two cases, `x % a \%` and `x \\% c`, and its
  output for them does not compile.
- **A heading with a `lang` attribute loads Babel.** Pandoc writes
  `otherlanguage` for the heading's section but overlooks the heading
  when it lists the languages to load, so its document does not compile.
- **`csquotes: false` in the metadata means false.** Pandoc takes any
  `csquotes` field for true, writes `\enquote` and does not load the
  package.
- Only the default writer options exist. There is no Beamer output and no
  `--top-level-division`, `--listings`, `--natbib`, `--biblatex` or
  `--number-sections`.

## Test against Pandoc

<!-- Stored and live comparisons in tests/test_writers.py, regeneration in tests/writer_fixtures.py -->
The [writer tests](../tests/test_writers.py) run every JSON fixture through
Transfusion without Pandoc and compare with the stored `.tex` files in
[tests/fixtures/latex](../tests/fixtures/latex). A second class checks the
stored files against live Pandoc and converts every CommonMark and GFM
specification example with both programs. Regenerate the stored output
after changing a fixture.

```sh
python3 -B tests/writer_fixtures.py
```
