= #emph[Titre]
<title>
#footnote[== #strong[Heading]
<note>]

#block[
#set enum(numbering: "1.", start: 4)
+ ==== Item
  <list>
]

#block[
== Section
<division>
] <part>
#figure([===== Diagram
  <figure>],
  caption: [
    === Caption
    <caption>
  ]
)
<fig>

#figure(
  align(center)[#table(
    columns: 1,
    align: (left,),
    [====== Value
    <cell>],
  )]
  , caption: [==== Results
  <table-caption>]
  , kind: table
  )
<data>
