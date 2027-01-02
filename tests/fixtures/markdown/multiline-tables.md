# Multiline tables

-------------------------------------------------------------
 Centered   Default           Right Left
  Header    Aligned         Aligned Aligned
----------- ------- --------------- -------------------------
   First    row                12.0 Example of a row that
                                    spans multiple lines.

  Second    row                 5.0 Here's another one. Note
                                    the blank line between
                                    rows.
-------------------------------------------------------------

Table: Here's the caption. It, too, may span
multiple lines.

Without a header:

----------- ------- --------------- -------------------------
   First    row                12.0 Example of a row that
                                    spans multiple lines.

  Second    row                 5.0 Here's another one. Note
                                    the blank line between
                                    rows.
----------- ------- --------------- -------------------------

: Here's a multiline table without a header.

One row, so that the columns get widths:

----------------------------------
  Name     Note
--------  ------------------------
  *one*   A cell with `code` and
          a [link](http://example.com).
----------------------------------

Wider than the text is, so the widths fill the line:

------------------------------------------------------------------------------------------
Key          Value
------------ -----------------------------------------------------------------------------
a            b
------------------------------------------------------------------------------------------

  --------
  a    b
  ---  ---
  1    2

  3    4
  --------

Not tables:

--------
a    b
---  ---
1    2

--------

a    b
---  ---
1    2
--------
