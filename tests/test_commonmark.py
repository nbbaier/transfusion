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

    def test_pandoc_accepts_generated_json(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                generated = convert(source.read_bytes())
                reread = pandoc(generated, "-f", "json", "-t", "json")
                self.assertEqual(json.loads(reread), json.loads(generated))


if __name__ == "__main__":
    unittest.main()
