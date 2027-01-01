# html5

An HTML tokenizer for Blood that follows the
[WHATWG tokenization rules](https://html.spec.whatwg.org/multipage/parsing.html#tokenization).
It is pure Blood with no dependencies and no I/O. It knows nothing about
Transfusion's document model, so it can be offered to Blood on its own.

```blood
for token in html5.tokenize("<p class=a>T&amp;J</p>") {
    match token {
        .StartTag { name, attrs, .. } => ...,
        .Text { text } => ...,
        _ => (),
    }
}
```

## Tokens

`tokenize(source)` returns every token and ends with `Eof`.

| Token | Fields |
| --- | --- |
| `Doctype` | `name`, `public_id` and `system_id`, each `.None` when missing, and `force_quirks` |
| `StartTag` | `name`, `attrs` in source order, `self_closing` |
| `EndTag` | `name` |
| `Comment` | `text` |
| `ProcessingInstruction` | `target`, `data` |
| `Text` | `text` |
| `Eof` | |

Tag and attribute names are ASCII lowercase. A repeated attribute keeps its
first value. An end tag keeps neither attributes nor the self-closing
flag. Adjacent character tokens arrive as one `Text`, with character
references decoded where the standard decodes them.

## Text modes

The standard's tree builder tells the tokenizer how to read the content of
some elements. `tokenize` does this itself. To drive the tokenizer from a
tree builder, pull tokens and switch modes:

```blood
let tokenizer = html5.Tokenizer.new(source)
let token = tokenizer.next()
if token is .StartTag { name, .. } {
    tokenizer.switch_to(html5.text_mode_after(name), name)
}
```

| Mode | Standard state | Elements |
| --- | --- | --- |
| `Data` | Data | Everything else |
| `Rcdata` | RCDATA | `title`, `textarea` |
| `Rawtext` | RAWTEXT | `style`, `xmp`, `iframe`, `noembed`, `noframes` |
| `ScriptData` | Script data, with its escaped states | `script` |
| `Plaintext` | PLAINTEXT | `plaintext` |
| `Cdata` | CDATA section | Foreign content only |

Every tag returns the tokenizer to `Data`. `<![CDATA[` starts a section
only when `allow_cdata` is set, which a tree builder does inside SVG and
MathML. Otherwise it starts a comment, as the standard says.

## Input

- `source` is bytes. Invalid UTF-8 becomes U+FFFD before tokenizing.
- A carriage return, alone or before a line feed, becomes a line feed.
- NUL stays in `Data` text, where the tree builder decides. Everywhere else
  it becomes U+FFFD.
- The tokenizer reads each byte a bounded number of times and does not
  recurse. No input makes it fail, trap or loop. Input that ends inside a
  tag or a processing instruction drops that token, as the standard says.

## Not included

- **Parse errors are not reported.** The tokenizer recovers from each one
  as the standard specifies.
- **Unpaired surrogates.** A Blood string is UTF-8 and cannot hold one.
- **Encoding detection.** Decode other encodings before calling.

## Character references

`decode_references(text, in_attribute)` decodes named and numeric
references. [entities.blood](entities.blood) holds the 2,231 names of the
[WHATWG list](https://html.spec.whatwg.org/entities.json). Rebuild it with:

```sh
python3 tools/html5_entities.py path/to/entities.json
```

Blood's `html` package has had the same decoder since Blood 0.0.23. This
repository pins Blood 0.0.22, and `html` does not pass `blood check` there.
When the pin moves, replace the body of `decode_references` with
`html.decode_entities_in` and delete `entities.blood`.

## Tests

```sh
blood test html5
```

The tests run every [html5lib tokenizer test](tests/html5lib/README.md)
from each of its initial states, 6,820 tests in all. A test that does not
pass is listed with its reason in
[tokenizer-not-passing.tsv](tests/html5lib/tokenizer-not-passing.tsv). The
run fails when an unlisted test fails or a listed test passes. Other tests
truncate a document at every byte and feed random bytes in every mode.
