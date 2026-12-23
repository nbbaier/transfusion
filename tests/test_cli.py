"""Exercise the compiled CLI against Pandoc JSON API [1, 24]."""

import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
FILTER = str(ROOT / "transfusion")
NOTE = (ROOT / "tests/fixtures/pandoc-3.15-note.json").read_bytes()


class InvalidFilterInput(unittest.TestCase):
    def test_malformed_json(self):
        result = subprocess.run([FILTER, "html"], input=b"{", capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"JSON value", result.stderr)
        self.assertIn(b"at:", result.stderr)

    def test_unknown_nested_tag(self):
        document = json.loads(NOTE)
        document["blocks"][0]["c"] = [{"t": "NoSuchInline"}]
        result = subprocess.run(
            [FILTER, "html"], input=json.dumps(document).encode(), capture_output=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"Inline", result.stderr)
        self.assertIn(b"at:", result.stderr)

    def test_unit_node_with_spurious_content(self):
        document = json.loads(NOTE)
        document["blocks"][0]["c"] = [{"t": "Space", "c": "lost"}]
        result = subprocess.run(
            [FILTER, "html"], input=json.dumps(document).encode(), capture_output=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"at:", result.stderr)

    def test_malformed_known_node(self):
        document = json.loads(NOTE)
        document["blocks"][0]["c"] = [{"t": "Str", "c": 42}]
        result = subprocess.run(
            [FILTER, "html"], input=json.dumps(document).encode(), capture_output=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"expected: str", result.stderr)
        self.assertIn(b"at:", result.stderr)

    def test_unsupported_api_version(self):
        document = json.loads(NOTE)
        document["pandoc-api-version"] = [1, 23]
        result = subprocess.run(
            [FILTER, "html"], input=json.dumps(document).encode(), capture_output=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"pandoc-api-version", result.stderr)
        self.assertIn(b"[1,24]", result.stderr.replace(b" ", b""))


class HtmlFragment(unittest.TestCase):
    def test_paragraph_with_formatted_unicode(self):
        markdown = "A *café* and **tea**.\n".encode()
        document = subprocess.check_output(["pandoc", "-f", "markdown", "-t", "json"], input=markdown)
        html = subprocess.check_output([FILTER, "--html"], input=document)
        self.assertEqual(html, "<p>A <em>café</em> and <strong>tea</strong>.</p>\n".encode())
        reference = subprocess.check_output(
            ["pandoc", "-f", "json", "-t", "html5", "--wrap=none"], input=document
        )
        self.assertEqual(html, reference)

    def test_nested_formatting_escapes_text_once(self):
        markdown = b"*outer **inner & < > &amp;amp;** end*\n"
        document = subprocess.check_output(["pandoc", "-f", "markdown", "-t", "json"], input=markdown)
        html = subprocess.check_output([FILTER, "--html"], input=document)
        self.assertEqual(
            html,
            b"<p><em>outer <strong>inner &amp; &lt; &gt; &amp;amp;</strong> end</em></p>\n",
        )
        reference = subprocess.check_output(
            ["pandoc", "-f", "json", "-t", "html5", "--wrap=none"], input=document
        )
        self.assertEqual(html, reference)

    def test_unimplemented_inline_produces_no_partial_html(self):
        result = subprocess.run([FILTER, "--html"], input=NOTE, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"UnsupportedInline", result.stderr)


if __name__ == "__main__":
    unittest.main()
