# Typst output

`-t typst` writes the Typst markup that Pandoc 3.15's `typst` writer
produces for the document body, without running Pandoc. Math is the one
planned exception.

```sh
printf '# Tea\n\nA *hot* drink with a [menu](https://example.com).\n' | ./transfusion -f gfm -t typst
```

Add `-s` for a document with a title block and page setup.

Lines wrap at 72 columns, as in Pandoc. `--wrap` and `--columns` change
that.

Use trusted input. Raw `typst` content passes through unchanged and can
read files in the project. Link and image targets are not checked.

## Standalone documents

<!-- Writer variables in lib/typst_meta.blood -->
`-s` fills Pandoc's default Typst template, which is built in.

```sh
./transfusion report.md -s -t typst -o report.typ
./transfusion report.md -s -t typst -V papersize=a4 -V fontsize=11pt -M lang=de -o report.typ
typst compile report.typ
```

Metadata fields and `-V` variables fill the template as in Pandoc:

| Variable | Sets |
| --- | --- |
| `title`, `subtitle`, `date`, `abstract`, `thanks`, `keywords` | The title block |
| `author` | A list of names, or of maps with `name`, `affiliation` and `email` |
| `lang` | The language and, from a tag such as `pt-BR`, the region |
| `papersize`, `margin`, `columns` | The page. `margin` is a map, as in `margin: {x: 2cm, y: 3cm}` |
| `mainfont`, `fontsize`, `mathfont`, `codefont`, `linestretch` | The type |
| `section-numbering`, `page-numbering` | Numbering patterns, such as `1.1`. Pages are numbered `1` unless set |
| `bibliography`, `csl`, `nocite` | Typst's own bibliography |
| `header-includes` | Typst markup before the document. `-H FILE` adds a file's |
| `template` | A Typst file to import `conf` from, in place of the built-in one |

`--toc` adds an outline, `--toc-depth` sets its depth and `-N` numbers
the headings with the pattern `1.1.1.1.1` unless `section-numbering` is
set.

A bibliography division from citeproc sets the paragraph spacing and
hanging indent that its style calls for.

### Check that it compiles

`tools/compile_typst.py` writes the standalone Typst for every JSON
fixture and compiles it. It needs the `typst` program and is not part of
CI. Images are replaced by empty boxes.

```sh
python3 -B tools/compile_typst.py
```

With Typst 0.15.1, 22 of the 32 fixtures compile. The script lists the
cause for each of the other ten. Most name something the fixture lacks,
such as a bibliography file or the target of a link. One is output that
Pandoc writes the same way: a table head whose only row has no cells.

## In Blood

Call `transfusion.render_typst(doc)` for unwrapped lines or
`transfusion.render_typst_with(doc, transfusion.writer_options())` to wrap
as the command line does. `transfusion.render_typst_document` fills a
template, and `transfusion.compile_default_template("typst")` gives the
built-in one.

## What a fragment needs

Without `-s` the output is a fragment with no page setup.

<!-- Definitions in Pandoc's data/templates/default.typst -->
The fragment compiles on its own in Typst 0.15 or later. Earlier versions
lack `divider`, which thematic breaks use. Define it first.

```typst
#let divider = line(start: (25%, 0%), end: (75%, 0%))
```

Pandoc's template also sets tables without strokes and puts table captions
on top. Copy those rules from [Pandoc's template](https://github.com/jgm/pandoc/blob/3.15/data/templates/default.typst)
if you want the same look. A citation needs a `#bibliography` in your
document.

## What the writer does

| Document content | Typst |
| --- | --- |
| Headings | `=` markers and a label. `unnumbered` and `unlisted` headings use `#heading` |
| Text | Markup characters are escaped. Quotation marks, dashes and non-breaking spaces use Typst's shorthands |
| Formatting | `#emph`, `#strong`, `#strike`, `#underline`, `#super`, `#sub` and `#smallcaps`. The `mark` class uses `#highlight` |
| Notes | `#footnote` |
| Citations | `@key` with a supplement, or `#cite` for other forms |
| Links and images | `#link` and `image`, with dimensions and alternative text |
| Lists | `-`, `+` and `/` markers. An ordered list with its own start or style sets `enum` in a block |
| Code | Backticks, or `#raw` when the code has a language or a backtick |
| Tables | `#table` in a `#figure`, with alignment, widths, spans, header and footer |
| Figures | `#figure` with a caption and a label |
| Attributes | `typst:` and `typst:text:` attributes become arguments, as in Pandoc. `lang` sets the text language, with extended subtags as in `zh-yue` and without the region |
| Raw content | `typst` passes through. Other formats are dropped |

## Math

Pandoc translates TeX math into Typst math. Transfusion does not yet. It
keeps the TeX source in a raw element marked as LaTeX.

```typst
#raw(lang: "latex", "x^2")
#raw(block: true, lang: "latex", "\\frac{1}{2}")
```

The source shows as code. A show rule on `raw.where(lang: "latex")` can
hand it to a package that sets TeX math. [Issue #35](https://github.com/nbbaier/transfusion/issues/35)
tracks the decision on translating it.

## Differences from Pandoc

All differences are also listed in [Testing Pandoc compatibility](compatibility.md#differences-from-pandoc).

Output is otherwise the same, byte for byte, as this command.

```sh
pandoc -f json -t typst
```

- Math stays TeX source, as described above.
- **A bibliography file's name is written as it is.** Pandoc escapes it
  as markup inside a string, so `my_refs.bib` becomes `my\_refs.bib`,
  which Typst rejects.
- An image with a `data:` address keeps the address as its path, which
  Typst cannot load. Pandoc decodes the data into `bytes`.

## Test against Pandoc

<!-- Stored and live comparisons in tests/test_writers.py, regeneration in tests/writer_fixtures.py -->
The [writer tests](../tests/test_writers.py) run every JSON fixture through
Transfusion without Pandoc and compare with the stored `.typ` files in
[tests/fixtures/typst](../tests/fixtures/typst). The stored files are
Pandoc's output for the fixture with each formula replaced by the raw
element above. Formulas in image alternative text are left alone, because
both programs write their TeX source there. A second class checks them against live Pandoc and converts
every CommonMark and GFM specification example with both programs.
Regenerate the stored output after changing a fixture.

```sh
python3 -B tests/writer_fixtures.py
```
