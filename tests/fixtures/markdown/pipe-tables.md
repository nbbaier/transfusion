# Pipe tables

| Right | Left | Default | Center |
|------:|:-----|---------|:------:|
|   12  |  12  |    12   |    12  |
|  123  |  123 |   123   |   123  |
|    1  |    1 |     1   |     1  |

Without the outer pipes, and with inline markup:

fruit| price
-----|-----:
*apple*|2.05
`pear`|**1.37**
[orange](http://example.com)|3.09^[a note]

One column needs a pipe at the start or the end:

| only |
|------|
| one  |

A first row with nothing in it is no header:

|   |   |
|---|---|
| a | b |
| c | d |

Rows that are too short get empty cells, and cells past the last
column are dropped:

| a | b | c |
|---|---|---|
| 1 |
| 1 | 2 | 3 | 4 |

A pipe in code, in math, in a tag or after a backslash parts no cells:

| code | math | tag | escaped |
|------|------|-----|---------|
| `a|b` | $a|b$ | <span title="a|b">x</span> | a \| b |

A line longer than the text is wide gives the columns relative widths:

| Short | A much longer heading for the second column of this table, which makes the line long |
|-------|----------------------|
| 1     | 2                    |

| 日本語の見出しは幅が二倍になります。日本語の見出しは幅が二倍になります。| b |
|---|---|
| 1 | 2 |

The line of dashes may use `+`:

| a | b |
|---+---|
| 1 | 2 |

  | indented | by |
  |----------|----|
  | two      | spaces |

A table ends a paragraph only after a blank line.
| a | b |
|---|---|

> | in | a |
> |----|---|
> | quotation | here |

- | in | a |
  |----|---|
  | list | item |

Not tables:

| a | b |
| c | d |

a | b
= | =

    | a | b |
    |---|---|
