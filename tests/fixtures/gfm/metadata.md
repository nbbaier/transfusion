---
title: "A *title* with ~~struck~~ text"
author:
  - First Author
  - name: Second Author
    site: www.example.com
draft: true
version: 2
empty:
abstract: |
  A block value is read as blocks.

  | a | b |
  |---|---|
  | 1 | 2 |

  - [x] with a task
note: "A value has its own notes[^1], but the text below has not."
...

# After the metadata

The body starts here, with a note[^1].

[^1]: Defined in the body.

---
this: is no metadata
---
