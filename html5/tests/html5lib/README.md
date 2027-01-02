# html5lib tests

Test data from [html5lib-tests](https://github.com/html5lib/html5lib-tests),
copied unchanged.

| | |
| --- | --- |
| Source | `https://github.com/html5lib/html5lib-tests` |
| Version | Commit `c5495c539ca8a79c3c5107f5f14010bcff9a35d5` |
| Licence | MIT. See [LICENSE](LICENSE) and [AUTHORS.rst](AUTHORS.rst) |

[tokenizer](tokenizer) holds the tokenizer tests. Their format is described
in the [upstream README](https://github.com/html5lib/html5lib-tests/blob/c5495c539ca8a79c3c5107f5f14010bcff9a35d5/tokenizer/README.md).

[tokenizer-not-passing.tsv](tokenizer-not-passing.tsv) lists the tests that
do not pass, each with its reason: the file, the test's description and the
reason, separated by tabs. A description of `*` lists a whole file.

| File | Tests | Not passing |
| --- | --- | --- |
| `contentModelFlags.test` | 14 | |
| `domjs.test` | 40 | |
| `entities.test` | 80 | |
| `escapeFlag.test` | 5 | |
| `namedEntities.test` | 4,210 | |
| `numericEntities.test` | 336 | |
| `pendingSpecChanges.test` | 1 | |
| `test1.test` | 69 | |
| `test2.test` | 46 | |
| `test3.test` | 1,606 | |
| `test4.test` | 85 | |
| `unicodeChars.test` | 323 | |
| `unicodeCharsProblematic.test` | 5 | 4, which need an unpaired surrogate |
| `xmlViolation.test` | 4 | All. They expect the XML infoset coercion |

The expected parse errors in the tests are not checked, because the
tokenizer does not report errors.

To update, replace the files with a newer commit's, change the version
above and run `blood test html5`.
