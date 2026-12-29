\= not heading

- plus item text / slash
- dash

\1. not list. 2. x 10. y

a - b + c = d / e; \;semi \.dot … \.x a.\.b a/\/b http:/\/x.y a--b -\? (paren) x (y) #emph[e]\(z) s\(q) `c`\(r)

Text (starts paren. (line start

- \(in list)
- = eq
- 3. three

/ Term\: colon: def: colon

​span<lbl> at start. #highlight[mark] #text(fill: red , size: 12pt , lang: "fr")[typst] x<a.b:c-d_e> \[y\]{\#"q r"}

#link(<lbl>)[link] #link(label("a b"))[link2] @lbl #ref(label("a b")) #link("http://a.b") #link("http://q%22r\\s")[x]

#heading(level: 1, outlined: false)[Head]
<h>
#heading(level: 1, outlined: false, numbering: none)[Both]
<both>
#block(inset: 1em)[
#set text(fill: blue , lang: "de");
block

] <dv>
#block[
== Sectioned
<sectioned>
text

] <sec>
````
```
inner
```
````

#block[
#set enum(numbering: "1.", start: 5)
+ five
+ six
]

#block[
#set enum(numbering: "a)", start: 1)
+ alpha

  para
]

#block[
#set enum(numbering: "(i)", start: 1)
+ roman
]

- loose

- items

Nbsp here ' --- -- “x” ‘y' \* \_ \~ \` \$ \# \@ \< \> ~\[ \]

#figure(
  align(center)[#set text(size: 9pt);#table(
    columns: 2,
    align: (left,right,),
    stroke: none,
    table.header([a], [b],),
    table.hline(),
    [1], [2],
  )]
  , caption: [cap]
  , kind: other
  )
<tb>

#table(
  columns: 2,
  align: (auto,auto,),
  table.header([a], [b],),
  table.hline(),
  [1], [2],
)
