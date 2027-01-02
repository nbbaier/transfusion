A [bracketed span]{.class}, one with [everything]{#id .a .b key="a value"},
[small caps]{.smallcaps}, [underlined]{.ul}, [also underlined]{.underline},
[both]{.smallcaps .ul}, [a styled one]{style="font-variant: small-caps;"},
[styled and more]{style="font-variant:small-caps" .x}, and [empty]{}.

[*emphasis* inside]{.x} [ spaces kept ]{.x} [nested [span]{.in}]{.out} [a]{.ul}[b]{.ul}

Not spans: [text] {.x}, [text]{.x, [text]{not attributes}.

Code with attributes: `code`{.haskell}, ``co`de``{#id .a key=v}, `plain` {.x}.

~~Struck out~~, ~~with *emphasis* and spaces~~, ~~a~~~~b~~, not ~~ this~~, not ~~this ~~,
~~~ and ~~ alone.

H~2~O, x^2^, a^b\ c^, ~lowered\ text~, ^*raised*^, ^^, ~~, a ^b c^ d, a ~b c~ d,
2^10^^2^, ^a{.b c}^, x^&alpha;^.
