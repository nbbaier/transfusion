# Testing Pandoc compatibility

The initial reference is Pandoc 3.15, which emits `pandoc-api-version`
`[1,24]`. Record both versions with fixtures. The executable version and
the document schema version are separate.

## Filter limits

The CLI accepts API `[1,24]`. It rejects unknown tags, unexpected fields
and unpaired UTF-16 surrogate escapes. Blood 0.0.20 limits JSON nesting
to 128 arrays and objects along one path. A valid Pandoc document with
64 nested block quotes can exceed this limit. The filter exits nonzero
without emitting a partial document.

## Reproduce the first fixture

Run this with Pandoc alone to see the expected tree.

```sh
printf 'A *word*.^[A **note**.]\n' | pandoc -f markdown -t json
```

The outer paragraph contains an emphasized word and a note. The note
contains a second paragraph with strong text. A walker that visits only
the top-level paragraphs will miss the strong text.

## Test the identity filter

1. Generate a reference document with Pandoc and save its JSON.
2. Decode it into Blood values, then encode it without edits.
3. Compare parsed JSON values. Ignore object key order and whitespace
   between tokens. Preserve array order, string contents, and the API version.
4. Read the result with `pandoc -f json -t json` and compare again.
   Check the direct output first so normalization cannot hide lost data.

Extend coverage to every constructor. Include metadata with inline and
block content, Unicode, links with attributes, citations, raw content,
figures, and tables with spanning cells.

## Test a real transformation

Run the filter through [Pandoc's JSON filter interface](https://pandoc.org/filters.html).
Pass the target format as an argument, read one JSON document from stdin,
and reserve stdout for the transformed document. Compare against a fixture
where only the selected heading levels change.

For malformed input, unknown tags, and unsupported API versions, test for
a nonzero exit, a useful diagnostic on stderr, and no partial document on
stdout. Decide which additional API versions to support before accepting them.

## Test HTML fragments

Pipe Pandoc JSON into Transfusion with the explicit `--html` flag.

```sh
printf 'A *café* and **tea**.\n' | pandoc -f markdown -t json | ./transfusion --html
```

Compare to Pandoc 3.15 with `-f json -t html5 --wrap=none`.
Transfusion writes one paragraph per line without a surrounding document
shell, and does not wrap long lines. An empty document produces no bytes,
and an explicitly empty paragraph produces `<p></p>`, whereas Pandoc omits
empty paragraphs and ends its empty fragment with a newline.

The initial renderer supports paragraphs containing text, spaces, emphasis,
and strong text. Unsupported blocks and inlines, including notes, cause
the entire conversion to fail without writing partial HTML.
