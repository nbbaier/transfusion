# GitHub Flavored Markdown support

`-f gfm` reads everything [`-f commonmark`](commonmark.md) reads, plus the
GitHub extensions below. It emits the tree that Pandoc 3.15's `gfm` reader
builds, without running Pandoc. Blood's `md` package parses the syntax in
its GFM dialect.

```sh
printf '| Task | Done |\n|:--|:-:|\n| ~~Tea~~ | yes |\n' | ./transfusion -f gfm -t html
```

In Blood, call `transfusion.read_gfm(source)`.

## Extensions

| Syntax | Notes |
| --- | --- |
| Pipe tables | Column alignment, inline formatting in cells and escaped pipes. Short rows are padded and long rows cut to the header's width |
| Strikethrough | `~~text~~` and `~text~` |
| Task lists | `- [ ]` and `- [x]` in bullet lists, at any depth |
| Extended autolinks | `www.` addresses, `http`, `https` and `ftp` URLs, and email addresses |
| Heading identifiers | GitHub's rules: lower case, spaces to hyphens, punctuation removed. A repeated identifier gets `-1`, `-2` and so on |

Tested nesting includes tables in list items and quotations, and task
lists in quotations and inside other task lists.

Pandoc has no task list node. A task item starts with `☐` or `☒` and a
space, and the [HTML writer](compatibility.md#output-rules-and-differences)
turns that into a checkbox. Two more rules follow Pandoc.

- A bullet list ends where task items meet plain items, so one source
  list can become several.
- Ordered lists have no tasks. `1. [x] done` keeps `[x]` as text.

## Limitations

- Footnotes, math, attributes and other Pandoc Markdown syntax are not
  read. The `md` package does not parse them yet.
- YAML front matter is not read as metadata. Its `---` lines become a
  thematic break and a setext heading. Remove it before converting.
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

## Test against Pandoc

The [specification test](../tests/test_spec.py) reads all 672 examples of
GFM 0.29. Seven differ from Pandoc: one for front matter, four for the
[unclosed blocks](commonmark.md#differences-from-pandoc) and one each for
the table row and autolink rules above.

The [fixture tests](../tests/test_markdown.py) treat the [fixtures](../tests/fixtures/gfm)
like the CommonMark ones. Regenerate the stored output with the
[CommonMark commands](commonmark.md#test-against-pandoc), using
`tests/fixtures/gfm/*.md` and `-f gfm`.
