# Specification examples

<!-- Extraction and regeneration in tests/spec_examples.py, comparison in tests/test_spec.py -->
Each line of a `.jsonl` file is one example from a Markdown specification:
its number, section and Markdown source, and the document Pandoc 3.15
reads from that source.

| File | Examples | Source |
| --- | --- | --- |
| [commonmark-0.31.2.jsonl](commonmark-0.31.2.jsonl) | 652 | [CommonMark 0.31.2](https://spec.commonmark.org/0.31.2/spec.txt) |
| [gfm-0.29.jsonl](gfm-0.29.jsonl) | 672 | [GFM 0.29](https://github.com/github/cmark-gfm/blob/7fe8904ee31fa24b772ae565c4908b1394850de6/test/spec.txt), which repeats the CommonMark 0.29 examples and adds GitHub's extensions |

Both specifications are licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The CommonMark specification is by John MacFarlane. GitHub's version adds
to it.

The [specification test](../../test_spec.py) reads every example with
Transfusion and compares the tree with the stored one. It lists each
example that differs with its reason, and fails when an unlisted example
differs or a listed one starts to match.

To rebuild a file, download the specification's `spec.txt` and run the
following with Pandoc 3.15 on the path.

```sh
python3 -B tests/spec_examples.py commonmark-0.31.2 path/to/commonmark/spec.txt
python3 -B tests/spec_examples.py gfm-0.29 path/to/cmark-gfm/test/spec.txt
```
