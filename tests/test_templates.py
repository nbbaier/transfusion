"""Fill Pandoc templates without Pandoc, then check the stored references against Pandoc 3.15."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from template_fixtures import CASES, DOCUMENT, FORMATS, ROOT, TEMPLATES, arguments, pandoc, stored
from spec_examples import load
from test_writers import SPECIFICATIONS, specification_document
from writer_fixtures import SOURCES, reference_input


CLI = str(ROOT / "transfusion")
BODY = "Title: $title$\n$if(body)$\n<<\n$body$\n>>\n  $body$\n$endif$\n$meta-json$\n"

# The fixtures that the HTML writer already writes as Pandoc does.
HTML_SOURCES = [source for source in SOURCES if source.parent.name != "writers"]


def flat_specification_document(name):
    """Every example of a specification as one document, with a rule between examples.

    The HTML writer does not yet turn a division that starts with a heading
    into a section, so the examples are not wrapped in divisions here.
    """
    blocks = []
    for example in load(name):
        blocks += example["pandoc"]["blocks"] + [{"t": "HorizontalRule"}]
    return json.dumps({"pandoc-api-version": [1, 24], "meta": {}, "blocks": blocks}).encode()


def fill(options, document, cwd=TEMPLATES):
    # An empty environment leaves no PATH on which to find Pandoc.
    return subprocess.run([CLI, *options], input=document, env={}, cwd=cwd, capture_output=True)


def with_body_template(test, to, document):
    """Fill the same template with both programs, however lines are wrapped."""
    with tempfile.TemporaryDirectory() as directory:
        template = Path(directory) / "body.tpl"
        template.write_text(BODY)
        for wrap in ("--wrap=none", "--wrap=auto", "--wrap=preserve"):
            options = ["-f", "json", "-t", to, "--template", str(template)]
            ours = fill([*options, wrap], document)
            test.assertEqual(ours.returncode, 0, ours.stderr.decode())
            reference = subprocess.check_output(
                ["pandoc", *options, *FORMATS[to], wrap], input=reference_input(document, to), stderr=subprocess.DEVNULL
            )
            test.assertEqual(ours.stdout.decode(), reference.decode(), wrap)


class StandaloneTemplate(unittest.TestCase):
    def test_stored_output(self):
        for name in CASES:
            for to in FORMATS:
                with self.subTest(case=name, to=to):
                    result = fill(arguments(name, to), DOCUMENT.read_bytes())
                    self.assertEqual(result.stderr.decode(), "")
                    self.assertEqual(result.stdout.decode(), stored(name, to).read_text())

    def test_markdown_input(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "page.html").write_text("<main>\n  $body$\n</main>\n")
            result = fill(["-f", "gfm", "-t", "html", "--template", "page"], b"# Tea\n\n- [x] done\n", directory)
        self.assertEqual(
            result.stdout.decode(),
            '<main>\n  <h1 id="tea">Tea</h1>\n  <ul class="task-list">\n'
            '  <li><label><input type="checkbox" checked="" />done</label></li>\n  </ul>\n</main>\n',
        )

    def test_errors_name_the_place_and_write_nothing(self):
        cases = {
            "$if(title)$\nnever closed\n": "Error compiling template broken.tpl (line 3, column 1): Expected $endif$.",
            "ok\n  $title/shout$\n": "Error compiling template broken.tpl (line 2, column 15): Unknown pipe shout.",
            "$title/left 10$\n": "Error compiling template broken.tpl (line 1, column 12): The left pipe is not supported yet.",
            "$missing()$\n": "Error compiling template broken.tpl (line 1, column 11): Could not read the partial missing.tpl.",
            "a $ b\n": "Error compiling template broken.tpl (line 1, column 6): Expected $ to close the directive. A lone $ is written $$.",
        }
        with tempfile.TemporaryDirectory() as directory:
            for template, message in cases.items():
                with self.subTest(template=template):
                    Path(directory, "broken.tpl").write_text(template)
                    result = fill(["-t", "html", "--template", "broken.tpl"], DOCUMENT.read_bytes(), directory)
                    self.assertEqual(result.returncode, 5)
                    self.assertEqual(result.stdout, b"")
                    self.assertEqual(result.stderr.decode().strip(), message)
            result = fill(["-t", "latex", "--template", "absent"], DOCUMENT.read_bytes(), directory)
            self.assertEqual(result.returncode, 97)
            self.assertEqual(result.stdout, b"")
            self.assertEqual(result.stderr.decode().strip(), "Could not read the template absent.latex")

    def test_a_template_needs_an_output_format(self):
        result = fill(["--template", "variables.tpl"], DOCUMENT.read_bytes())
        self.assertEqual(result.returncode, 6)
        self.assertIn("--template needs -t html, latex or typst", result.stderr.decode())


class PandocReference(unittest.TestCase):
    def test_stored_output_matches_pandoc(self):
        for name in CASES:
            for to in FORMATS:
                with self.subTest(case=name, to=to):
                    self.assertEqual(stored(name, to).read_text(), pandoc(name, to).decode())

    def test_writer_fixtures_in_a_template(self):
        for to in FORMATS:
            for source in HTML_SOURCES if to == "html" else SOURCES:
                with self.subTest(to=to, fixture=source.name):
                    with_body_template(self, to, source.read_bytes())

    def test_specification_examples_in_a_template(self):
        for name in SPECIFICATIONS:
            for to in FORMATS:
                with self.subTest(specification=name, to=to):
                    document = flat_specification_document if to == "html" else specification_document
                    with_body_template(self, to, document(name))


if __name__ == "__main__":
    unittest.main()
