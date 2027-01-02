# Templates

`--template FILE` fills a Pandoc template with the document, without
running Pandoc. The template language is the one in Pandoc 3.15, so a
template written for `pandoc --template` works unchanged.

```sh
printf '<title>$title$</title>\n<main>\n  $body$\n</main>\n' > page.html
printf '# Tea\n\nServed *hot*.\n' | ./transfusion -f gfm -t html --template page.html -M title=Menu
```

```html
<title>Menu</title>
<main>
  <h1 id="tea">Tea</h1>
  <p>Served <em>hot</em>.</p>
</main>
```

A template needs `-t html`, `-t latex` or `-t typst`. A name without an
extension takes the output format's, so `--template page -t html` reads
`page.html`. Partials are read from the template's directory.

Pandoc's own default templates are not included yet, so there is no `-s`
option. See [issue #48](https://github.com/nbbaier/transfusion/issues/48).

Use trusted templates and input. A template can read any file that a
partial names, and raw content in the document passes through unchanged.

## Variables

<!-- Context building in lib/standalone.blood, options in cli/main.blood -->
| Source | Becomes |
| --- | --- |
| Document metadata | A variable for each field, written in the output format. Lists, maps and booleans keep their shape |
| `-M KEY=VALUE` (`--metadata`) | A metadata field that replaces the document's. `true` and `false` are booleans. A repeated key makes a list |
| `-V KEY=VALUE` (`--variable`) | A variable that is used as written and wins over metadata of the same name. A repeated key makes a list |
| `body` | The document body, unless a variable or field has that name |
| `meta-json` | The metadata as JSON |
| `sourcefile`, `outputfile` | The input files as a list and the output file, or `-` for standard streams |

`KEY:VALUE` works like `KEY=VALUE`. A key alone is set to `true`.

The HTML writer also sets the variables Pandoc's writer sets. A field or
variable of the same name replaces each.

| Variable | Value |
| --- | --- |
| `pagetitle` | The title as plain text. Without a title, the first input's name without its extension, or `-` for standard input |
| `author-meta`, `date-meta`, `description-meta` | The authors, the date as `YYYY-MM-DD` if Pandoc can read it, and the description, as plain text |
| `math` | The element that loads MathJax, if the document has math |
| `toc`, `table-of-contents` | The list of links that `--toc` asks for, if the document has headings |
| `mathjax`, `mathjaxurl` | True, and the MathJax address |
| `abstract-title` | "Abstract" in the document's language, from Pandoc's translations |
| `document-css` | True unless `css` is set |
| `csl-css`, `csl-entry-spacing` | Set when the document has a bibliography division |
| `html5`, `idprefix`, `quotes`, `table-caption-below` | True, empty, false and false |
| `transfusion-version` | Transfusion's version |

`pandoc-version` is not set.

## Standalone pages

`-s` fills Pandoc's default HTML template and writes a complete page.

```sh
./transfusion menu.md -s -o menu.html
./transfusion menu.md -s -c menu.css -M title=Menu -M lang=fr -o menu.html
./transfusion -D html > page.html
```

The page is what `pandoc -s --math-method=mathjax` writes, except for the
line that names the generator. The built-in templates are Pandoc 3.15's,
kept in [data/templates](../data/templates). `-D html` prints the one for
HTML. To change it, save it, edit it and pass it with `--template`.

A template named with `--template` that is not a file is looked for among
the built-in ones, so `--template default.html5` works. A partial that is
not beside the template is looked for there too, as in Pandoc.

`-s -t latex` fills Pandoc's default LaTeX template. See
[LaTeX](latex.md#standalone-documents) for the variables it reads.

`-s -t typst` fills Pandoc's default Typst template. See
[Typst](typst.md#standalone-documents).

## Syntax

<!-- Parser in lib/template.blood, renderer in lib/template_render.blood -->
The [Pandoc manual](https://pandoc.org/MANUAL.html#template-syntax)
describes the language. Transfusion supports all of it except the three
alignment pipes.

| Construct | Example |
| --- | --- |
| Variables and fields | `$title$`, `${title}`, `$author.name$` |
| Conditions | `$if(x)$ … $elseif(y)$ … $else$ … $endif$` |
| Loops | `$for(author)$ … $sep$ … $endfor$`, `$it$`, `$author[, ]$` |
| Partials | `$header()$`, `$author:person()$`, `$author:person()[, ]$` |
| Pipes | `uppercase`, `lowercase`, `length`, `pairs`, `first`, `last`, `rest`, `allbutlast`, `reverse`, `chomp`, `nowrap`, `alpha`, `roman` |
| Nesting | `$^$` indents the lines that follow to its column. A variable alone on an indented line is indented on every line |
| Breakable spaces | `$~$` turns them on and off. Lines then break at the line length |
| Comments and escapes | `$-- comment`, `$$` for a dollar sign |

A directive alone on its line leaves no blank line.

## Differences from Pandoc

All differences are also listed in [Testing Pandoc compatibility](compatibility.md#differences-from-pandoc).

- The `left`, `right` and `center` pipes are not supported. A template that
  uses one fails with a message. See
  [issue #59](https://github.com/nbbaier/transfusion/issues/59).
- With a template, Pandoc writes HTML math as MathML unless you choose
  a method. Transfusion writes TeX in `math` spans, as Pandoc does with
  `--math-method=mathjax`.
- Typst math stays TeX source. See [Typst output](typst.md#math).
- Writers do not yet set the variables that Pandoc's default templates
  read, such as `toc`, `lang` or `tables`. `pandoc-version` and `curdir`
  are not set.
- A template that fails to compile reports the file, line and column and
  exits with 5, as in Pandoc. The wording differs.

## In Blood

```blood
let template = transfusion.compile_template("page.html", source)?
let variables: transfusion.TemplateValue = .Map { fields: [] }
let page = transfusion.render_html_page(doc, template, variables, transfusion.writer_options())
```

`compile_template` needs `std.sys.Fs` to read partials and fails with a
`TemplateError` that holds the path, line, column and message.
`render_latex_document` and `render_typst_document` fill a template for
the other formats. `render_template(template, context)` fills one from
values alone, with no document.

## Test against Pandoc

<!-- Stored and live comparisons in tests/test_templates.py -->
The [template fixtures](../tests/fixtures/templates) pair one document and
a set of templates with Pandoc 3.15's output in each format. The
[template tests](../tests/test_templates.py) check the stored output
without Pandoc. A second class checks the stored output against Pandoc and
fills a template with every writer fixture and specification example in
both programs. Run `python3 -B tests/template_fixtures.py` to regenerate
the stored output.
