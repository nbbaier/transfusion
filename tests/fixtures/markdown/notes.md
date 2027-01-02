# Footnotes

Here is a footnote reference,[^1] and another.[^longnote] The same note
again,[^1] and one that is not defined.[^nope]

[^1]: Here is the footnote.

[^longnote]: Here's one with multiple blocks.

    Subsequent paragraphs are indented to show that they
    belong to the previous footnote.

        { some.code }

    The whole paragraph can be indented, or just the first
    line.  In this way, multi-paragraph footnotes work like
    multi-paragraph list items.

This paragraph won't be part of the note, because it
isn't indented.

Here is an inline note.^[Inline notes are easier to write, since you
don't have to pick an identifier and move down to type the note.] One
with *emphasis*,^[ spaces kept , and a [link](u) ] and a nested
one.^[Outer ^[inner] note.]

A note in a note's text is not resolved: [^outer]

[^outer]: The outer text, with [^1] in it and [a reference][ref].

[ref]: http://example.com

[^lazy]: A note
whose lines are not indented
[^next]: ends where the next one starts.

Uses: [^lazy] and [^next].

Not notes: ^[x](u)^ is superscript, [^a b] has a space, `[^1]` is code,
and Mr. [^1] keeps its space.

- In a list[^item]

    [^item]: Defined inside the item.

> In a quotation[^quoted]
>
> [^quoted]: Defined in the quotation.

# A heading with a note[^1] and ^[an inline note]

[^empty]:

    The text may start on the line after the label.

See [^empty].
