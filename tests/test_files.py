"""Read input files and write output files as Pandoc does."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TRANSFUSION = str(ROOT / "transfusion")
FIXTURES = ROOT / "tests/fixtures"
PANDOC = shutil.which("pandoc")

FILES = {
    "tea.md": "- tea",
    "milk.md": "- milk\n",
    "word.md": "word",
    "more.markdown": "more\n\n\n",
    "break.md": "hard  \n",
    "code.md": "```\ncode",
    "empty.md": "",
    "use.md": "[menu] and\n",
    "define.md": "[menu]: /menu\n",
    "notes.unknown": "*plain*\n",
}

# Each set of inputs is read in order as one document.
INPUTS = [
    ["tea.md"],
    ["tea.md", "milk.md"],
    ["word.md", "more.markdown", "word.md"],
    ["break.md", "word.md"],
    ["code.md", "word.md"],
    ["empty.md", "word.md", "empty.md", "tea.md"],
    ["use.md", "define.md"],
    ["word.md", "-", "tea.md"],
    ["headings.json"],
    ["headings.json", "metadata.json", "headings.json"],
]


class Files(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        for name, text in FILES.items():
            (self.directory / name).write_text(text, encoding="utf-8")
        for name in ("headings.json", "metadata.json"):
            shutil.copy(FIXTURES / name, self.directory / name)

    def run_tool(self, program, *arguments, env=None):
        return subprocess.run(
            [program, *arguments], input=b"piped\n", capture_output=True, cwd=self.directory, env=env
        )

    def convert(self, *arguments):
        """Run Transfusion with no other program on the path."""
        result = self.run_tool(TRANSFUSION, *arguments, env={})
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return result


class InputAndOutputFiles(Files):
    def test_several_files_in_order(self):
        self.convert("tea.md", "word.md", "-o", "out.html")
        self.assertEqual(
            (self.directory / "out.html").read_text(), "<ul>\n<li>tea</li>\n</ul>\n<p>word</p>\n"
        )

    def test_standard_streams(self):
        result = self.convert("word.md", "-", "-o", "-")
        self.assertEqual(result.stdout, b"<p>word</p>\n<p>piped</p>\n")

    def test_byte_order_marks_are_dropped(self):
        for name, text in (("a.md", "# a\n"), ("b.md", "# b\n")):
            (self.directory / name).write_text("\ufeff" + text, encoding="utf-8")
        result = self.convert("a.md", "b.md")
        self.assertEqual(result.stdout, b'<h1 id="a">a</h1>\n<h1 id="b">b</h1>\n')
        document = (self.directory / "headings.json").read_bytes()
        (self.directory / "marked.json").write_bytes(b"\xef\xbb\xbf" + document)
        for inputs in (["marked.json"], ["marked.json", "marked.json"]):
            with self.subTest(inputs=inputs):
                unmarked = ["headings.json"] * len(inputs)
                self.assertEqual(self.convert(*inputs).stdout, self.convert(*unmarked).stdout)

    def test_standard_input_alone(self):
        # `-` is an input, not the format name that Pandoc passes to a filter.
        self.assertEqual(self.convert("-").stdout, b"<p>piped</p>\n")

    def test_every_json_input_needs_a_supported_version(self):
        old = json.loads((FIXTURES / "headings.json").read_text())
        old["pandoc-api-version"] = [1, 23]
        (self.directory / "old.json").write_text(json.dumps(old))
        for inputs in (["old.json", "headings.json"], ["headings.json", "old.json"]):
            with self.subTest(inputs=inputs):
                result = self.run_tool(TRANSFUSION, *inputs, "-t", "json", env={})
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"[1,23]", result.stderr)

    def test_output_directory_is_created(self):
        self.convert("word.md", "--output=new/place/out.typ")
        self.assertEqual((self.directory / "new/place/out.typ").read_text(), "word\n")

    def test_format_from_extension(self):
        for name, expected in [
            ("out.html", "<p>word</p>\n"),
            ("out.htm", "<p>word</p>\n"),
            ("out.TEX", "word\n"),
            ("out.latex", "word\n"),
            ("out.ltx", "word\n"),
            ("out.typ", "word\n"),
        ]:
            with self.subTest(output=name):
                self.convert("word.md", "-o", name)
                self.assertEqual((self.directory / name).read_text(), expected)
        self.convert("word.md", "-o", "out.json")
        self.assertIn('"pandoc-api-version":[1,24]', (self.directory / "out.json").read_text())
        self.assertIn(b"<h1", self.convert("headings.json", "-o", "-").stdout)

    def test_options_win_over_extensions(self):
        self.convert("-f", "commonmark", "-t", "latex", "notes.unknown", "-o", "out.html")
        self.assertEqual((self.directory / "out.html").read_text(), "\\emph{plain}\n")

    def test_unknown_extensions_fall_back(self):
        result = self.convert("notes.unknown", "-o", "out.xyz")
        self.assertEqual((self.directory / "out.xyz").read_text(), "<p><em>plain</em></p>\n")
        self.assertIn(b"Could not deduce format from file extension .unknown\n  Defaulting to markdown", result.stderr)
        self.assertIn(b"Could not deduce format from file extension .xyz\n  Defaulting to html", result.stderr)

    def test_template_names_the_files(self):
        (self.directory / "t.html").write_text("$for(sourcefile)$$it$ $endfor$> $outputfile$\n")
        self.convert("tea.md", "word.md", "--template", "t.html", "-o", "out.html")
        self.assertEqual((self.directory / "out.html").read_text(), "tea.md word.md > out.html\n")

    def test_missing_input(self):
        result = self.run_tool(TRANSFUSION, "word.md", "absent.md", "-o", "out.html")
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"absent.md", result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertFalse((self.directory / "out.html").exists())

    def test_unwritable_output(self):
        result = self.run_tool(TRANSFUSION, "word.md", "-o", "word.md/out.html")
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"word.md/out.html", result.stderr)
        self.assertEqual(result.stdout, b"")

    def test_formats_not_read_or_written_yet(self):
        for arguments, message in [
            (["paper.tex"], b"Cannot read latex yet: paper.tex"),
            (["word.md", "-o", "out.md"], b"Cannot write markdown yet: out.md"),
        ]:
            with self.subTest(arguments=arguments):
                result = self.run_tool(TRANSFUSION, *arguments)
                self.assertEqual(result.returncode, 22 if "-o" in arguments else 21)
                self.assertIn(message, result.stderr)
                self.assertEqual(result.stdout, b"")

    def test_filter_argument_is_not_a_file(self):
        document = (FIXTURES / "headings.json").read_bytes()
        for target in ("html", "latex", "docx"):
            with self.subTest(target=target):
                result = subprocess.run([TRANSFUSION, target], input=document, capture_output=True, cwd=self.directory)
                self.assertEqual(result.returncode, 0, result.stderr.decode())
                self.assertTrue(result.stdout.startswith(b'{"pandoc-api-version"'))


@unittest.skipUnless(PANDOC, "pandoc is not installed")
class PandocReference(Files):
    def test_inputs_join_as_in_pandoc(self):
        for inputs in INPUTS:
            for target in ("html", "latex", "typst", "json"):
                with self.subTest(inputs=inputs, target=target):
                    # Pandoc reads .md as its own Markdown, which is not read yet.
                    source = [] if inputs[0].endswith(".json") else ["-f", "gfm"]
                    ours = self.convert("--wrap=none", *source, "-t", target, *inputs)
                    theirs = self.run_tool(PANDOC, "--wrap=none", *source, "-t", target, *inputs)
                    if target == "json":
                        self.assertEqual(json.loads(ours.stdout), json.loads(theirs.stdout))
                    else:
                        self.assertEqual(ours.stdout, theirs.stdout)

    def test_extensions_choose_the_same_format(self):
        for name in ("out.html", "out.htm", "out.tex", "out.latex", "out.ltx", "out.typ", "out.json", "out.xyz"):
            with self.subTest(output=name):
                self.convert("--wrap=none", "headings.json", "-o", name)
                ours = (self.directory / name).read_bytes()
                self.run_tool(PANDOC, "--wrap=none", "--syntax-highlighting=none", "headings.json", "-o", name)
                self.assertEqual(ours.strip(), (self.directory / name).read_bytes().strip())


if __name__ == "__main__":
    unittest.main()
