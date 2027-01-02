# Pandoc's Markdown tests

These files come from the `test` folder of
[Pandoc](https://github.com/jgm/pandoc) 3.15, and are built here by
[`tools/pandoc_markdown_corpus.py`](../../../tools/pandoc_markdown_corpus.py).

Copyright (C) 2006-2025 John MacFarlane. Released under the GNU General
Public License, version 2 or later, the license Transfusion uses. See
[THIRD-PARTY-NOTICES.md](../../../THIRD-PARTY-NOTICES.md).

| File | What it is |
| --- | --- |
| `testsuite.txt`, `markdown-reader-more.txt`, `markdown-citations.txt`, `tables.markdown`, `writer.markdown`, `lhs-test.markdown` | Pandoc's test documents, unchanged |
| `pipe-tables.txt`, `tables.txt` | The same, read with `--columns=80` as Pandoc's tests do |
| `NAME.json` | What `pandoc -f markdown -t json` gives for `NAME` |
| `commands.json` | The cases from `test/command/*.md` whose input is Markdown |

`commands.json` holds three lists. `documents` names the files above and
their line width. `cases` has one entry for each case: the test file and
the number of the case in it, the input format with its switches, the
line width if the test sets one, the input, and the JSON from
`pandoc -f FORMAT -t json`. Other options of the test's command line are
left out, because they do not change what the reader does here.
`left_out` names the 25 cases that switch on an extension Transfusion
does not have yet.

`lhs-test.markdown` is read as plain `markdown`. Pandoc's own test reads
it with `literate_haskell`, which Transfusion does not have.

The [tests](../../test_pandoc_corpus.py) read every input and compare
with the stored JSON.
