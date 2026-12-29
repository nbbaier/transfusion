#figure(
  align(center)[#table(
    columns: 4,
    align: (left,center,right,auto,),
    table.header([Left], [Center], [Right], [Default],),
    table.hline(),
    [a], [b], [c], [d],
    [#emph[e]], [#strong[f]], [`g`], [#raw(lang: "latex", "h")],
  )]
  , caption: [Caption with #emph[em] and note#footnote[cap note]]
  , kind: table
  )
<tbl:one>

#figure(
  align(center)[#table(
    columns: 4,
    align: (right,left,center,auto,),
    table.header([Right], [Left], [Center], [Default],),
    table.hline(),
    [12], [12], [12], [12],
    [123], [123], [123], [123],
  )]
  , caption: [Simple with caption]
  , kind: table
  )

#figure(
  align(center)[#table(
    columns: (16.67%, 11.11%, 22.22%, 12.5%),
    align: (center,auto,right,left,),
    table.header([Centered Header], [Default Aligned], [Right Aligned], [Left Aligned],),
    table.hline(),
    [First], [row], [12.0], [Example of a row that spans multiple lines.],
    [Second], [row], [5.0], [Here's another one. Note the blank line between rows.],
  )]
  , caption: [Multiline with widths and note#footnote[n1]]
  , kind: table
  )

#figure(
  align(center)[#table(
    columns: (22.22%, 22.22%, 29.17%),
    align: (auto,auto,auto,),
    table.header([Fruit

      ], [Price

      ], [Advantages

      ],),
    table.hline(),
    [Bananas

    ], [\$1.34

    ], [- built-in wrapper
    - bright color

    ],
    [Oranges

    ], [\$2.10

    ], [- cures scurvy
    - tasty

    ],
  )]
  , kind: table
  )

#figure(
  align(center)[#table(
    columns: (19.44%, 11.11%, 15.28%),
    align: (auto,auto,auto,),
    table.header(table.cell(colspan: 2)[Property], [Earth],),
    table.hline(),
    table.cell(rowspan: 3)[Temperature 1961-1990], [min], [-89.2 °C],
    [mean], [14 °C],
    [max], [56.7 °C],
  )]
  , kind: table
  )

#figure(
  align(center)[#table(
    columns: (30.56%, 15.28%),
    align: (auto,auto,),
    table.header([Head#footnote[hn]], [H2],),
    table.hline(),
    table.hline(),
    table.footer([a \ b], [#raw(block: true, lang: "latex", "x")],
      [Foot], [F2],),
  )]
  , caption: [grid with head note]
  , kind: table
  )
<g>

#figure(image("fig.png", width: 50.0%, alt: "Figure caption with note"),
  caption: [
    Figure caption with note#footnote[fig note]
  ]
)
<fig:a>

#box(image("nocap.png"))

#block[
#figure(
  align(center)[#table(
    columns: 2,
    align: (auto,auto,),
    table.header([a], [b],),
    table.hline(),
    [1], [2],
  )]
  , caption: [float table]
  , kind: table
  )

] <ft>
