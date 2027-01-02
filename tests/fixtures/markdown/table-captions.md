# Table captions

| a | b |
|---|---|
| 1 | 2 |

Table: The caption comes *after* the table.

Table: Or before it.

| a | b |
|---|---|
| 1 | 2 |

| a | b |
|---|---|
| 1 | 2 |

: A colon alone starts a caption too, and the caption
  may go on over lines.

| a | b |
|---|---|
| 1 | 2 |
: No blank line is needed.

| a | b |
|---|---|
| 1 | 2 |

Table: Attributes at the end go to the table. {#tbl:one .striped width="50%"}

table: A lower-case word works, and so do [links] and notes.[^n] {.k}

| a | b |
|---|---|
| 1 | 2 |

: The first caption wins.

| a | b |
|---|---|
| 1 | 2 |

: Kept.

: This one is a paragraph, or a definition.

Term

: A caption, not a definition, because a table follows.

| a |
|---|
| 1 |

Term
: A definition, because no blank line comes before it.

| a |
|---|
| 1 |

Table: {#only-attributes}

| ![image](i.png) |
|---|
| ![image](i.png) |

: ![An image alone is no figure here](i.png)

Table: A caption with no table is a paragraph.

:::
Not a caption.
:::

[links]: http://example.com

[^n]: The note.
