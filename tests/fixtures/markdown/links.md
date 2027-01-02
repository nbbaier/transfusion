An [inline link](https://example.com/a), one with a [title](/path "The title"),
one in [angle brackets](<a path with spaces> 'single quoted'), and one with
[parentheses](https://en.wikipedia.org/wiki/State_(polity)).

[Empty]() [spaced]( /u ) [a title
on the next line](/u
"title") [two words](a b) [escaped](a\)b\ c "a \"b\" c") [entity](a&amp;b "&copy; x")

[Nested "quotes" in a title](/u "he said "hi" to me") [paren title](u (t)) [odd](u "t"x" ")

[*emphasis* and `code` and ![an image](i.png)](/u) [a [nested] bracket](/u)
[not a [link](/inner) inside](/outer)

[Attributes](/u){#id .class key=value} [more](/u "t"){.a .b} [none](/u) {.c}

Not links: [text] (/u), [text](/u "unclosed, [text](/u
"title" more), \[text](/u), [te\]xt](/u), [`]`](/u).

[a](data:image/png;base64,iVBORw0KGgo= "data") [long
label](/u)

Autolinks: <https://example.com/a?b=c&d=e#f>, <HTTP://EXAMPLE.COM>, <mailto:a@b.c>,
<someone@example.com>, <doi:10.1000/182>, <https://a.b>{.external}, and
<https://a.b/[x]|y>. Not autolinks: <foo:bar>, <https://a b>, <a@>, < https://a.b>.

<https://a.b/x,y,.> <https://a.b/(x)y> <a@b.c.> <https://a&amp;b&copy;> <https://a&amp;>
