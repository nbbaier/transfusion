# GitHub Flavored Markdown support

`-f gfm` reads everything [`-f commonmark`](commonmark.md) reads, plus the
GitHub extensions below. It emits the tree that Pandoc 3.15's `gfm` reader
builds, without running Pandoc. Blood's `md` package parses the syntax in
its GFM dialect.

```sh
printf '| Task | Done |\n|:--|:-:|\n| ~~Tea~~ | yes |\n' | ./transfusion -f gfm -t html
```

In Blood, call `transfusion.read_gfm(source)`. It fails with
`BadMetadata` when a [metadata block](#yaml-metadata) holds YAML that
cannot be read.

## Extensions

| Syntax | Notes |
| --- | --- |
| Pipe tables | Column alignment, inline formatting in cells and escaped pipes. Short rows are padded and long rows cut to the header's width |
| Strikethrough | `~~text~~` and `~text~` |
| Task lists | `- [ ]` and `- [x]` in bullet lists, at any depth |
| Extended autolinks | `www.` addresses, `http`, `https` and `ftp` URLs, and email addresses |
| Footnotes | `[^label]` refers to a note that is defined as `[^label]: text`. See [Footnotes](#footnotes) |
| YAML metadata | A block of YAML at the start of the document. See [YAML metadata](#yaml-metadata) |
| Heading identifiers | GitHub's rules: lower case, spaces to hyphens, punctuation removed. A repeated identifier gets `-1`, `-2` and so on |

Tested nesting includes tables in list items and quotations, and task
lists in quotations and inside other task lists.

Pandoc has no task list node. A task item starts with `☐` or `☒` and a
space, and the [HTML writer](compatibility.md#output-rules-and-differences)
turns that into a checkbox. Two more rules follow Pandoc.

- A bullet list ends where task items meet plain items, so one source
  list can become several.
- Ordered lists have no tasks. `1. [x] done` keeps `[x]` as text.

## Footnotes

```markdown
GitHub reads notes[^1] too.

[^1]: The text of the note.

    A second paragraph, indented four columns.
```

The `md` package has no footnotes, so this reader finds them itself and
follows Pandoc's `gfm` reader.

- A definition starts with `[^label]:`, indented at most three columns.
  It may follow a line of a paragraph directly. Lines indented four
  columns or more belong to it, so a note can hold several paragraphs,
  lists, code blocks and tables. A line that is not indented goes on
  with the paragraph before it.
- A definition can stand in a quotation, in a list item or in another
  definition. Where it stands does not matter: a note can be referred
  to from anywhere.
- Labels are compared without regard to case or to the amount of white
  space. The first definition of a label wins.
- A reference with no definition stays as text. A definition that
  nothing refers to is left out.
- A reference is read before links, so `[^1](url)` is a note followed
  by `(url)`. It is not read in code, in raw HTML or in the address of
  an autolink, and `\[^1]` is text.
- A note cannot hold itself. In a note, a reference to the note itself
  stays as text and a reference to another note is left empty, as in
  Pandoc.
- A heading in a note gets no identifier.

`-f commonmark` has no footnotes. There `[^1]` is a link label like any
other.

## YAML metadata

```markdown
---
title: "A *short* title"
tags: [tea, coffee]
---

The text starts here.
```

A block of YAML at the very start of the document sets the metadata, as
in Pandoc's `gfm`. It starts with a line of `---` and ends with a line
of `---` or `...`. Nothing may come before it, not even a blank line,
and a blank line right after the opening `---` makes it a rule instead.
A block later in the document is not metadata, which differs from
[`-f markdown`](markdown.md).

The values become what they become in `-f markdown`: text on one line
is `MetaInlines`, text that ends with a line ending (a `|` or `>` block)
is `MetaBlocks`, `true` and `false` are booleans, lists and mappings
keep their shape, a number is written out as text, and an empty value or
`null` is an empty string. A field whose name ends with `_` is left out.

The text of a value is read as GFM, each value on its own. A footnote or
a link label defined in the text below is not known in a value.

A block that holds something other than a mapping, such as a list or a
plain line of text, is no metadata and is read as Markdown. YAML that
cannot be read ends the run with exit code 64.

`-f commonmark` reads no metadata.

## Limitations

- Math, attributes and other Pandoc Markdown syntax are not read. The
  `md` package does not parse them yet.
- Emoji in a heading are dropped from its identifier. Pandoc writes their
  GitHub names, so `# Tea ☕` gets `tea-` here and `tea-coffee` in Pandoc.
- The [CommonMark limitations](commonmark.md#limitations) apply, including
  the missing Unicode normalization. It also affects identifiers.
- **Use trusted input.** GitHub's renderer escapes `<script>`, `<title>`
  and seven other tags. Pandoc's `gfm` reader does not, and neither does
  this one. Raw HTML, `javascript:` and other targets are kept.

## Differences from Pandoc

All differences are also listed in [Testing Pandoc compatibility](compatibility.md#differences-from-pandoc).

In these cases the parser follows the [GFM specification](https://github.github.com/gfm/)
and Pandoc 3.15 does not. The [CommonMark differences](commonmark.md#differences-from-pandoc)
apply too.

- A table can interrupt a paragraph. Pandoc needs a blank line before it.
- A line directly after a table becomes another row. Pandoc starts a
  paragraph.
- `~text~` with one tilde is struck out. Pandoc needs two, and reads
  `~~~text~~~` as struck text between literal tildes where this reader
  keeps all six.
- `- [ ]` with nothing after the box is an ordinary item holding `[ ]`.
  Pandoc reads an empty task.
- `mailto:` and `xmpp:` addresses link as a whole. Pandoc links only the
  address after `mailto:` and always points it at `mailto:`.
- An extended autolink keeps an unbalanced `)` inside its query, as in
  `www.example.com/search?q=(a))+b`. Pandoc ends the link before it.
- A URL or an email address after a literal `<` is an extended autolink,
  as in `<http://example.com/a b>`. Pandoc keeps the text. Here the parser
  follows GitHub's own parser, not the specification.
- Email addresses are found after emphasis, escapes and character
  references are read. `_a@b.de_` is an emphasized link, `a\_b@c.de` links
  whole, and `a&#64;b.de` is a link. Pandoc looks at the source text, so it
  links none of the first, `b@c.de` in the second and none of the third.

In [YAML metadata](#yaml-metadata), the message for YAML that cannot be
read is worded differently, and the other
[differences in YAML](markdown.md#differences-from-pandoc) of
`-f markdown` apply: a tag directly followed by a bracket, and limits on
nesting and on aliases.

Four more differences concern [footnotes](#footnotes). The differences
above and the CommonMark ones also apply to the text of a note.

- A tab between the colon of a definition and raw HTML is written as
  spaces. Pandoc keeps the tab.
- When a note and the text outside it define the same link label, the
  note's definition is used. Pandoc uses the one that comes first.
- When a note ends inside a code block or an HTML block that has no
  end, a link label defined in a note is not known outside it, and a
  label defined outside is not known in a note.
- A reference inside a bare URL, as in `http://example.com/[^1]`, is part
  of the link. Pandoc ends the URL and reads the note.

## Test against Pandoc

The [specification test](../tests/test_spec.py) reads all 672 examples of
GFM 0.29. Eight differ from Pandoc: four for the
[unclosed blocks](commonmark.md#differences-from-pandoc), one for the
table row rule above, and three for the two autolink rules.

The [fixture tests](../tests/test_markdown.py) treat the [fixtures](../tests/fixtures/gfm)
like the CommonMark ones. Regenerate the stored output with the
[CommonMark commands](commonmark.md#test-against-pandoc), using
`tests/fixtures/gfm/*.md` and `-f gfm`.

Footnotes have a fixture of their own and 148 short
[cases](../tests/fixtures/gfm/footnote-cases.json), each stored with the
blocks that Pandoc reads. They cover definitions in quotations, list
items and other definitions, lines that go on with a note, references
in code, links and tables, and notes in notes. To add a case, add its
source to the file and run `python3 -B tests/footnote_fixtures.py`.

Metadata has a fixture too and 67 short
[cases](../tests/fixtures/gfm/metadata-cases.json), stored with the
metadata and blocks that Pandoc reads, or with its exit code where it
refuses the YAML. Rebuild them with
`python3 -B tests/metadata_fixtures.py`.
