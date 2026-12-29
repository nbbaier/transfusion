- tight

- list

  - nested
    + deep
    + deeper
      #block[
      #set enum(numbering: "a)", start: 1)
      + alpha
        #block[
        #set enum(numbering: "i.", start: 1)
        + roman A. Upper I. UR (1) paren \#. hash
        ]
      ]

- loose

- list

  with para

#block[
#set enum(numbering: "1.", start: 5)
+ start five
+ six
]

#block[
#set enum(numbering: "(a)", start: 1)
+ x
+ y
]

#block[
#set enum(numbering: "i)", start: 1)
+ r
+ s
]

#block[
#set enum(numbering: "A.", start: 1)
+ Upper
+ Upper two
]

+ default
+ default

#block[
#set enum(numbering: "(1)", start: 1)
+ example
+ example two
]

- ☐ task

- ☒ done

- plain

- ☐ loose task

- ☒ loose done

  more

+ ☐ ordered task

/ Term 1: Definition 1

/ Term #emph[2] with `code` and = sign and #link(<x>)[l]: #block[
Def 2a

Def 2b
more
]

/ Term 3: #block[
```
code first
```
]

/ Term 4: #block[
- list first
- in def
]

/ Term 5: #block[
= heading in def
<heading-in-def>
]

/ Term#footnote[note in term]: def

#quote(block: true)[
quote

#quote(block: true)[
nested quote

===== heading in quote
<heading-in-quote>
]

- list in quote
]

line block \ ~~indented #emph[line] \ \ after blank

#divider()

#block[
Div content.

#block[
#set text(lang: "fr");
nested div

]
] <divid>
#block[
#block[
ABCDEFG

] <ref-a>
] <refs>
```python
def f():
    return "\end{verbatimx}"
```

```
indented code
```

Cite @a@b[p.~3] and #cite(<c>, form: "prose", supplement: [p.~4]) and (#cite(<d>, form: "year")).
