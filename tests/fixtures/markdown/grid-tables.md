# Grid tables

+---------------+---------------+--------------------+
| Fruit         | Price         | Advantages         |
+===============+===============+====================+
| Bananas       | $1.34         | - built-in wrapper |
|               |               | - bright color     |
+---------------+---------------+--------------------+
| Oranges       | $2.10         | - cures scurvy     |
|               |               | - tasty            |
+---------------+---------------+--------------------+

: Sample grid table.

Without a header:

+--------------+--------------+
| one          | two          |
+--------------+--------------+
| three        | four         |
+--------------+--------------+

Every cell one paragraph, so the cells hold plain text. With two
paragraphs in a cell, every cell holds paragraphs:

+--------------+--------------+
| one          | two          |
|              |              |
| more         |              |
+--------------+--------------+

Alignments, in the line under the header or in the first line:

+---------------+---------------+--------------------+
| Right         | Left          | Centered           |
+==============:+:==============+:==================:+
| Bananas       | $1.34         | built-in wrapper   |
+---------------+---------------+--------------------+

+--------------:+:--------------+:------------------:+
| Right         | Left          | Centered           |
+---------------+---------------+--------------------+

Cells that span columns and rows:

+---------------------+----------+
| Property            | Earth    |
+=============+=======+==========+
|             | min   | -89.2 °C |
| Temperature +-------+----------+
| 1961-1990   | mean  | 14 °C    |
|             +-------+----------+
|             | max   | 56.7 °C  |
+-------------+-------+----------+

A header of two rows and a footer:

+---------------------+-----------------------+
| Location            | Temperature 1961-1990 |
|                     | in degree Celsius     |
|                     +-------+-------+-------+
|                     | min   | mean  | max   |
+=====================+=======+=======+=======+
| Antarctica          | -89.2 | N/A   | 19.8  |
+---------------------+-------+-------+-------+
| Earth               | -89.2 | 14    | 56.7  |
+=====================+=======+=======+=======+
| Source              | an almanac            |
+=====================+=======================+

Blocks in cells, and a table in a cell:

+-----------------+---------------------+
| 1. one          |     code            |
| 2. two          |                     |
|                 | > quoted            |
| ## Heading      |                     |
+-----------------+---------------------+
| +---+---+       | Term                |
| | a | b |       | :   Definition      |
| +---+---+       |                     |
+-----------------+---------------------+

Wide characters take two columns:

+--------+--------+
| 日本語 | 説明   |
+--------+--------+
| abc    | é      |
+--------+--------+

The last column may lack its border:

+-------+------+
| a     | a long cell with no border
+-------+------+
| b     | c
+-------+------+

Wider than the text is, so the widths fill the line:

+------------------------------------------------------------+-----------------------------+
| a                                                          | b                           |
+------------------------------------------------------------+-----------------------------+

  +---+---+
  | a | b |
  +---+---+

  Table: Indented by two spaces, with attributes. {#grid .wide}

> +---+
> | a |
> +---+

- +---+
  | a |
  +---+

A grid table ends a paragraph only after a blank line.
+---+
| a |
+---+

Not tables:

+---+
| a |

+---+
text

    +---+
    | a |
    +---+

A first line that is too short still gives a table:

+---+
| a | b |
+---+---+
| c |   |
+---+---+
