"""Read CommonMark without Pandoc, then check the stored references against Pandoc 3.15."""

import json
from pathlib import Path
import subprocess
import unittest

from pandoc_json import structural_json


ROOT = Path(__file__).resolve().parents[1]
CLI = str(ROOT / "transfusion")
SOURCES = sorted((ROOT / "tests/fixtures/commonmark").glob("*.md"))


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

    def test_unknown_option(self):
        result = subprocess.run(
            [CLI, "--from-commonmark", "--htm"], input=b"text", capture_output=True, env={}
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"--htm", result.stderr)

    def test_intentional_differences_from_pandoc(self):
        # Each case is documented in docs/commonmark.md and follows the CommonMark spec.
        for source, expected in {
            "```\nopen fence\n": "<pre><code>open fence</code></pre>\n",
            "- item\n<b>lazy</b>\n": "<ul>\n<li>item <b>lazy</b></li>\n</ul>\n",
            "-     code\n\n- loose\n": (
                "<ul>\n<li><pre><code>code</code></pre></li>\n<li><p>loose</p></li>\n</ul>\n"
            ),
            "![![alt](inner)](outer)\n": '<p><img src="outer" alt="alt" /></p>\n',
        }.items():
            with self.subTest(source=source):
                self.assertEqual(convert(source.encode(), "--html").decode(), expected)

    def test_null_characters_are_replaced(self):
        html = convert(b"a\0b `c\0`\n\n\0) no list\n\n2) list\n", "--html")
        self.assertEqual(html.decode(), (
            "<p>a\ufffdb <code>c\ufffd</code></p>\n<p>\ufffd) no list</p>\n"
            '<ol start="2" type="1">\n<li>list</li>\n</ol>\n'
        ))

    def test_invalid_utf8(self):
        result = subprocess.run(
            [CLI, "--from-commonmark"], input=b"ok \xff", capture_output=True, env={}
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"UTF-8 at byte 3", result.stderr)


class PandocReference(unittest.TestCase):
    def test_documents_match_the_commonmark_reader(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                expected = structural_json(source.with_suffix(".json").read_bytes())
                reference = pandoc(source.read_bytes(), "-f", "commonmark", "--preserve-tabs", "-t", "json")
                self.assertEqual(structural_json(reference), expected)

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
