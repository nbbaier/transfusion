# Pandoc Markdown support

`-f markdown` reads Pandoc's own Markdown and emits the tree that Pandoc
3.15's `markdown` reader builds, without running Pandoc.

```sh
printf '# Menu {#menu .short}\n\nA *café* with snake_case, see the [menu].\n' | ./transfusion -f markdown -t html
```

In Blood, call `transfusion.read_markdown(source)`. It fails with
`MacroLoop` when a TeX macro expands to itself without end.

The reader reads all the syntax that is on in Pandoc's `markdown` by
default, and each of those [extensions](#extensions) can be switched
off.

## Markdown, GFM or CommonMark

`markdown` is the default for Markdown, as in Pandoc. Without `-f`, a
file that ends in `.md`, `.markdown`, `.mdown`, `.mdwn`, `.mkd`, `.mkdn`,
`.rmd`, `.text` or `.txt` is read as `markdown`. So are standard input
named `-` and, with a warning, a file whose extension says nothing.

| Format | Use it for |
| --- | --- |
| `markdown` | Documents written for Pandoc: footnotes, citations, definition lists, metadata blocks, math, raw TeX, attributes and smart punctuation |
| [`gfm`](gfm.md) | Text written for GitHub, such as a README or an issue: bare URLs become links, `~text~` is struck out, and headings get GitHub's identifiers |
| [`commonmark`](commonmark.md) | Text that follows the CommonMark specification and nothing more |

The same text can give another tree in each. `a_b_c` is emphasis
nowhere, but `*a**b*` is emphasis only in `gfm` and `commonmark`. A list
needs a blank line before it in `markdown`. `"quotes"` and `--` become
curly quotes and a dash only in `markdown`. See the
[tracking issue](https://github.com/nbbaier/transfusion/issues/91) for
what each format reads.

The reader is a port of Pandoc's, not a layer on CommonMark. The two
grammars differ. For example, `a_b_c` has no emphasis here, and
`*a **b** c*` nests where `*a**b*` does not.

## What is read today

| Syntax | Notes |
| --- | --- |
| Paragraphs | A blank line ends one. A line ending inside one is a soft break |
| Line breaks | Two spaces or a backslash at the end of a line |
| Headings | `# ATX` with optional closing marks, and text underlined with `=` or `-`. A heading needs no blank line after it, but does need one before it. Any number of `#` gives that level |
| Heading identifiers | From the text, as Pandoc builds them: lower case, punctuation other than `_`, `-` and `.` removed, spaces to hyphens, everything before the first letter dropped. An empty result is `section`. A repeat gets `-1`, `-2` and so on |
| Heading attributes | `{#id .class key=value}` at the end of a heading. `{-}` is the class `unnumbered` |
| Emphasis | `*one*` or `_one_`, `**two**` or `__two__`, and three for both. An underscore inside a word is plain |
| Code spans | Between backtick runs of equal length. May cross a line. Attributes may follow: `` `code`{.haskell} `` |
| Escapes | A backslash before any character that is not a letter or a digit. A backslash and a space is a non-breaking space |
| Character references | `&name;`, `&#123;` and `&#x7b;`. An invalid number is U+FFFD |
| Horizontal rules | Three or more of `*`, `-` or `_` on a line, with spaces anywhere |
| Links | `[text](address "title")`. The address may be in `<angle brackets>`, and may hold spaces and balanced parentheses. The title may be in double quotes, single quotes or, in a definition, parentheses. Attributes may follow: `[text](address){.class}` |
| Images | `![description](address "title")`, with the same forms as a link |
| Reference links | `[text][key]`, `[key][]` and `[key]`, with `[key]: address "title" {attributes}` anywhere in the document. A key ignores case and the amount of white space. A later definition of the same key wins. An undefined reference stays as written |
| Links to headings | `[Heading text]` links to the heading with that text, unless a definition has the key |
| Autolinks | `<https://example.com>` and `<name@example.com>`, for the schemes Pandoc knows. They get the class `uri` or `email` |
| Figures | A paragraph that holds only an image with a description becomes a figure with that description as its caption. The image's identifier moves to the figure |
| Spans | `[text]{#id .class key=value}`. The classes `smallcaps`, `ul` and `underline` become small caps and underline elements |
| Strikeout | `~~text~~` |
| Superscript and subscript | `^text^` and `~text~`, without spaces. Escape a space to keep it: `~a\ b~` |
| Bullet lists | `-`, `*` or `+`, which may be mixed in one list. A blank line before the list is needed. An item's further lines are indented by the width of its marker, or just go on with its paragraph |
| Ordered lists | `1.`, `a.`, `A.`, `i.`, `I.` and `#.`, with a period, one parenthesis or two. The first marker gives the start number, the style and the delimiter. A change of style or delimiter starts a new list. A capital letter and a period need two spaces after them, so that an initial is not a marker |
| Tight and loose lists | A list with a blank line between items or a second paragraph in an item has paragraphs in every item |
| Check boxes | `- [ ]` and `- [x]` become ☐ and ☒ |
| Block quotes | Lines that start with `>`. A line without the mark goes on with the quoted paragraph. A blank line before the quote is needed |
| Indented code | Lines indented by four spaces or a tab, after a blank line |
| Fenced code | Between lines of three or more backticks or tildes. The closing line must be at least as long. The opening line may name a language, give `{#id .class key=value}`, or both. A backtick fence ends a paragraph without a blank line. A fence that is never closed is not code |
| Raw content | `{=format}` on a fenced block or after inline code passes the text through as raw content in that format |
| Math | `$…$` in a line and `$$…$$` for display. The opening `$` has no space after it, the closing one no space before it and no digit after it, so `$5 and $10` is text. Braces hide a `$`, and `\$` is not a delimiter. Math does not cross a blank line |
| Raw TeX | A command such as `\foo[option]{argument}` in a paragraph, and `\begin{name} … \end{name}` or a command alone as a block, pass through as raw TeX. ConTeXt's `\startname … \stopname` does too. Nothing inside is read as Markdown |
| TeX macros | `\newcommand`, `\renewcommand`, `\providecommand`, `\def`, `\let`, `\DeclareMathOperator`, `\DeclareRobustCommand` and `\newenvironment` define macros. They are expanded in math and in raw TeX from there on. The definition stays in the output as raw TeX. A macro that expands to itself without end is an error, with exit code 91 as in Pandoc |
| Definition lists | A term on a line of its own, then one or more definitions that each start with `:` or `~`. A blank line between the term and its definition makes the definitions paragraphs. A definition holds blocks, indented like those of a list item |
| Example lists | `(@)`, `(@label)` and `@.` number examples through the whole document. `@label` in text stands for the number of the example with that label, before or after it |
| Line blocks | Lines that start with `| ` keep their line division and the spaces they start with. A line that starts with a space goes on with the line before it |
| Footnotes | `[^label]` refers to a note whose text is defined anywhere as `[^label]: text`. The text may go on in blocks indented by four spaces. `^[text]` is a note written where it stands. A reference with no definition stays as text |
| Citations | `[@key]`, `[see @key, p. 3; -@other]`, `@key` and `@key [p. 3]` become `Cite` elements with their prefix, suffix, mode and note number. `@{a key}` takes any key without spaces. Nothing is looked up or formatted: that is planned for v0.10 |
| Pipe tables | Rows of cells parted by `\|`, with a line of dashes under the first row. Colons in that line align a column: `:--` left, `--:` right, `:-:` centre. The outer pipes may be left out where there are two columns or more. A first row of empty cells gives a table without a header. A `\|` in code, in math, in a tag or after a backslash parts no cells. Where a line of the table is longer than `--columns` (72 unless set), the columns get relative widths in the proportions of the line of dashes |
| Simple tables | A line of dashes in groups sets the columns, with the header on the line above it and one line for each row. Where the header text stands over its dashes aligns the column: flush left, flush right, in the middle, or flush with both ends for the default. Without a header, the table starts with the line of dashes, ends with one, and takes the alignments from its first row. Wide characters take two columns |
| Multiline tables | As a simple table, but between two lines of dashes, with rows parted by blank lines, so that a header or a cell can take several lines. The columns get relative widths from the groups of dashes, as shares of `--columns` (72 unless set) or of the table's own width when that is more |
| Grid tables | Tables drawn with `+`, `-` and `\|`. A cell holds any blocks, also another table, and may span rows and columns. A border of `=` ends the header, and two of them, the second as the last line, set off a footer. Colons in the `=` border, or in the first line where there is none, align the columns. The columns get relative widths from the borders, as shares of `--columns` (72 unless set) or of the table's own width when that is more. Where every cell holds one paragraph at most, the cells hold plain text |
| Table captions | A paragraph that starts with `Table:` or `:`, before or after the table. Attributes in braces at its end, such as `{#id .class}`, go to the table |
| Metadata | A block of YAML between a line of `---` and a line of `---` or `...`, anywhere in the document. A blank line after the opening `---` makes it a rule instead. Blood's `yaml` package reads the YAML. Text on one line becomes `MetaInlines`, text that ends with a line ending (a `\|` or `>` block) becomes `MetaBlocks`, and both are read as Markdown. `true` and `false` are booleans, lists and mappings keep their shape, a number is written out as text, and an empty value or `null` is an empty string. A field whose name ends with `_` is left out. Where two blocks set a field, the later one wins |
| Title block | Up to three lines that start with `%` at the very start of the document: the title, the authors and the date. A line that starts with a space continues the one before. Authors are parted by `;` or by a line ending |
| Raw HTML | A tag in a paragraph is raw HTML. A block that starts with the tag of a block element has its tags as raw HTML and its content read as Markdown. The content of `<pre>`, `<script>`, `<style>` and `<textarea>` is kept as it is. Comments are raw HTML |
| Divisions | `<div>` with Markdown in it, up to `</div>`, with its `id`, `class` and other attributes. A fenced division between lines of three or more colons, with a class name or attributes in braces after the opening colons |
| HTML spans | `<span>` with inlines in it, up to `</span>`, with its attributes. The classes `smallcaps`, `ul` and `underline` become small caps and underline |
| Smart punctuation | Straight quotes become quotations, `--` an en dash, `---` an em dash and `...` an ellipsis. A quote that opens nothing is an apostrophe or a closing mark. A space after an abbreviation such as `Mr.` or `e.g.` becomes a non-breaking space |

## Extensions

Every extension that is on in Pandoc's `markdown` by default is on here,
and each can be switched off by name, as in Pandoc:

```sh
printf '"Quoted" -- and ~~struck~~\n' | ./transfusion -f markdown-smart-strikeout -t html
```

`+name` switches one back on, and wins over `-name` wherever the two
stand, as in Pandoc. In Blood, name the extensions to read without in
`MarkdownOptions.disabled` and call `transfusion.read_markdown_with`.
`transfusion.markdown_extensions()` gives the names.

| Extension | What it reads |
| --- | --- |
| `all_symbols_escapable` | A backslash escapes any character that is not a letter or a digit. Without it, only ``\`*_{}[]()>#+-.!`` |
| `auto_identifiers` | Headings get an identifier from their text |
| `backtick_code_blocks` | Code fenced with backticks, which also ends a paragraph |
| `blank_before_blockquote` | A quotation needs a blank line before it |
| `blank_before_header` | A `#` heading needs a blank line before it |
| `bracketed_spans` | `[text]{.class}` |
| `citations` | `[@key]` and `@key` |
| `definition_lists` | Terms with definitions that start with `:` or `~` |
| `escaped_line_breaks` | A backslash at the end of a line is a line break |
| `example_lists` | `(@)` lists and `@label` references |
| `fancy_lists` | Ordered lists with letters, roman numerals, `#` and parentheses. Without it, only `1.` and `#.` |
| `fenced_code_attributes` | `{#id .class}` on a fenced code block |
| `fenced_code_blocks` | Code fenced with tildes |
| `fenced_divs` | Divisions between lines of colons |
| `footnotes` | `[^label]` and its definition |
| `grid_tables` | Tables drawn with `+`, `-` and `\|` |
| `header_attributes` | `{#id .class}` at the end of a heading |
| `implicit_figures` | A paragraph that is one image becomes a figure |
| `implicit_header_references` | `[Heading text]` links to that heading |
| `inline_code_attributes` | `{.class}` after inline code |
| `inline_notes` | `^[note text]` |
| `intraword_underscores` | An underscore inside a word is plain |
| `latex_macros` | TeX macro definitions are applied to math and raw TeX |
| `line_blocks` | Lines that start with `\| ` |
| `link_attributes` | `{.class}` after a link, an image or a link definition |
| `markdown_in_html_blocks` | Markdown is read between the tags of an HTML block |
| `multiline_tables` | Tables whose rows take several lines |
| `native_divs` | `<div>` becomes a division |
| `native_spans` | `<span>` becomes a span |
| `pandoc_title_block` | `%` lines at the start give title, authors and date |
| `pipe_tables` | Tables with `\|` between the cells |
| `raw_attribute` | `{=format}` marks code as raw content |
| `raw_html` | HTML tags pass through as raw HTML |
| `raw_tex` | TeX commands and environments pass through as raw TeX |
| `shortcut_reference_links` | `[key]` alone is a reference link |
| `simple_tables` | Tables with a line of dashes under the header |
| `smart` | Quotes, dashes, ellipses and the space after an abbreviation |
| `space_in_atx_header` | A space must follow the `#` of a heading |
| `startnum` | An ordered list starts at its first number |
| `strikeout` | `~~text~~` |
| `subscript` | `~text~` |
| `superscript` | `^text^` |
| `table_attributes` | `{#id .class}` at the end of a table caption |
| `table_captions` | `Table:` or `:` before or after a table |
| `task_lists` | `- [ ]` and `- [x]` become check boxes |
| `tex_math_dollars` | Math between dollar signs |
| `yaml_metadata_block` | YAML metadata between `---` lines |

The extensions that Pandoc leaves off by default cannot be switched on
yet. Asking for one fails with exit code 23: `abbreviations`, `alerts`, `angle_brackets_escapable`, `ascii_identifiers`, `autolink_bare_uris`, `east_asian_line_breaks`, `emoji`, `four_space_rule`, `gfm_auto_identifiers`, `gutenberg`, `hard_line_breaks`, `ignore_line_breaks`, `lists_without_preceding_blankline`, `literate_haskell`, `mark`, `markdown_attribute`, `mmd_header_identifiers`, `mmd_link_attributes`, `mmd_title_block`, `old_dashes`, `rebase_relative_paths`, `short_subsuperscripts`, `spaced_reference_links`, `tex_math_double_backslash`, `tex_math_single_backslash`, `wikilinks_title_after_pipe`, `wikilinks_title_before_pipe`.

A name that Pandoc does not have for the format fails with exit code 23
and Pandoc's message. `./transfusion --list-extensions` prints the list
as Pandoc does, with a note on each extension that cannot be switched.

`gfm`, `commonmark` and `html` take a switch only when it states the
format's default, such as `gfm-smart`. Any other switch on them fails
with exit code 23. Pandoc's other Markdown formats, `markdown_strict`,
`markdown_mmd`, `markdown_phpextra` and `markdown_github`, are not read.

## Differences from Pandoc

All differences are also listed in [Testing Pandoc compatibility](compatibility.md#differences-from-pandoc).

- Tabs are expanded to four-column stops before parsing, as the `pandoc`
  command does. Pandoc's library function leaves that to its caller.
- More than 200 levels of emphasis, quotations, strikeout, bracketed
  text, lists and block quotes nested inside each other are read as text.
  Pandoc has no limit.
- Pandoc reads some text more than once, such as the text of an undefined
  reference, and on a few contrived inputs the work doubles with each
  level of nesting. Transfusion stops reading text again after a fixed
  amount of such work, about 64 times the size of the document, and reads
  the remaining brackets as plain text. Ordinary documents stay far below
  the limit.
- A grid table whose borders mark out far more places than its text has
  characters, as a damaged one can, is read as text. Pandoc runs out of
  memory on such a table.

- Pandoc finds where raw TeX ends with its whole LaTeX reader, which
  knows the arguments of about 500 commands. Transfusion has those
  commands in a table made from Pandoc's answers, and a command that is
  not in it takes its options and the groups right after it, as in
  Pandoc. About 40 commands with arguments of their own kind end in a
  different place: `\edef`, `\xdef`, `\expandafter`, `\xspace`,
  `\documentclass`, `\rule`, `\si`, `\unit`,
  `\iftoggle`, `\ifstrequal`, the `xparse` commands such as
  `\NewDocumentEnvironment` and `\IfBooleanTF`, and `\fpeval` and its
  relatives. So does a command that takes one argument, such as
  `\textbf` or `\b`, right before a line break `\\`, an accent, `\(` or
  `\[`.
- Pandoc reads what is inside the arguments of the commands it knows,
  and inside environments such as `figure`, `center` and `quote`. A
  macro parameter such as `#1` there, outside a definition, a blank
  line, or a brace without its partner, makes the whole command plain text:
  `\parbox{1em}{#1}` and `\emph{#1}` are text in Pandoc. Transfusion
  reads nothing inside, so they are raw TeX. A definition command with
  a symbol in place of a name, such as `\newcommand_{}`, is raw TeX in
  Pandoc and text here.
- Of TeX's ways to define a macro, those in the table above are read.
  `\edef`, `\newif`, `\NewDocumentCommand` and macros that TeX itself
  gives a meaning, such as `\iftrue`, `\ifstrequal` and `\xspace`, are
  not. Pandoc works out `\ifstrequal{a}{a}{yes}{no}` to `yes`, and adds
  or drops the space that `\xspace` stands for. Transfusion leaves both
  as they are written.
- A macro definition inside a group or an environment holds to the end of
  the outermost one, where Pandoc ends it with the innermost. Pandoc does
  not read a definition at all inside the arguments of a command it does
  not know, or inside a math environment such as `equation`. Transfusion
  reads it there like any other.
- A macro whose text names a parameter it does not have, such as
  `\newcommand{\a}{x#1y}`, is left as it was written where it is used.
  Pandoc writes the text up to that parameter and drops the rest of the
  math or raw TeX it stands in.
- One use of a macro that takes more than 200,000 steps to expand is left
  as it was written. Pandoc expands it however long it is, and runs out
  of memory on a loop that grows as it goes round, such as
  `\newcommand{\a}{x\a}` used in raw TeX.
- More than 200 commands inside each other without braces, such as
  `\emph\emph\emph…`, are read as text.
- When Pandoc gives up on a stretch of text, such as `~~` that is never
  closed, it forgets the macros defined in it and reads it again.
  Transfusion keeps them, but not for the text before the definition, and
  keeps only the last definition a macro had before. A macro defined
  three times in such a stretch can so expand differently.

- What is a tag follows the TagSoup library, as in Pandoc, with its odd
  cases. A tag that ends with `/>` and has a `>` in an attribute value
  ends at that `>`. A block element whose opening tag has an attribute
  name that does not start with a letter, such as `@click`, is raw HTML
  as a whole and no Markdown is read in it.
- Notes in the text, citations in brackets and the text of a note nest
  200 deep. A deeper one is text.
- Pandoc warns about a note that is defined twice or never used.
  Transfusion does not.
- YAML that cannot be read ends the run with exit code 64, as in Pandoc,
  but the message is worded differently. For a quote or a bracket that
  is not closed, it names the line where the block ends. Pandoc names
  the line where the quote or bracket opens.
- A tag with `[` or `{` right after it, such as `!t[a, b]`, is an error
  in Pandoc. Blood's `yaml` package takes the bracket as part of the
  tag, so the block is read or is taken for something other than
  metadata.
- YAML nests 128 deep, or 200 deep through aliases, and a block whose
  aliases repeat a value very many times is not expanded. Each of these
  ends the run with exit code 64. Pandoc reads them.
- Where `<![CDATA[` comes right after the opening tag of a block
  element and more text follows its end on the line, Pandoc puts part
  of the text inside it into the raw HTML, escaped. Transfusion leaves
  that text out.
- Pandoc stops with an error on some grid tables that are not drawn
  right, such as one with a border of `=` that lacks its last `+` and
  is the longest line. Transfusion reads these as a table or as text.
- A grid table whose borders take very long to follow is read as text.
- `<div>`, `<span>`, fenced divisions and HTML blocks nest 200 deep. A
  deeper one is raw HTML or text.
- Pandoc warns about a division that is not closed. Transfusion does not.
- After a `<div>` that is never closed in the cell of a table with an
  empty caption line before it, the note number that a citation carries
  can be one higher than in Pandoc.

## Test against Pandoc

The [corpus](../tests/fixtures/markdown) holds a Markdown file for each
kind of syntax and the JSON that Pandoc 3.15 builds from it, so the
[tests](../tests/test_pandoc_markdown.py) run without Pandoc. One more
[document](../tests/fixtures/markdown-switches/switches.md) uses every
extension, and is stored as Pandoc reads it with each one switched off.
Rebuild them with:

```sh
python3 -B tests/markdown_fixtures.py
```

### Pandoc's own tests

[A second corpus](../tests/fixtures/pandoc-markdown) is taken from
Pandoc 3.15's test suite: its eight Markdown test documents, and the 722
cases with Markdown input from its command tests, each with the JSON
Pandoc reads from it. The [tests](../tests/test_pandoc_corpus.py) need no
Pandoc. All eight documents and 717 cases give Pandoc's tree. The other
five are listed above: two use `\ifstrequal`, one `\xspace`, and two a
macro parameter outside a definition. Another 25 cases are left out,
because they switch on an extension that Pandoc has off by default.
The repository's own Markdown documents are compared with Pandoc too.
Rebuild the corpus from a copy of Pandoc's source with:

```sh
python3 -B tools/pandoc_markdown_corpus.py PATH_TO_PANDOC
```

### Damaged input

`tools/fuzz_markdown.py` builds documents from pieces of both corpora,
then moves, doubles, drops and replaces lines and characters. The reader
must answer each one in time with a document or with an error it reports
on purpose. A run of 200,000 found no crash and no input that took long.
With `--compare` it also counts the results that differ from Pandoc.
About 1 in 200 did, each one of the raw TeX and macro differences above.

```sh
python3 -B tools/fuzz_markdown.py --count 50000 --seed 2
```
