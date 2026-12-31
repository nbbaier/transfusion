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
| Breakable spaces | `$~$` turns them on and off |
| Comments and escapes | `$-- comment`, `$$` for a dollar sign |

A directive alone on its line leaves no blank line.

## Differences from Pandoc

- The `left`, `right` and `center` pipes are not supported. A template that
  uses one fails with a message. They are planned with line wrapping in
  [issue #53](https://github.com/nbbaier/transfusion/issues/53).
- With a template, Pandoc writes HTML math as MathML unless you choose
  a method. Transfusion writes TeX in `math` spans, as Pandoc does with
  `--math-method=mathjax`.
- Typst math stays TeX source. See [Typst output](typst.md#math).
- Writers do not yet set the variables that Pandoc's default templates
  read, such as `toc`, `lang` or `tables`. `pandoc-version` and `curdir`
  are not set.
- Lines are not wrapped, as with Pandoc's `--wrap=none`.
- A template that fails to compile reports the file, line and column and
  exits with 5, as in Pandoc. The wording differs.

## In Blood

```blood
let template = transfusion.compile_template("page.html", source)?
let variables: transfusion.TemplateValue = .Map { fields: [] }
let page = transfusion.render_html_page(doc, template, variables)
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
