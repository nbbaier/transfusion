"""Exercise the compiled CLI against Pandoc JSON API [1, 24]."""

import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
FILTER = str(ROOT / "transfusion")
FIXTURES = ROOT / "tests/fixtures"
NOTE = (FIXTURES / "pandoc-3.15-note.json").read_bytes()


class InvalidFilterInput(unittest.TestCase):
    def assert_rejected(self, source, *diagnostics):
        result = subprocess.run([FILTER, "html"], input=source, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        for message in diagnostics:
            self.assertIn(message, result.stderr)

    def test_malformed_json(self):
        self.assert_rejected(b"{", b"JSON value", b"at:")

    def test_unicode_escapes(self):
        document = json.loads(NOTE)
        for text in ("\udc00", "\ud800", "\ud800x", "\ud800\ud800"):
            with self.subTest(text=repr(text)):
                document["blocks"][0]["c"][0]["c"] = text
                self.assert_rejected(json.dumps(document).encode(), b"at:")
        document["blocks"][0]["c"][0]["c"] = "😀 and literal \\udc00"
        result = subprocess.check_output([FILTER], input=json.dumps(document).encode())
        self.assertEqual(json.loads(result), document)

    def test_invalid_inline(self):
        for node, expected in [
            ({"t": "NoSuchInline"}, b"Inline"),
            ({"t": "Space", "c": "lost"}, b"at:"),
            ({"t": "Str", "c": 42}, b"expected: str"),
        ]:
            with self.subTest(node=node):
                document = json.loads(NOTE)
                document["blocks"][0]["c"] = [node]
                self.assert_rejected(json.dumps(document).encode(), b"at:", expected)

    def test_unexpected_fields(self):
        for location in ("document", "citation"):
            with self.subTest(location=location):
                document = json.loads((FIXTURES / "citations.json").read_bytes())
                target = document
                if location == "citation":
                    cite = next(x for x in document["blocks"][0]["c"] if x["t"] == "Cite")
                    target = cite["c"][0][0]
                target["unexpected"] = 123
                self.assert_rejected(json.dumps(document).encode(), b"at:")

    def test_unsupported_api_version(self):
        document = json.loads(NOTE)
        document["pandoc-api-version"] = [1, 23]
        self.assert_rejected(json.dumps(document).encode(), b"pandoc-api-version", b"[1,24]")


class HtmlFragment(unittest.TestCase):
    def assert_fragment(self, markdown, expected):
        document = subprocess.check_output(
            ["pandoc", "-f", "markdown", "-t", "json"], input=markdown.encode()
        )
        html = subprocess.check_output([FILTER, "--html"], input=document)
        self.assertEqual(html, expected.encode())
        reference = subprocess.check_output(
            ["pandoc", "-f", "json", "-t", "html5", "--wrap=none"], input=document
        )
        self.assertEqual(html, reference)

    def test_paragraph_with_formatted_unicode(self):
        self.assert_fragment("A *café* and **tea**.\n", "<p>A <em>café</em> and <strong>tea</strong>.</p>\n")

    def test_nested_formatting_escapes_text_once(self):
        self.assert_fragment(
            "*outer **inner & < > &amp;amp;** end*\n",
            "<p><em>outer <strong>inner &amp; &lt; &gt; &amp;amp;</strong> end</em></p>\n",
        )

    def test_unimplemented_inline_produces_no_partial_html(self):
        result = subprocess.run([FILTER, "--html"], input=NOTE, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"UnsupportedInline", result.stderr)


if __name__ == "__main__":
    unittest.main()
