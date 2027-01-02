# html5

An HTML parser for Blood that follows the
[WHATWG parsing rules](https://html.spec.whatwg.org/multipage/parsing.html):
all of [tokenization](https://html.spec.whatwg.org/multipage/parsing.html#tokenization)
and a documented subset of
[tree construction](https://html.spec.whatwg.org/multipage/parsing.html#tree-construction).
It is pure Blood with no dependencies and no I/O. It knows nothing about
Transfusion's document model, so it can be offered to Blood on its own.

```blood
let tree = html5.parse("<p class=a>T&amp;J<p>two")
for id in tree.nodes[tree.body()].children {
    let node = tree.nodes[id]    // two `p` elements
}
```

## Tree

`parse(source)` returns a `Tree`. Its `nodes` are in the order the parser
made them, and `nodes[0]` is the document. A node names its `parent` and its `children`
by index.

| `kind` | `name` | `text` |
| --- | --- | --- |
| `Document` | | |
| `Doctype` | The name. The identifiers are `Tree.public_id` and `Tree.system_id` | |
| `Element` | The tag name, in lowercase | |
| `Text` | | The text |
| `Comment` | | The comment |
| `ProcessingInstruction` | The target | The data |

An element also has `attrs`, in source order, and `ns`: `Html`, `Svg` or
`MathMl`. `implied` is true for an element the parser added for a start
tag the source leaves out, such as `tbody` around the rows of a table.
`between_head_tags` is true for an element made after a `<head>` tag of the
source and before the `</head>` or `<body>` tag that follows it, wherever
the tree puts the element. `tree.html()`, `tree.head()` and `tree.body()` always find their
element. `tree.child(id, name)`, `tree.attr(id, name)`,
`tree.is_element(id, name)` and `tree.text_content(id)` read the tree.
`tree.dump()` gives the tree in the format of the html5lib tests.
`tree.quirks` says whether the doctype, or the lack of one, selects quirks
mode.

The builder follows the standard for:

- The implied `html`, `head` and `body`, and where content before, between
  and after them goes.
- Implied end tags: `p`, `li`, `dt`, `dd`, `option`, `optgroup`, the ruby
  elements, headings, and table sections, rows and cells.
- Void elements, and the text content of `title`, `textarea`, `style`,
  `script`, `xmp`, `iframe`, `noembed`, `noframes` and `plaintext`.
- Tables: captions, column groups, and the `tbody` and `tr` a table implies.
- Stray end tags, which are ignored, and the scopes that decide it.
- `select`, which the current standard parses like other elements.
- `svg` and `math`: their elements get `ns`, a self-closing tag closes,
  CDATA sections are text, and HTML tags break out as the standard lists.
- Scripting is disabled, so `noscript` holds elements.

### What is left out

`tree.left_out` lists the rules below that the document needed. When it is
empty, the tree is the one the standard specifies.

| Left out | The standard | The builder instead |
| --- | --- | --- |
| Adoption agency algorithm | An end tag for `a`, `b`, `i` and the like, with a block open inside the element, splits the element around the block | Closes the element with everything open inside it. `<b><p>x</b>y` gives `<b><p>x</p></b>y`. Without a block inside, the result is the standard's |
| Active formatting element reconstruction | A formatting element closed by another element's end opens again for the content that follows | Leaves it closed. In `<p><b>x<p>y`, `y` is outside the `b` |
| Foster parenting | Text and elements a table cannot hold move to before the table | Keeps them inside the table, where they were written. White space is kept there by the standard too |
| Templates | The content of `template` goes to a separate fragment, read with its own stack of modes | The content becomes the children of the `template` element, read with the rules for the body |
| Foreign content names | SVG names such as `foreignObject` and `viewBox` get their case back, and `xlink:href` gets a namespace | Names stay lowercase, as the tokenizer gives them. `left_out` gets this entry for every `svg` and `math` |
| Framesets | `frameset` replaces the body | Ignores `frameset` and `frame`. The body is still implied |
| Depth limit | No limit | At most `MAX_DEPTH` (512) elements are open at once. A deeper element is added and closed at once, so its content joins its parent. The list of active formatting elements keeps its latest 1,024 entries |

Also not included:

- **Fragments.** `parse` reads a document. There is no context element.
- **Scripting.** No script runs, and `document.write` does not exist.
- **Parse errors are not reported.** The builder recovers from each one.
- **Limited-quirks mode** is not told apart from no-quirks mode. Parsing
  does not depend on it.
- **The form owner of elements**, `selectedcontent` copies and other work
  the standard gives to the DOM.

The builder does not recurse, and each token is processed a bounded number
of times. No input makes it fail, trap or loop, and nesting depth does not
use the call stack.

## Tokens

`tokenize(source)` returns every token and ends with `Eof`, for uses that
need no tree:

```blood
for token in html5.tokenize("<p class=a>T&amp;J</p>") {
    match token {
        .StartTag { name, attrs, .. } => ...,
        .Text { text } => ...,
        _ => (),
    }
}
```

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
some elements. `parse` and `tokenize` do this themselves. To drive the
tokenizer from another tree builder, pull tokens and switch modes:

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
only when `allow_cdata` is set, which `parse` does inside SVG and MathML. Otherwise it starts a comment, as the standard says.

## Input

- `source` is bytes. Invalid UTF-8 becomes U+FFFD before tokenizing.
- `parse` drops one byte-order mark at the start, as decoding a document
  does. `tokenize` keeps it.
- A carriage return, alone or before a line feed, becomes a line feed.
- NUL stays in `Data` text, where the tree builder decides: `parse` drops
  it in HTML content and makes it U+FFFD in SVG and MathML. Everywhere else
  the tokenizer makes it U+FFFD.
- The tokenizer reads each byte a bounded number of times and does not
  recurse. No input makes it fail, trap or loop. Input that ends inside a
  tag or a processing instruction drops that token, as the standard says.

## Not included in the tokenizer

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

## Offer the package to Blood

The package is written to stand alone, so that Blood can take it as a
standard package or list it as a third-party one.

- **What to offer.** The whole `html5` directory. It imports nothing
  from Transfusion, has no dependencies, and asks for no capability. Its
  tests ask for `.Fs` to read the test data.
- **What it adds to Blood.** Blood's `html` package builds and escapes
  HTML. This one parses it. The two do not overlap except for
  [character references](#character-references), where `html5` can call
  `html` once the pinned Blood has a working `html`.
- **What to say about it.** Tokenization is complete and passes the
  html5lib tokenizer tests. Tree construction is a subset:
  [what is left out](#what-is-left-out) lists each gap, and the tree
  construction tests that depend on a gap are skipped by name.
- **The name.** `html5` was chosen here to stay clear of `html`. Blood
  may prefer another name, or the parser as a part of `html`.
- **The license.** Transfusion is under the GNU GPL version 2. Blood can
  take the package under another license only if the authors of these
  files offer it under that license. The test data in `tests` has its own
  licenses: see [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md).
- **How to check it.** Run `blood check`, `blood lint` and `blood test`
  from the repository root. Every test whose name starts with `html5.`
  belongs to the package.

## Tests

```sh
blood test html5
```

The tests run every [html5lib tokenizer test](tests/html5lib/README.md)
from each of its initial states, 6,820 tests in all, and every
[tree-construction test](tests/wpt/README.md), 1,973 in all. A test that
does not pass is listed with its reason in
[tokenizer-not-passing.tsv](tests/html5lib/tokenizer-not-passing.tsv) or
with the rules it needs in
[tree-construction-not-passing.tsv](tests/wpt/tree-construction-not-passing.tsv).
The run fails when an unlisted test fails, when a listed test passes, or
when a listed rule is not the one the builder left out. Other tests
truncate a document at every byte, feed random bytes to the tokenizer in
every mode and random tags to the builder, and nest elements past the depth
limit.
