#figure(
  align(center)[#table(
    columns: 0,
    align: (),
  )]
  , kind: table
  )

#figure(
  align(center)[#table(
    columns: 1,
    align: (right,),
    table.header(,),
    table.hline(),
    ,
    table.hline(),
    table.footer(,),
  )]
  , kind: table
  )
<t>

#figure(
  align(center)[#table(
    columns: (25%, auto, 50%),
    align: (center,auto,right,),
    table.header(table.cell(rowspan: 2)[h1#footnote[hn]], table.cell(align: right, colspan: 5)[h2],
      table.cell(rowspan: 9, colspan: 0)[],),
    table.hline(),
    table.cell(colspan: 3)[sub],
    table.hline(),
    table.cell(rowspan: 3, colspan: 2)[stub], table.cell(align: center, rowspan: 2, colspan: 2)[a

    b

    ],
    [x \ y],
    [1], [#raw(block: true, lang: "latex", "m")], [extra], [dropped],
    [```
    code
    ```

    ], [#figure(image("i.png"),
      caption: [
        fc
      ]
    )
    <f>

    ],
    table.hline(),
    table.footer([f#footnote[fn]],),
  )]
  , caption: [one

  two#footnote[ln]
  - a
  - b

  ]
  , kind: table
  )

#figure(
  align(center)[#table(
    columns: 2,
    align: (auto,center,),
    [a \ ], [ \ b \ \ #emph[c \ d]],
    table.cell(align: right, rowspan: 2, colspan: 2)[span],
    ,
  )]
  , caption: [c]
  , kind: table
  )

#figure(
  align(center)[#table(
    columns: 1,
    align: (auto,),
    table.header([h],),
    table.hline(),
    [b],
    table.hline(),
    table.footer([f],),
  )]
  , caption: [c]
  , kind: table
  )
<fl>

#figure(
  align(center)[#table(
    columns: (50%),
    align: (auto,),
    [b],
  )]
  , kind: table
  )
