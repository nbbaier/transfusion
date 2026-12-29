= Title #strong[bold#footnote[p1

p2]]
<title-bold1>
= Head @a[p.~3#footnote[x]]
<head-a-p.-3x>
#heading(level: 2, numbering: none)[Sub #emph[a #strike[b#footnote[q1

- q2]] c] @k[p.~1#footnote[y]]]
<sub-a-b2-c-see-k-p.-1y>
#figure(image("i.png", alt: "cap b"),
  caption: [
    cap #strong[b#footnote[r1

    r2]]
  ]
)

#figure(
  align(center)[#table(
    columns: 1,
    align: (auto,),
    table.header([h #emph[e#footnote[s1

      s2]]],),
    table.hline(),
    [c],
  )]
  , caption: [tc #emph[x#footnote[s1

  s2]]]
  , kind: table
  )
