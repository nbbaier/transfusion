# Notes in GFM[^head]

A note[^1], a named one[^Long Name] and the first again[^1].
An unknown one[^none] stays as text, and so does an escaped \[^1].

[^1]: A short note.
[^long   name]: Labels ignore case and the amount of space.

    A second paragraph, indented four columns.

    ```
    code in the note
    ```

    - a list
    - in the note

[^head]: A note on a heading, which
goes on with a line that is not indented.

The reference wins over a link: [^1](not-a-link) and [text][^1].
In code it is text: `[^1]`, and in a link it is part of the address:
<http://example.com/[^1]>.

[^1]: The first definition of a label wins, so this one is lost.

> A quotation with a note[^quote].
>
> [^quote]: Defined in the quotation.

- An item with a note[^item].

  [^item]: Defined in the item, with a [link] defined outside.

1. A note in a note[^outer].

[^outer]: The outer note[^inner] refers to itself[^outer].
[^inner]: The inner note.

[^empty]:

An empty note[^empty] and a note with a table[^table].

[^table]:
    | a | b |
    |---|---|
    | 1 | 2 |

    ## A heading in a note

[^unused]: A note that nothing refers to is left out.

```
[^code]: not a definition
```

<div>
[^html]: not a definition
</div>

[link]: http://example.com/
