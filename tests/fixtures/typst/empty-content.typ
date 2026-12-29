-

-

- a

+

#block[
] <refs>
after

#figure(
  align(center)[#table(
    columns: 1,
    align: (auto,),
    [#box(image("i.png", alt: "a b"))],
  )]
  , kind: table
  )

#figure([x#footnote[#figure(
    align(center)[#table(
      columns: 1,
      align: (auto,),
      [t],
    )]
    , kind: table
    )]

  ],
  caption: [
    c
  ]
)

#block[

] <refs>
#block[
#block[
A

] <ref-a>
]
/ : #block[
]

/ t: #block[
]

#quote(block: true)[
]
