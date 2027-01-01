"""Wrap lines as Pandoc 3.15 does, with its --wrap and --columns options."""

import shutil
import subprocess
import unittest

from test_templates import HTML_SOURCES, flat_specification_document
from test_writers import SPECIFICATIONS, specification_document
from wrap_fixtures import DOCUMENT, FORMATS, MODES, ROOT, arguments, pandoc, stored
from writer_fixtures import SOURCES, reference_input


CLI = str(ROOT / "transfusion")
PANDOC = shutil.which("pandoc")


def convert(mode, to, document):
    # An empty environment leaves no PATH on which to find Pandoc.
    return subprocess.check_output([CLI, *arguments(mode, to)], input=document, env={})


class StandaloneWrapping(unittest.TestCase):
    def test_stored_output(self):
        for mode in MODES:
            for to in FORMATS:
                with self.subTest(mode=mode, to=to):
                    self.assertEqual(
                        convert(mode, to, DOCUMENT.read_bytes()).decode(), stored(mode, to).read_text()
                    )

    def test_columns_must_be_a_number(self):
        for value in ("0", "wide", "-3", ""):
            with self.subTest(value=value):
                result = subprocess.run(
                    [CLI, "-t", "html", f"--columns={value}"], input=DOCUMENT.read_bytes(), capture_output=True
                )
                self.assertEqual(result.returncode, 6)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"Argument of --columns must be a number greater than 0", result.stderr)


@unittest.skipUnless(PANDOC, "pandoc is not installed")
class PandocReference(unittest.TestCase):
    def test_stored_output_matches_pandoc(self):
        for mode in MODES:
            for to in FORMATS:
                with self.subTest(mode=mode, to=to):
                    self.assertEqual(stored(mode, to).read_text(), pandoc(mode, to).decode())

    def compare(self, to, document):
        for mode in MODES:
            with self.subTest(mode=mode):
                self.assertEqual(
                    convert(mode, to, document).decode(),
                    pandoc(mode, to, reference_input(document, to)).decode(),
                )

    def test_writer_fixtures(self):
        for to in FORMATS:
            # The HTML writer does not match Pandoc on the other fixtures yet.
            for source in HTML_SOURCES if to == "html" else SOURCES:
                with self.subTest(to=to, fixture=source.name):
                    self.compare(to, source.read_bytes())

    def test_specification_examples(self):
        for name in SPECIFICATIONS:
            for to in FORMATS:
                with self.subTest(specification=name, to=to):
                    document = flat_specification_document if to == "html" else specification_document
                    self.compare(to, document(name))


if __name__ == "__main__":
    unittest.main()
