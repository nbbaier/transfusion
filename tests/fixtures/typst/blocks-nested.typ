#block[
still \ flowing

#quote(block: true)[
Quoted.

- outer
  #block[
  #set enum(numbering: "i.", start: 1)
  + inner
  ]
]

#divider()

/ Term: #block[
first

second
]

#block[
#set enum(numbering: "(A)", start: 3)
+ three
+ four
]

] <outer>
