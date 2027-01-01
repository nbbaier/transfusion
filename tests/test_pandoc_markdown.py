"""Read Pandoc's Markdown without Pandoc, then check the stored references against Pandoc 3.15."""

import json
import shutil
import subprocess
import time
import unittest

from markdown_fixtures import PANDOC_FORMAT, ROOT, expected, sources


CLI = str(ROOT / "transfusion")


def read(text, *options):
    return subprocess.run([CLI, "-f", "markdown", "-t", "json", *options], input=text.encode(), capture_output=True, timeout=30)


def blocks(text):
    result = read(text)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["blocks"]


class PandocMarkdown(unittest.TestCase):
    def test_stored_documents(self):
        self.assertGreaterEqual(len(sources()), 8)
        for source in sources():
            with self.subTest(source=source.name):
                result = subprocess.run([CLI, "-f", "markdown", "-t", "json", str(source)], capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), json.loads(expected(source).read_text()))

    @unittest.skipUnless(shutil.which("pandoc"), "needs Pandoc 3.15")
    def test_references_match_pandoc(self):
        for source in sources():
            with self.subTest(source=source.name):
                result = subprocess.run(["pandoc", "-f", PANDOC_FORMAT, "-t", "json", str(source)], capture_output=True, check=True)
                self.assertEqual(json.loads(result.stdout), json.loads(expected(source).read_text()))

    def test_emphasis_is_not_commonmark(self):
        word = lambda text: {"t": "Str", "c": text}
        self.assertEqual(blocks("a_b_c\n"), [{"t": "Para", "c": [word("a_b_c")]}])
        self.assertEqual(blocks("*a**b*\n"), [{"t": "Para", "c": [word("*a**b*")]}])
        self.assertEqual(blocks("*open\n"), [{"t": "Para", "c": [word("*open")]}])
        nested = blocks("*a **b** c*\n")[0]["c"]
        self.assertEqual(nested[0]["t"], "Emph")
        self.assertEqual(nested[0]["c"][2], {"t": "Strong", "c": [word("b")]})

    def test_identifiers(self):
        document = blocks("# One\n\n# One\n\n# One {#two .c k=v}\n\n# 1\n")
        self.assertEqual([block["c"][1] for block in document], [
            ["one", [], []], ["one-1", [], []], ["two", ["c"], [["k", "v"]]], ["section", [], []],
        ])

    def test_line_endings_and_tabs(self):
        self.assertEqual(blocks("a\r\nb\r\n"), blocks("a\nb\n"))
        self.assertEqual(blocks("a\tb"), blocks("a b\n"))
        self.assertEqual(blocks(""), [])

    def test_formats_are_selected(self):
        listed = subprocess.run([CLI, "--list-input-formats"], capture_output=True).stdout.decode().split()
        self.assertIn("markdown", listed)
        # Pandoc's Markdown is asked for by name. Until the reader is
        # complete, a Markdown file without `-f` is still read as GFM.
        text = "# A\n\n~~gone~~\n"
        named = subprocess.run([CLI, "--from=markdown", "-t", "json"], input=text.encode(), capture_output=True)
        self.assertEqual(json.loads(named.stdout)["blocks"], blocks(text))
        self.assertNotIn("Strikeout", named.stdout.decode())
        source = ROOT / "tests/fixtures/markdown/headings.md"
        by_extension = subprocess.run([CLI, "-t", "json", str(source)], capture_output=True)
        by_gfm = subprocess.run([CLI, "-f", "gfm", "-t", "json", str(source)], capture_output=True)
        self.assertEqual(by_extension.stdout, by_gfm.stdout)

    def test_hard_input_is_quick(self):
        cases = {
            "openers": "*a " * 20000,
            "strong openers": "**a " * 20000,
            "triple openers": "***a _b " * 10000,
            "backticks": "`a " * 20000,
            "backtick runs": "`" * 300 + "a" + " ``" * 3000,
            "closed pairs": "_a_ " * 20000,
            "one long paragraph": "word\n" * 50000,
            "braces in a heading": "# " + "{ " * 5000,
            "entities": "&amp; &#65; &nope; " * 10000,
            "marks": "*" * 50000,
            "nested": "*a _b " * 300 + "c" + "_ *" * 300,
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                start = time.monotonic()
                result = read(text)
                self.assertEqual(result.returncode, 0, result.stderr[:200])
                json.loads(result.stdout)
                self.assertLess(time.monotonic() - start, 5)

    def test_odd_input_does_not_crash(self):
        for text in ("\x00", "\\", "&", "`", "#", "# {", "{#", "*\n", "_", "a\n=", "\n\n\n", " ", "\t", "\ufffe", "\u2028", "# \\", "``` `", "&#x110000;", "&#;"):
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.returncode, 0, result.stderr[:200])
                json.loads(result.stdout)


if __name__ == "__main__":
    unittest.main()
