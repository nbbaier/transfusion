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
| `div` | A division with its attributes |
| `section`, `aside`, `header` | A division with that name as its first class |
| `main` | A division with `role="main"`. See [The main element](#the-main-element) |
| `pre` with `code` as its first child | A code block. See [Code blocks](#code-blocks) |
| `pre` otherwise | Its content, with each line end a line break and each space a no-break space |
| `hr` | A horizontal rule. Its attributes are dropped |
| `ul`, `ol` | A bullet list or an ordered list. See [Lists](#lists) |
| `dl` | A definition list. Several `dt` elements in a row are one term with line breaks between them, and each `dd` is a definition. `div` around a group is allowed |
| `blockquote` | A quotation. Its attributes are dropped |
| `table` with `caption`, `colgroup`, `col`, `thead`, `tbody`, `tfoot`, `tr`, `td`, `th` | A table. See [Tables](#tables) |
| `figure` | A figure with its attributes. Every `figcaption` directly inside it is part of the caption, before or after the content, and the rest is the content |
| `input type="checkbox"` in a list item | `☐` or `☒` and a space, which is how Pandoc marks a task |
| `div class="line-block"` | A line block, one line for each `br`, as Pandoc writes it |
| `em`, `i` | Emphasis |
| `strong`, `b` | Strong text |
| `del`, `s`, `strike` | Struck text |
| `u`, `ins` | Underlined text |
| `sup`, `sub` | Superscript and subscript |
| `q` | Quoted text. Double and single quotes alternate as quotations nest. `cite` is kept on a span inside |
| `a` with `href` | A link with its title and attributes |
| `a` without `href` | A span |
| `img` with `src` | An image. `alt` is its description, and `width`, `height` and the other attributes are kept |
| `code`, `tt` | Inline code |
| `samp`, `var` | Inline code with the class `sample` or `variable` |
| `span` | A span with its attributes, or small capitals for the class `smallcaps` or the style `font-variant: small-caps` |
| `kbd`, `mark`, `dfn`, `abbr` | A span with that name as its first class |
| `small` | A span with the class `small`. Its attributes are dropped |
| `bdo` with `dir` | A span with `dir` |
| `br` | A line break |
| `script type="math/tex"` | Math, as MathJax 2 marks it. `mode=display` gives display math |
| `math` with a TeX annotation | Math from the `annotation` with `encoding="application/x-tex"` that KaTeX and others write. `display="block"` gives display math |
| `title`, `meta name`, `lang` | Metadata. See [Metadata](#metadata) |
| `script`, `style`, `textarea`, comments | Nothing |
| Any other element | Its content, without the element |

A heading without an `id` gets one from its text, as in Pandoc's
`auto_identifiers`: lower case, punctuation other than `_`, `-` and `.`
removed, words joined by `-`, starting at the first letter. A repeat gets
`-1`, `-2` and so on, and a heading without letters is `section`.

Attributes follow Pandoc's rules:

- `id` is the identifier, or else `name`. `class` gives the classes.
  Other attributes are kept in source order.
- `data-` is dropped from a name unless what is left is an HTML
  attribute name, so `data-note` becomes `note` and `data-id` stays.
- `xml:lang` becomes `lang`. Of two attributes that end with one name,
  the first is kept.
- A link target or image address has spaces and the characters
  `<>|"{}[]^` and the backtick percent-encoded.

Text follows Pandoc's rules too:

- Runs of spaces, tabs and line ends become one space, or a soft break
  when the run has a line end. Space at the start and end of a block is
  dropped.
- A no-break space and other Unicode spaces are text. Character
  references are decoded.
- A space at the edge of emphasis, a link or a quotation moves outside
  it. Neighbouring emphasis of one kind becomes one element.
- Text directly in `body`, or in an element that is dropped, becomes a
  plain block. Beside a paragraph, a heading, a code block, a quotation
  or a list it becomes a paragraph. Inside a division it stays plain.
- Inside inline code, each run of text is one code inline, and markup
  such as `b` stays around it.
- A C1 control character (U+0080 to U+009F) becomes the Windows-1252
  character at its byte, as a mislabelled page intends.

### Code blocks

`<pre><code>` is a code block. The attributes of `pre` and of `code` are
read together, and `pre` wins where both have one. A class loses a
leading `language-`, so `<code class="language-python">` gives the class
`python`. Tags inside the code are dropped, `br` is a line end, and one
line end before `</pre>` is removed.

### Lists

- An item holds plain text or paragraphs as its markup says. Plain text
  beside a paragraph, a heading, a code block or a quotation in one item
  becomes a paragraph. Beside a nested list it stays plain.
- `start` on `ol` is the first number. The numbering style comes from
  `type` (`1`, `a`, `A`, `i`, `I`), or else from a class such as
  `lower-roman`, or else from `list-style-type` in `style`. The
  delimiter is always the default.
- An `id` on `li` is kept: on a span around the item's first plain
  block, or else on a division around the whole item.
- Content in a list but outside any `li` joins the item before it.
- A `dl` that does not alternate terms and definitions, or that holds
  content outside them, is not read as a list. Its content stands where
  the list was.

### Tables

- The caption holds blocks. The table, each `thead`, `tbody` and `tfoot`,
  each row and each cell keep their attributes.
- Without `thead`, a first row of only `th` cells is the head when the
  rows stand directly in the table. Inside a `<tbody>` tag, rows of `th`
  cells at the start are the head of that body.
- `th` cells at the start of every row of a body are row headers when
  they take the same number of columns in each row.
- A cell's alignment comes from `align`, or else from `text-align` in
  `style`, and neither stays among its attributes. A column has the
  alignment of its cell in the first body row.
- `rowspan` and `colspan` are read. `rowspan="0"` reaches the end of its
  part of the table. A span that reaches past the table or over another
  cell is cut, a cell without room is dropped, and a short row gets empty
  cells.
- A column width is a percentage in `width` on `col`, or in a `style`
  that starts with `width:`. `width="2*"` is a share of what the
  percentages leave. Other widths are not read. Without `col`, columns
  have no width when every cell is at most one line, and equal widths
  otherwise.
- Pandoc reads a table from a caption, columns, a head, bodies and a
  foot, in that order, with the foot allowed before the bodies, and with
  at least one row. Anything else, such as two captions or text outside
  the cells, is not read as a table. Its content stands where the table
  was.

### The main element

As in Pandoc, a document with one `main` element, or one element with
`role="main"`, is read as that element alone. Everything outside it is
dropped, so the navigation and footer of a web page do not reach the
output. The division itself stays only when it has an identifier or a
class. With several such elements, they are kept and the rest is dropped.

### Metadata

- `<title>` is the `title`.
- Each `<meta name="..." content="...">` in the head is a field with that
  name, such as `author`, `date`, `keywords` or `description`. A name
  that repeats gives a list. `meta` elements with `property`,
  `http-equiv` or `charset` are not read.
- `lang` on `html` or `body` is the `lang`.

## Limitations

- Footnotes are planned for v0.9. Until then a footnote reference is a
  link and the notes are a list at the end.
- MathML is not converted to TeX. Without a TeX annotation, the text of a
  `math` element stays in a span with the class `math`. Pandoc's own
  `<span class="math inline">` stays a span, as in Pandoc, because the
  `html` format has no TeX math extension by default.
- `svg` is left out with its content. Pandoc makes it an image with a
  `data:` address.
- `<base href>` is not applied to link targets.
- An inline element cannot hold a block. See the differences below. A
  link around a block, as in `<a href="/x"><div>card</div></a>`, loses
  its target.
- The input must be UTF-8. Other encodings and `<meta charset>` are not
  read.
- Format extensions such as `html+raw_html` are not supported, so no raw
  HTML is kept and `-f html+tex_math_dollars` does not exist yet.
- **Use trusted input.** The reader runs no script and fetches nothing,
  but link targets such as `javascript:`, image addresses and attributes
  such as `onclick` and `style` are kept as they are. The writers do not
  sanitize them.

## Differences from Pandoc

Pandoc reads tags one after another and recovers from errors in its own
way. This reader follows the HTML standard for malformed markup, so the
two can differ there. `<b>one<i>two</b>three</i>` is strong text holding
emphasis and then plain text here.

For well-formed HTML the reader differs in these cases:

- **Embedded content in inline content.** Pandoc ends a paragraph at
  `canvas`, `output`, `meta`, `script`, `textarea` and an `img` without
  `src`, and a checkbox outside a list item, and the text on either
  side becomes plain blocks. Outside a
  paragraph it does the same for `button`, `object`, `video` and the
  like inside emphasis or a link. Here the paragraph or inline element
  stays whole, and the element is read as it is elsewhere.
- **A block inside an inline element.** In `<b>bold<p>text</p>more</b>`
  Pandoc makes `bold` strong and leaves the rest plain. Here the tags of
  the inline element are dropped and all its content is kept.
- **Frames.** The content of `iframe`, `noembed` and `noframes` is left
  out. Pandoc reads it as HTML, and for an `iframe` with `src` it fetches
  that address and reads what it gets.
- **NUL and invalid references.** NUL is dropped, and `&#0;` and a
  reference past U+10FFFF become U+FFFD, as the standard says. Pandoc
  keeps NUL and writes `?` for an invalid reference.
- **A line break after `<pre>`.** The standard drops a line break
  directly after `<pre>`. Pandoc keeps it as a line break, and does not
  read `<pre>` followed by a line break and `<code>` as a code block.
- **Tabs.** A tab in code stays a tab. The `pandoc` command turns tabs
  into spaces before reading unless `--preserve-tabs` is given.
- **The start of a list.** `start` is read as decimal digits. Pandoc
  also accepts Haskell's other number forms, such as `0x10`.
- **The title.** Markup in `<title>` is text, as the standard says.
  Pandoc ends the title at the first tag. A `<title>` or `<meta>` before
  the body is metadata even when the source has no `<head>` tag. Pandoc
  reads the title as a paragraph then.
- **A body of header rows.** `<tbody>` whose rows all hold only `th`
  cells is a body with head rows and no other rows. Pandoc reads no
  table at all when white space stands before `</tbody>` there.
- **A table without rows in a cell.** It is not a table, and the cell
  goes on after it. Pandoc ends the cell there and puts the rest after
  the outer table.
- **Content of `dl` outside terms and definitions.** In
  `<dl><dt>t</dt><dd>d</dd><p>after</p></dl>` Pandoc drops `after`. Here
  no list is read and all the content is kept.
- **`script` before the first list item.** Pandoc reads
  `<ol><script>…</script><li>a</li></ol>` as an empty item and then `a`.
  Here `script` and `style` there are no item.
- **The case of `type="checkbox"`.** The value is matched without
  regard to case, as the standard says. Pandoc reads a task only from
  lower case.
- **An item with an `id`.** In `<li id="x"><p>first</p>second</li>` the
  text after the paragraph becomes a paragraph, as it does without the
  `id`. Pandoc leaves it plain there.
- **A column span below one.** `colspan="0"` and a negative `colspan`
  count as one column. Pandoc counts them as given when it sizes the
  table, so a table whose widest row has such a cell loses cells.

## Test against Pandoc

The [reader tests](../tests/test_html_reader.py) read each HTML file in
[tests/fixtures/html-reader](../tests/fixtures/html-reader) and compare
the result with the stored output of `pandoc -f html -t json` and
`pandoc -f html -t html5`. They run without Pandoc. A second class checks
the stored files and the differences above against Pandoc when it is
installed.
