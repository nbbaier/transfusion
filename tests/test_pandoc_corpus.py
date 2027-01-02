"""Read Pandoc's own Markdown tests and compare with the JSON Pandoc 3.15 gave.

The corpus under `tests/fixtures/pandoc-markdown` is built by
`tools/pandoc_markdown_corpus.py`. These tests need no Pandoc. With
Pandoc on the `PATH`, the stored JSON is also checked against it.
"""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = str(ROOT / "transfusion")
CORPUS = ROOT / "tests/fixtures/pandoc-markdown"
STORED = json.loads((CORPUS / "commands.json").read_text(encoding="utf-8"))

sys.path.insert(0, str(ROOT / "tools"))

import fuzz_markdown  # noqa: E402

# The cases Transfusion reads differently, by Pandoc's test file and the
# number of the case in it. Each is a difference that docs/markdown.md
# lists, under the name given here.
DIFFERENT = {
    ("11253.md", 1): r"\ifstrequal is not evaluated",
    ("11253.md", 2): r"\ifstrequal takes its arguments as any command does",
    ("4442.md", 1): r"\xspace is not evaluated",
    ("5845.md", 1): "a macro parameter outside a definition",
    ("5845.md", 2): "a macro parameter outside a definition",
}

# The repository's own documents, which are Pandoc Markdown too.
OWN = sorted(
    path for pattern in ("*.md", "docs/*.md", "docs/agents/*.md", "html5/README.md", "data/templates/README.md", "tests/fixtures/README.md")
    for path in ROOT.glob(pattern)
)


def options(form, columns):
    return ["-f", form, "-t", "json"] + ([f"--columns={columns}"] if columns else [])


class PandocCorpus(unittest.TestCase):
    def test_documents(self):
        self.assertEqual(len(STORED["documents"]), 8)
        for document in STORED["documents"]:
            with self.subTest(file=document["file"]):
                source = CORPUS / document["file"]
                result = subprocess.run([CLI, *options("markdown", document["columns"]), str(source)], capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), json.loads(source.with_name(source.name + ".json").read_text(encoding="utf-8")))

    def test_command_cases(self):
        self.assertEqual(len(STORED["cases"]), 722)
        different = set()
        for case in STORED["cases"]:
            key = (case["file"], case["number"])
            result = subprocess.run([CLI, *options(case["format"], case["columns"])], input=case["input"].encode(), capture_output=True)
            if key in DIFFERENT:
                # A listed difference that has gone is to be taken off the list.
                if result.returncode != 0 or json.loads(result.stdout) != case["expected"]:
                    different.add(key)
                continue
            with self.subTest(file=case["file"], number=case["number"]):
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), case["expected"])
        self.assertEqual(different, set(DIFFERENT))

    def test_cases_left_out_need_an_extension_that_is_off(self):
        self.assertEqual(len(STORED["left_out"]), 25)
        for case in STORED["left_out"]:
            with self.subTest(file=case["file"], number=case["number"]):
                result = subprocess.run([CLI, "-f", case["format"], "-t", "json"], input=b"a\n", capture_output=True)
                self.assertEqual(result.returncode, 23)
                self.assertIn(b"is not supported yet", result.stderr)

    @unittest.skipUnless(shutil.which("pandoc"), "needs Pandoc 3.15")
    def test_references_match_pandoc(self):
        for document in STORED["documents"]:
            with self.subTest(file=document["file"]):
                source = CORPUS / document["file"]
                result = subprocess.run(["pandoc", *options("markdown", document["columns"]), str(source)], capture_output=True, check=True)
                self.assertEqual(json.loads(result.stdout), json.loads(source.with_name(source.name + ".json").read_text(encoding="utf-8")))
        for case in STORED["cases"]:
            with self.subTest(file=case["file"], number=case["number"]):
                result = subprocess.run(["pandoc", *options(case["format"], case["columns"])], input=case["input"].encode(), capture_output=True, check=True)
                self.assertEqual(json.loads(result.stdout), case["expected"])

    @unittest.skipUnless(shutil.which("pandoc"), "needs Pandoc 3.15")
    def test_own_documents_match_pandoc(self):
        self.assertGreaterEqual(len(OWN), 20)
        for source in OWN:
            with self.subTest(file=str(source.relative_to(ROOT))):
                ours = subprocess.run([CLI, "-t", "json", str(source)], capture_output=True)
                theirs = subprocess.run(["pandoc", "-t", "json", str(source)], capture_output=True, check=True)
                self.assertEqual(ours.returncode, 0, ours.stderr)
                self.assertEqual(json.loads(ours.stdout), json.loads(theirs.stdout))

    def test_damaged_input_is_read(self):
        failures, _ = fuzz_markdown.run(count=1500, seed=20270102, seconds=20)
        self.assertEqual([(number, problem) for number, problem, _ in failures], [])


if __name__ == "__main__":
    unittest.main()
