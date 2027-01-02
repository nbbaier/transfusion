# Pandoc Markdown support

`-f markdown` reads Pandoc's own Markdown and emits the tree that Pandoc
3.15's `markdown` reader builds, without running Pandoc.

```sh
printf '# Menu {#menu .short}\n\nA *café* with snake_case.\n' | ./transfusion -f markdown -t html
```

In Blood, call `transfusion.read_markdown(source)`.

**The reader is being built in slices and reads only part of the grammar
so far.** Syntax from a later slice is read as plain text. A Markdown file
without `-f` is therefore still read as [`gfm`](gfm.md). It will be read
as `markdown`, as in Pandoc, once the reader is complete. See the
[tracking issue](https://github.com/nbbaier/transfusion/issues/91).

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
| Code spans | Between backtick runs of equal length. May cross a line |
| Escapes | A backslash before any character that is not a letter or a digit. A backslash and a space is a non-breaking space |
| Character references | `&name;`, `&#123;` and `&#x7b;`. An invalid number is U+FFFD |
| Horizontal rules | Three or more of `*`, `-` or `_` on a line, with spaces anywhere |

Pandoc's extensions for these are `auto_identifiers`, `header_attributes`,
`blank_before_header`, `space_in_atx_header`, `intraword_underscores`,
`all_symbols_escapable` and `escaped_line_breaks`. They cannot be switched
off yet.

## What is not read yet

Lists, block quotes, code blocks, links and images, footnotes, citations,
math, raw HTML and TeX, divisions and spans, metadata, tables, and smart
punctuation. Each has an issue in the
[v0.7 milestone](https://github.com/nbbaier/transfusion/milestone/7).

## Differences from Pandoc

All differences are also listed in [Testing Pandoc compatibility](compatibility.md#differences-from-pandoc).

- Tabs are expanded to four-column stops before parsing, as the `pandoc`
  command does. Pandoc's library function leaves that to its caller.
- More than 200 emphasis marks nested inside each other are read as text.
  Pandoc has no limit.

## Test against Pandoc

The [corpus](../tests/fixtures/markdown) holds a Markdown file for each
kind of syntax and the JSON that Pandoc 3.15 builds from it, so the
[tests](../tests/test_pandoc_markdown.py) run without Pandoc. While the
reader is incomplete, the references are made with the extensions that are
not read yet switched off in Pandoc. Rebuild them with:

```sh
python3 -B tests/markdown_fixtures.py
```
