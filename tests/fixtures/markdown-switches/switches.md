% A title
% An author

---
key: value
---

# Heading {#own .class}

## Another heading

#No space

Text with [Another heading] and [a shortcut] and [a full link][a shortcut].

[a shortcut]: http://example.com/ "Title" {.ref}

A paragraph
> and a quotation without a blank line.

A paragraph
# and a heading without a blank line

A paragraph
```
and backtick code
```

~~~ {.haskell #code}
tilde code
~~~

``` python
plain
```

```{=html}
<b>raw</b>
```

"Smart" quotes, dashes -- and --- and dots... Mr. Smith's.

Escapes: \~ \" \* and a break\
here. snake_case_word and _emph_.

~~struck~~, H~2~O, x^2^, `code`{.c}, `raw`{=html}, [span]{.s}, $x^2$ and $$y$$.

A note[^1], an inline note^[Inline.], a citation [@doe, p. 3] and @roe.

[^1]: The note.

![A figure](image.png){width=50%}

[link](http://example.com/){.external}

1. one
2. two

3) three
4) four

(i) roman
(ii) roman

a. letter
b. letter

(@ex) An example.

As (@ex) shows.

- [ ] to do
- [x] done

Term
: Definition

| A line
| block

::: warning
A fenced division.
:::

<div class="d">
A *native* division.
</div>

<section>
*Markdown* in HTML.
</section>

A <span class="s">native span</span> and <b>raw</b> HTML.

\newcommand{\tuple}[1]{\langle #1 \rangle}

$\tuple{a}$ and \emph{raw TeX}.

\begin{center}
Raw TeX block.
\end{center}

| Right | Left |
|------:|:-----|
| 1     | 2    |

: A pipe table. {#pipe}

  Right  Left
-------  ------
     12  12

Table: A simple table.

-----------
 Multi  Two
 line
------ ----
   one  two

  more  two
-----------

+-----+-----+
| a   | b   |
+=====+=====+
| 1   | - x |
+-----+-----+
