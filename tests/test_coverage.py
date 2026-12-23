"""Pandoc 3.15, pandoc-types 1.24. Keep this inventory independent of Blood."""

import json
from pathlib import Path
import unittest


# One representative fixture for each tagged constructor in Text.Pandoc.Definition.
# Other fixtures can exercise the same tag in different contexts.
CONSTRUCTORS = {
    "pandoc-3.15-note": "Para Str Space Emph Strong Note",
    "headings": "Header",
    "metadata": "MetaMap MetaList MetaBool MetaString MetaInlines MetaBlocks",
    "blocks-nested": (
        "Plain LineBlock BlockQuote OrderedList BulletList DefinitionList "
        "HorizontalRule Div LowerRoman UpperAlpha Period TwoParens"
    ),
    "list-styles": "DefaultStyle Example Decimal UpperRoman LowerAlpha DefaultDelim OneParen",
    "blocks-figures": "Figure",
    "blocks-table": (
        "Table AlignLeft AlignRight AlignCenter AlignDefault ColWidth ColWidthDefault"
    ),
    "inlines-formatted": (
        "Underline Strikeout Superscript Subscript SmallCaps Quoted SingleQuote "
        "DoubleQuote SoftBreak LineBreak Link Image Span"
    ),
    "literal-content": "CodeBlock RawBlock Code Math DisplayMath InlineMath RawInline",
    "citations": "Cite AuthorInText SuppressAuthor NormalCitation",
}


def tags(value):
    if isinstance(value, dict):
        if isinstance(value.get("t"), str):
            yield value["t"]
        for child in value.values():
            yield from tags(child)
    elif isinstance(value, list):
        for child in value:
            yield from tags(child)


class ConstructorCoverage(unittest.TestCase):
    def test_api_1_24(self):
        covered = set()
        for fixture, names in CONSTRUCTORS.items():
            with self.subTest(fixture=fixture):
                expected = set(names.split())
                document = json.loads((Path(__file__).parent / "fixtures" / f"{fixture}.json").read_bytes())
                self.assertFalse(expected.intersection(covered))
                self.assertSetEqual(expected - set(tags(document)), set())
                covered.update(expected)
        self.assertEqual(len(covered), 64)


if __name__ == "__main__":
    unittest.main()
