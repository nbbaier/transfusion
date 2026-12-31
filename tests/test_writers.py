"""Write LaTeX and Typst without Pandoc, then check the stored references against Pandoc 3.15."""

import json
import subprocess
import unittest

from spec_examples import load
from writer_fixtures import FORMATS, ROOT, SOURCES, pandoc, stored


CLI = str(ROOT / "transfusion")
SPECIFICATIONS = ("commonmark-0.31.2", "gfm-0.29")

# Documented in docs/latex.md and docs/typst.md. Expected text is our output.
DIFFERENCES = {
    "latex": {
        "```\n\\end{verbatim}\n```\n": "\\begin{verbatim}\n\\end{verbatim}\n\\end{verbatim}\n",
    },
    "typst": {
        "![](data:image/png;base64,AAAA)\n": '#box(image("data:image/png;base64,AAAA"))\n',
        "$x^2$\n": '#raw(lang: "latex", "x^2")\n',
    },
}


def convert(source, to, reader="json"):
    # An empty environment leaves no PATH on which to find Pandoc.
    return subprocess.check_output([CLI, "-f", reader, "-t", to, "--wrap=none"], input=source, env={})


def cases():
    for to in FORMATS:
        for source in SOURCES:
            yield to, source


def specification_document(name):
    """Every example of a specification as one document, an example to a division."""
    blocks = [
        {"t": "Div", "c": [["", [], []], example["pandoc"]["blocks"]]} for example in load(name)
    ]
    document = {"pandoc-api-version": [1, 24], "meta": {}, "blocks": blocks}
    return json.dumps(document).encode()


class StandaloneWriter(unittest.TestCase):
    def test_stored_output(self):
        for to, source in cases():
            with self.subTest(to=to, fixture=source.name):
                self.assertEqual(
                    convert(source.read_bytes(), to).decode(), stored(source, to).read_text()
                )

    def test_markdown_input(self):
        source = b"# Tea *time*\n\n- [x] steep\n\n| a |\n|--:|\n| 1 |\n"
        expected = {
            "latex": (
                "\\section{\\texorpdfstring{Tea \\emph{time}}{Tea time}}\\label{tea-time}\n\n"
                "\\begin{itemize}\n\\tightlist\n\\item[$\\boxtimes$]\n  steep\n\\end{itemize}\n\n"
                "{\\def\\LTcaptype{none} % do not increment counter\n\\begin{longtable}[]{@{}r@{}}\n\\toprule\\noalign{}\na \\\\\n\\midrule\\noalign{}\n"
                "\\endhead\n\\bottomrule\\noalign{}\n\\endlastfoot\n1 \\\\\n\\end{longtable}\n}\n"
            ),
            "typst": (
                "= Tea #emph[time]\n<tea-time>\n- ☒ steep\n\n"
                "#figure(\n  align(center)[#table(\n    columns: 1,\n    align: (right,),\n"
                "    table.header([a],),\n    table.hline(),\n    [1],\n  )]\n  , kind: table\n  )\n"
            ),
        }
        for to in FORMATS:
            with self.subTest(to=to):
                self.assertEqual(convert(source, to, "gfm").decode(), expected[to])

    def test_empty_document(self):
        document = b'{"pandoc-api-version":[1,24],"meta":{},"blocks":[]}'
        for to in FORMATS:
            with self.subTest(to=to):
                self.assertEqual(convert(document, to), b"\n")


class PandocReference(unittest.TestCase):
    def test_stored_output_matches_pandoc(self):
        for to, source in cases():
            with self.subTest(to=to, fixture=source.name):
                self.assertEqual(
                    stored(source, to).read_text(), pandoc(source.read_bytes(), to).decode()
                )

    def test_markdown_fixtures(self):
        for dialect in ("commonmark", "gfm"):
            for source in sorted((ROOT / "tests/fixtures" / dialect).glob("*.md")):
                for to in FORMATS:
                    with self.subTest(dialect=dialect, fixture=source.name, to=to):
                        reference = subprocess.check_output(
                            ["pandoc", "-f", dialect, "--preserve-tabs", "-t", to, *FORMATS[to][1]],
                            input=source.read_bytes(),
                        )
                        self.assertEqual(
                            convert(source.read_bytes(), to, dialect).decode(), reference.decode()
                        )

    def test_specification_examples(self):
        for name in SPECIFICATIONS:
            document = specification_document(name)
            for to in FORMATS:
                with self.subTest(specification=name, to=to):
                    self.assertEqual(convert(document, to).decode(), pandoc(document, to).decode())

    def test_documented_differences(self):
        for to, table in DIFFERENCES.items():
            for source, expected in table.items():
                with self.subTest(to=to, source=source):
                    document = subprocess.check_output(
                        ["pandoc", "-f", "markdown", "-t", "json"], input=source.encode()
                    )
                    self.assertEqual(convert(document, to).decode(), expected)
                    reference = subprocess.check_output(
                        ["pandoc", "-f", "json", "-t", to, *FORMATS[to][1]], input=document
                    )
                    self.assertNotEqual(reference.decode(), expected)


if __name__ == "__main__":
    unittest.main()
