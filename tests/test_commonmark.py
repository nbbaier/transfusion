"""Read CommonMark without Pandoc, then check the stored references against Pandoc 3.15."""

import json
from pathlib import Path
import subprocess
import unittest

from pandoc_json import structural_json


ROOT = Path(__file__).resolve().parents[1]
CLI = str(ROOT / "transfusion")
SOURCES = sorted((ROOT / "tests/fixtures/commonmark").glob("*.md"))


# Documented in docs/commonmark.md. Expected text is our output for the body.
DIFFERENCES = {
    "```\nopen fence\n": "<pre><code>open fence</code></pre>\n",
    "<style>\nopen\n": "<style>\nopen\n",
    "- item\n<b>\n": "<ul>\n<li>item <b></li>\n</ul>\n",
    "-     code\n\n- loose\n": (
        "<ul>\n<li><pre><code>code</code></pre></li>\n<li><p>loose</p></li>\n</ul>\n"
    ),
    "one\rtwo": "<p>one two</p>\n",
    "``` a\\`b\n": "<p>``` a`b</p>\n",
    "![![alt](inner)](outer)\n": '<p><img src="outer" alt="alt" /></p>\n',
}


def convert(source, *args):
    # An empty environment leaves no PATH on which to find Pandoc.
    return subprocess.check_output([CLI, "--from-commonmark", *args], input=source, env={})


def pandoc(source, *args):
    return subprocess.check_output(["pandoc", *args], input=source)


class StandaloneReader(unittest.TestCase):
    def test_stored_documents(self):
        self.assertTrue(SOURCES)
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                expected = source.with_suffix(".json").read_bytes()
                self.assertEqual(
                    structural_json(convert(source.read_bytes())), structural_json(expected)
                )

    def test_stored_fragments(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                expected = source.with_suffix(".html").read_bytes()
                if expected == b"\n":
                    expected = b""  # Pandoc ends an empty fragment with a newline.
                for flags in (["--from-commonmark", "--html"], ["--html", "--from-commonmark"]):
                    html = subprocess.check_output([CLI, *flags], input=source.read_bytes(), env={})
                    self.assertEqual(html.decode(), expected.decode())

    def assert_rejected(self, source, diagnostic, *args):
        result = subprocess.run(
            [CLI, "--from-commonmark", *args], input=source, capture_output=True, env={}
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(diagnostic, result.stderr)

    def test_unknown_option(self):
        self.assert_rejected(b"text", b"--htm", "--htm")

    def test_intentional_differences_from_pandoc(self):
        for source, expected in DIFFERENCES.items():
            with self.subTest(source=source):
                self.assertEqual(convert(source.encode(), "--html").decode(), expected)

    def test_null_characters_are_replaced(self):
        html = convert(b"a\0b `c\0`\n\n\0) no list\n\n2) list\n", "--html")
        self.assertEqual(html.decode(), (
            "<p>a\ufffdb <code>c\ufffd</code></p>\n<p>\ufffd) no list</p>\n"
            '<ol start="2" type="1">\n<li>list</li>\n</ol>\n'
        ))

    def test_invalid_utf8(self):
        self.assert_rejected(b"ok \xff", b"UTF-8 at byte 3")


class PandocReference(unittest.TestCase):
    def test_documents_match_the_commonmark_reader(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                expected = structural_json(source.with_suffix(".json").read_bytes())
                reference = pandoc(source.read_bytes(), "-f", "commonmark", "--preserve-tabs", "-t", "json")
                self.assertEqual(structural_json(reference), expected)

    def test_documented_differences_still_differ(self):
        for source in DIFFERENCES:
            with self.subTest(source=source):
                reference = pandoc(source.encode(), "-f", "commonmark", "--preserve-tabs", "-t", "json")
                self.assertNotEqual(json.loads(convert(source.encode())), json.loads(reference))

    def test_fragments_match_the_html5_writer(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                expected = source.with_suffix(".html").read_bytes()
                reference = pandoc(
                    source.read_bytes(), "-f", "commonmark", "--preserve-tabs",
                    "-t", "html5", "--wrap=none", "--syntax-highlighting=none",
                )
                self.assertEqual(reference.decode(), expected.decode())

    def test_pandoc_accepts_generated_json(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                generated = convert(source.read_bytes())
                reread = pandoc(generated, "-f", "json", "-t", "json")
                self.assertEqual(json.loads(reread), json.loads(generated))


if __name__ == "__main__":
    unittest.main()
