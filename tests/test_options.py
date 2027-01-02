"""Answer options and failures with Pandoc's exit codes."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TRANSFUSION = str(ROOT / "transfusion")
PANDOC = shutil.which("pandoc")
DOCUMENT = b'{"pandoc-api-version":[1,24],"meta":{},"blocks":[{"t":"Para","c":[{"t":"Str","c":"tea"}]}]}'
HINT = "Try transfusion --help for more information."

# Arguments, the exit code Pandoc documents for the failure, and the message.
FAILURES = [
    (["--nope"], 6, f"Unknown option --nope.\n{HINT}"),
    (["-Z"], 6, f"Unknown option -Z.\n{HINT}"),
    (["--listings"], 6, f"Option --listings is not supported yet.\n{HINT}"),
    (["-C"], 6, f"Option -C is not supported yet.\n{HINT}"),
    (["--lua-filter=x.lua"], 6, f"Option --lua-filter is not supported yet.\n{HINT}"),
    (["--from"], 6, f"Option --from requires an argument.\n{HINT}"),
    (["--quiet=yes"], 6, f"Option --quiet does not allow an argument.\n{HINT}"),
    (["--wrap=bad"], 6, f"--wrap must be auto, none, or preserve\n{HINT}"),
    (["-f", "nope"], 21, "Unknown input format 'nope'"),
    (["-f", "rst"], 21, "Cannot read rst yet."),
    (["-t", "nope"], 22, "Unknown output format 'nope'"),
    (["-t", "docx"], 22, "Cannot write docx yet."),
    (["-f", "gfm+smart"], 23, "Switching the extension 'smart' on for gfm is not supported yet."),
    (["absent.json"], 1, "absent.json: does not exist or cannot be read"),
    (["-o", "tea.json/out.html"], 1, "tea.json/out.html: cannot be written"),
    (["-t", "html", "--template", "absent"], 97, "Could not read the template absent.html"),
    (["-t", "html", "--template", "broken.html"], 5, "Error compiling template broken.html (line 3, column 1): Expected $endif$."),
    (["--fail-if-warnings", "tea.unknown", "-t", "html"], 3, "Failing because there were warnings."),
]


class Workspace(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        (self.directory / "tea.json").write_bytes(DOCUMENT)
        (self.directory / "tea.unknown").write_text("tea\n")
        (self.directory / "broken.html").write_text("$if(x)$\nopen\n")

    def run_tool(self, *arguments, source=DOCUMENT, program=TRANSFUSION):
        return subprocess.run([program, *arguments], input=source, capture_output=True, cwd=self.directory)


class Options(Workspace):
    def test_failures_exit_as_pandoc_does(self):
        for arguments, code, message in FAILURES:
            with self.subTest(arguments=arguments):
                result = self.run_tool(*arguments)
                self.assertEqual(result.returncode, code)
                self.assertEqual(result.stdout, b"")
                self.assertTrue(result.stderr.decode().strip().endswith(message), result.stderr.decode())
        self.assertEqual(sorted(path.name for path in self.directory.iterdir()), ["broken.html", "tea.json", "tea.unknown"])

    def test_invalid_input(self):
        for arguments, source, code, message in [
            ([], b"{", 64, b"JSON parse error at byte 1: expected a JSON value\n"),
            ([], DOCUMENT.replace(b"24", b"23"), 64, b"JSON parse error: unsupported pandoc-api-version [1,23]. Expected [1,24].\n"),
            (["-f", "gfm"], b"\xff", 92, b"Input is not valid UTF-8 at byte 0.\n"),
        ]:
            with self.subTest(source=source[:20]):
                result = self.run_tool(*arguments, source=source)
                self.assertEqual((result.returncode, result.stdout, result.stderr), (code, b"", message))

    def test_version(self):
        for option in ("-v", "--version"):
            result = self.run_tool(option)
            self.assertEqual(result.returncode, 0)
            self.assertRegex(result.stdout.decode(), r"\Atransfusion \d+\.\d+\.\d+\n")
            self.assertIn("Pandoc 3.15", result.stdout.decode())

    def test_format_lists(self):
        self.assertEqual(self.run_tool("--list-input-formats").stdout, b"commonmark\ngfm\nhtml\njson\nmarkdown\n")
        self.assertEqual(self.run_tool("--list-output-formats").stdout, b"html\nhtml5\njson\nlatex\ntypst\n")

    def test_listed_formats_work(self):
        for name in self.run_tool("--list-input-formats").stdout.decode().split():
            source = {"json": DOCUMENT, "html": b"<p>tea</p>\n"}.get(name, b"tea\n")
            self.assertEqual(self.run_tool("-f", name, "-t", "html", source=source).stdout, b"<p>tea</p>\n")
        for name in self.run_tool("--list-output-formats").stdout.decode().split():
            self.assertEqual(self.run_tool("-t", name).returncode, 0)

    def test_help_lists_the_options_that_work(self):
        result = self.run_tool("--help")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, self.run_tool("-h").stdout)
        listed = set(re.findall(r"(?<![\w-])--?[A-Za-z][\w-]*", result.stdout.decode()))
        self.assertIn("--template", listed)
        for option in sorted(listed):
            with self.subTest(option=option):
                value = [] if re.search(rf"{option}\b(?![ =\[])|{option}\[", result.stdout.decode()) else ["none"]
                answer = self.run_tool(option, *value, source=b"")
                self.assertNotIn(b"Unknown option", answer.stderr)
                self.assertNotIn(b"not supported yet", answer.stderr)

    def test_option_spellings(self):
        for arguments in (
            ["-f", "gfm", "-t", "html"],
            ["-fgfm", "-thtml"],
            ["--from=gfm", "--to=html5"],
            ["--read", "gfm", "--write", "html"],
            ["-r", "gfm", "-w", "html", "--wrap=none", "--verbose"],
        ):
            with self.subTest(arguments=arguments):
                result = self.run_tool(*arguments, source=b"tea\n")
                self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"<p>tea</p>\n", b""))

    def test_warnings(self):
        warning = b"[WARNING] Could not deduce format from file extension .unknown\n  Defaulting to markdown\n"
        result = self.run_tool("tea.unknown", "-t", "html")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"<p>tea</p>\n", warning))
        result = self.run_tool("--quiet", "tea.unknown", "-t", "html")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"<p>tea</p>\n", b""))
        result = self.run_tool("--fail-if-warnings=false", "tea.unknown", "-t", "html")
        self.assertEqual(result.returncode, 0)
        result = self.run_tool("--fail-if-warnings", "tea.json", "-t", "html")
        self.assertEqual((result.returncode, result.stdout), (0, b"<p>tea</p>\n"))


@unittest.skipUnless(PANDOC, "pandoc is not installed")
class PandocReference(Workspace):
    def test_exit_codes_match(self):
        for arguments, code, _message in FAILURES:
            # Pandoc has the formats and options that Transfusion only names.
            if "not supported yet" in _message or _message.startswith("Cannot"):
                continue
            with self.subTest(arguments=arguments):
                self.assertEqual(self.run_tool(*arguments, program=PANDOC).returncode, code)
        self.assertEqual(self.run_tool("-f", "json", source=b"{", program=PANDOC).returncode, 64)


if __name__ == "__main__":
    unittest.main()
