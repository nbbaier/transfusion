# HTML input

`-f html` reads HTML into the tree that Pandoc 3.15's `html` reader
builds, without running Pandoc. A file named `.html`, `.htm` or `.xhtml`
is read as HTML when `-f` is not given.

```sh
printf '<h1>Menu</h1><p>A <em>café</em>.</p>' | ./transfusion -f html -t typst
./transfusion page.html -t latex
```

In Blood, call `transfusion.read_html(source)`.

The [`html5` package](../html5/README.md) parses the source as the
[HTML standard](https://html.spec.whatwg.org/multipage/parsing.html)
specifies, so tags that are missing, misplaced or left open are read as a
browser reads them. The reader then builds Pandoc's tree from the
elements.

## Supported elements

| Element | Read as |
| --- | --- |
| `p` | A paragraph. An empty one is left out. Its attributes are dropped |
| `h1` to `h6` | A heading with its `id`, its classes and its other attributes |
| `em`, `i` | Emphasis |
| `strong`, `b` | Strong text |
| `br` | A line break |
| `head`, `script`, `style`, `textarea`, comments | Nothing |
| Any other element | Its content, without the element |

A heading without an `id` gets one from its text, as in Pandoc's
`auto_identifiers`: lower case, punctuation other than `_`, `-` and `.`
removed, words joined by `-`, starting at the first letter. A repeat gets
`-1`, `-2` and so on, and a heading without letters is `section`. In an
attribute name, `data-` is dropped unless what is left is an HTML
attribute name, so `data-note` becomes `note` and `data-id` stays.

Text follows Pandoc's rules:

- Runs of spaces, tabs and line ends become one space, or a soft break
  when the run has a line end. Space at the start and end of a block is
  dropped.
- A no-break space and other Unicode spaces are text. Character
  references are decoded.
- A space at the edge of emphasis moves outside it. Neighbouring emphasis
  of one kind becomes one element.
- Text directly in `body`, or in an element that is dropped, becomes a
  plain block. Beside a paragraph or a heading it becomes a paragraph.
- A C1 control character (U+0080 to U+009F) becomes the Windows-1252
  character at its byte, as a mislabelled page intends.

## Limitations

- Only the elements above have a meaning yet. Links, images, code,
  lists, quotations, tables, divisions, spans and metadata are planned
  for v0.9. Until then their content is read and the element is dropped.
- `svg` and `math` are left out with their content.
- The input must be UTF-8. Other encodings and `<meta charset>` are not
  read.
- Format extensions such as `html+raw_html` are not supported.
- **Use trusted input.** The reader runs no script and fetches nothing,
  but attributes are kept as they are, and later versions will keep link
  targets such as `javascript:` too. The writers do not sanitize them.

## Differences from Pandoc

Pandoc reads tags one after another and recovers from errors in its own
way. This reader follows the HTML standard for malformed markup, so the
two can differ there. `<b>one<i>two</b>three</i>` is strong text holding
emphasis and then plain text here.

For well-formed HTML the reader differs in these cases:

- **Embedded content in a paragraph.** Pandoc ends a paragraph at
  `canvas`, `output`, `meta`, `script`, `textarea` and an `img` without
  `src`, and the text on either side becomes plain blocks. Here the
  paragraph stays whole, and the element is read as it is elsewhere.
- **A block inside an inline element.** In `<b>bold<p>text</p>more</b>`
  Pandoc makes `bold` strong and leaves the rest plain. Here the tags of
  the inline element are dropped and all its content is kept.
- **Frames.** The content of `iframe`, `noembed` and `noframes` is left
  out. Pandoc reads it as HTML, and for an `iframe` with `src` it fetches
  that address and reads what it gets.
- **NUL and invalid references.** NUL is dropped, and `&#0;` and a
  reference past U+10FFFF become U+FFFD, as the standard says. Pandoc
  keeps NUL and writes `?` for an invalid reference.

## Test against Pandoc

The [reader tests](../tests/test_html_reader.py) read each HTML file in
[tests/fixtures/html-reader](../tests/fixtures/html-reader) and compare
the result with the stored output of `pandoc -f html -t json` and
`pandoc -f html -t html5`. They run without Pandoc. A second class checks
the stored files and the differences above against Pandoc when it is
installed.
