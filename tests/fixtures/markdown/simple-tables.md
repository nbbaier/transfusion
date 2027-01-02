# Simple tables

  Right     Left     Center     Default
-------     ------ ----------   -------
     12     12        12            12
    123     123       123          123
      1     1          1             1

Table:  Demonstration of simple table syntax.

Without a header, between two lines of dashes. The first row says how
the columns are aligned:

-------     ------ ----------   -------
     12     12        12             12
    123     123       123           123
      1     1          1              1
-------     ------ ----------   -------

A line of dashes may end a table that has a header:

Fruit    Price
-------  -----
*apple*   2.05
`pear`    1.37
-------  -----

Text past the last column stays in the last cell, and a short row has
empty cells:

a    b
---  ---
1    2    and more
3

Wide characters take two columns:

名前     説明
-------  ----------
日本語   二倍の幅
abc      narrow

Indented by up to three spaces:

   a    b
   ---  ---
   1    2

One column:

 a
---
 1

A simple table ends a paragraph only after a blank line.
a    b
---  ---
1    2

> a    b
> ---  ---
> 1    2

- a    b
  ---  ---
  1    2

  : In a list item.

Not tables:

a    b
---  ---

---  ---
1    2

    a    b
    ---  ---
    1    2
