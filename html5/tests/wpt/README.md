# Tree-construction tests

The html5lib tree-construction tests, copied unchanged from
[web-platform-tests](https://github.com/web-platform-tests/wpt), where they
are now kept.

| | |
| --- | --- |
| Source | `https://github.com/web-platform-tests/wpt`, `html/syntax/parsing/resources/*.dat` |
| Version | Commit `cd125d3e76cc2db5f67daee8acf529c8ac03ef6d` |
| Licence | 3-Clause BSD. See [LICENSE.md](LICENSE.md) |

[tree-construction](tree-construction) holds the tests. Their format is
described in the
[upstream README](https://github.com/web-platform-tests/wpt/blob/cd125d3e76cc2db5f67daee8acf529c8ac03ef6d/html/syntax/parsing/resources/README.md).

[tree-construction-not-passing.tsv](tree-construction-not-passing.tsv)
lists the tests that do not pass: the file, the number of the test in the
file counting from 0, and the rules the test needs, separated by tabs.
The runner checks every line. A listed test must fail, and its rules must
be the ones the test asks for and the ones the builder left out while
reading it.

Of the 1,973 tests, 1,350 pass and 623 are listed. A test can need more
than one rule.

| Rule | Tests | Meaning |
| --- | --- | --- |
| `fragment` | 206 | Parsing a fragment (`#document-fragment`) |
| `template` | 126 | The separate content of `template` |
| `foster-parenting` | 98 | Moving misplaced table content before the table |
| `foreign-content` | 91 | The case of SVG and MathML names |
| `frameset` | 78 | `frameset` documents |
| `reconstruction` | 64 | Reopening formatting elements |
| `adoption-agency` | 58 | The adoption agency algorithm |
| `scripting` | 14 | The scripting flag (`#script-on`) |
| `selectedcontent` | 4 | The copy a `selectedcontent` element makes, which is not parsing |

The [package README](../../README.md#what-is-left-out) says what the
builder does in place of each rule.

| File | Tests | Not passing |
| --- | --- | --- |
| `adoption01.dat` | 18 | 16 |
| `adoption02.dat` | 4 | 4 |
| `blocks.dat` | 48 |  |
| `comments01.dat` | 16 |  |
| `doctype01.dat` | 37 |  |
| `domjs-unsafe.dat` | 49 | 4 |
| `entities01.dat` | 75 |  |
| `entities02.dat` | 26 |  |
| `foreign-fragment.dat` | 66 | 66 |
| `html5test-com.dat` | 30 | 4 |
| `inbody01.dat` | 4 |  |
| `isindex.dat` | 4 |  |
| `main-element.dat` | 3 |  |
| `math.dat` | 8 | 8 |
| `menuitem-element.dat` | 20 | 1 |
| `namespace-sensitivity.dat` | 1 | 1 |
| `noscript01.dat` | 18 |  |
| `pending-spec-changes-plain-text-unsafe.dat` | 1 | 1 |
| `pending-spec-changes.dat` | 3 | 1 |
| `plain-text-unsafe.dat` | 53 | 24 |
| `processing-instructions.dat` | 124 | 2 |
| `quirks01.dat` | 4 |  |
| `ruby.dat` | 21 |  |
| `scriptdata01.dat` | 26 |  |
| `scripted_adoption01.dat` | 1 | 1 |
| `scripted_ark.dat` | 1 | 1 |
| `scripted_foster01.dat` | 2 | 2 |
| `scripted_webkit01.dat` | 2 | 2 |
| `search-element.dat` | 8 | 2 |
| `svg.dat` | 8 | 8 |
| `tables01.dat` | 19 | 7 |
| `template.dat` | 127 | 126 |
| `tests1.dat` | 112 | 29 |
| `tests10.dat` | 54 | 20 |
| `tests11.dat` | 13 | 6 |
| `tests12.dat` | 2 | 2 |
| `tests14.dat` | 7 |  |
| `tests15.dat` | 14 | 9 |
| `tests16.dat` | 197 | 7 |
| `tests17.dat` | 13 | 2 |
| `tests18.dat` | 36 | 17 |
| `tests19.dat` | 107 | 28 |
| `tests2.dat` | 63 | 7 |
| `tests20.dat` | 64 | 2 |
| `tests21.dat` | 23 | 1 |
| `tests22.dat` | 5 | 5 |
| `tests23.dat` | 5 | 5 |
| `tests24.dat` | 8 |  |
| `tests25.dat` | 26 |  |
| `tests26.dat` | 20 | 14 |
| `tests3.dat` | 24 |  |
| `tests4.dat` | 9 | 9 |
| `tests5.dat` | 17 | 1 |
| `tests6.dat` | 52 | 29 |
| `tests7.dat` | 34 | 10 |
| `tests8.dat` | 10 | 6 |
| `tests9.dat` | 27 | 13 |
| `tests_innerHTML_1.dat` | 81 | 81 |
| `tricky01.dat` | 9 | 9 |
| `void-in-phrasing.dat` | 13 |  |
| `webkit01.dat` | 52 | 8 |
| `webkit02.dat` | 49 | 22 |

The expected parse errors in the tests are not checked, because the builder
does not report errors.

To update, replace the files with a newer commit's, change the version
above and run `blood test html5`. The failing assertion shows the lines to
add to or remove from the list.
