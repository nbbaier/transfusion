---
title: A *title* with a [link] and a note[^n]
author:
  - First Author
  - name: Second Author
    affiliation: "Some *University*"
date: 2020-01-02
draft: true
final: False
count: 3
ratio: 1.50
big: 1e100
hex: 0x1F
none: ~
empty:
quoted: "true"
tagged: !!str 12
abstract: |
  The first paragraph of the abstract.

  - a list
  - in the abstract
folded: >
  Folded text is
  one paragraph.
stripped: |-
  One line, so inlines.
inline-list: [a, "b *c*", 3, true, null]
nested: {key: value, other: {deep: "`code`"}}
ignored_: not kept
shared: &anchor Shared *text*
again: *anchor
---

# Metadata

The body follows the first block.

---
title: A later title wins
added: later
...

A block may end with three dots, and stand anywhere.

> ---
> quoted: in a quotation
> ---
>
> Even here.

---

A rule, because a blank line follows it.

---
- not a mapping
---

[link]: http://example.com

[^n]: The note is defined in the body.
