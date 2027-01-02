"""Read every CommonMark and GFM specification example and compare with Pandoc 3.15."""

import json
import unittest

from spec_examples import CLI, dialect, load, pandoc_command, run_all


# Reasons, each documented in docs/commonmark.md or docs/gfm.md. The reader
# follows the specification and Pandoc does not, except after a literal `<`,
# where it follows GitHub's parser.
UNCLOSED_FENCE = "An unclosed fence ends without an extra newline."
UNCLOSED_HTML = "An HTML block left open at the end gets no extra newline."
TABLE_ROW = "A line directly after a table becomes another row."
AUTOLINK_AFTER_ANGLE = "A URL or an email address after a literal `<` is an extended autolink."
AUTOLINK = "An extended autolink keeps unbalanced closing parentheses inside a query."

# Every example whose tree differs from Pandoc's, by specification fixture.
DIFFERENCES = {
    "commonmark-0.31.2": {
        127: UNCLOSED_FENCE, 137: UNCLOSED_FENCE, 139: UNCLOSED_FENCE, 173: UNCLOSED_HTML,
    },
    "gfm-0.29": {
        97: UNCLOSED_FENCE, 107: UNCLOSED_FENCE, 109: UNCLOSED_FENCE, 142: UNCLOSED_HTML,
        202: TABLE_ROW,
        610: AUTOLINK_AFTER_ANGLE, 614: AUTOLINK_AFTER_ANGLE,
        625: AUTOLINK,
    },
}


class SpecificationExamples(unittest.TestCase):
    def test_only_listed_examples_differ_from_pandoc(self):
        for name, listed in DIFFERENCES.items():
            with self.subTest(specification=name):
                examples = load(name)
                self.assertGreater(len(examples), 600)
                differing = set()
                for example, result in zip(examples, run_all([CLI, "-f", dialect(name)], examples)):
                    # A crash or a hang fails here, listed or not.
                    self.assertEqual(result.returncode, 0, example)
                    if json.loads(result.stdout) != example["pandoc"]:
                        differing.add(example["example"])
                self.assertEqual(differing - set(listed), set(), "Unlisted differences")
                self.assertEqual(set(listed) - differing, set(), "Listed examples that now match")


class PandocReference(unittest.TestCase):
    def test_stored_trees_match_pandoc(self):
        for name in DIFFERENCES:
            with self.subTest(specification=name):
                examples = load(name)
                for example, result in zip(examples, run_all(pandoc_command(name), examples)):
                    self.assertEqual(json.loads(result.stdout), example["pandoc"], example["example"])


if __name__ == "__main__":
    unittest.main()
