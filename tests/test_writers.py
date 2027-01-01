"""Write HTML, LaTeX and Typst without Pandoc, then check the stored references against Pandoc 3.15."""

import json
import subprocess
import unittest

from spec_examples import load
from writer_fixtures import FORMATS, ROOT, SOURCES, pandoc, stored, writer_input


CLI = str(ROOT / "transfusion")
SPECIFICATIONS = ("commonmark-0.31.2", "gfm-0.29")

# Documented in docs/compatibility.md. Expected HTML is our output for
# these blocks.
def _note(*inlines):
    return {"t": "Note", "c": [{"t": "Para", "c": list(inlines)}]}


def _text(text):
    return {"t": "Str", "c": text}


def _para(*inlines):
    return [{"t": "Para", "c": list(inlines)}]


_FOOTNOTES = '<section id="footnotes" class="footnotes footnotes-end-of-document" role="doc-endnotes">\n<hr />\n<ol>\n'
_REF = '<a href="#fn{0}" class="footnote-ref" id="fnref{0}" role="doc-noteref"><sup>{0}</sup></a>'
_BACK = '<a href="#fnref{0}" class="footnote-back" role="doc-backlink">↩︎</a>'

HTML_DIFFERENCES = {
    "a note in a note": (
        _para(_note(_text("o"), _note(_text("i")))),
        "<p>" + _REF.format(1) + "</p>\n" + _FOOTNOTES
        + '<li id="fn1"><p>o' + _REF.format(2) + _BACK.format(1) + "</p></li>\n"
        + '<li id="fn2"><p>i' + _BACK.format(2) + "</p></li>\n</ol>\n</section>\n",
    ),
    "a note in a link": (
        _para({"t": "Link", "c": [["", [], []], [_text("a"), _note(_text("n"))], ["u", ""]]}),
        '<p><a href="u">a</a>' + _REF.format(1) + "</p>\n" + _FOOTNOTES
        + '<li id="fn1"><p>n' + _BACK.format(1) + "</p></li>\n</ol>\n</section>\n",
    ),
    "an identifier that a note would take": (
        _para({"t": "Span", "c": [["fn1", [], []], [_text("s")]]}, _note(_text("n"))),
        '<p><span id="fn1">s</span>' + _REF.format(1).replace("fn", "tf-fn") + "</p>\n"
        + _FOOTNOTES.replace("footnotes\"", "tf-footnotes\"", 1)
        + '<li id="tf-fn1"><p>n' + _BACK.format(1).replace("fn", "tf-fn") + "</p></li>\n</ol>\n</section>\n",
    ),
    "an attribute name that would break the tag": (
        _para({"t": "Span", "c": [["", [], [["a b", "1"], ["x>y", "2"], ["ok", "3"]]], [_text("s")]]}),
        '<p><span data-ok="3">s</span></p>\n',
    ),
    "a video": (
        _para({"t": "Image", "c": [["", [], []], [], ["v.mp4", ""]]}),
        '<p><img src="v.mp4" /></p>\n',
    ),
    "small capitals with another class": (
        _para({"t": "Span", "c": [["", ["smallcaps", "shout"], []], [_text("s")]]}),
        '<p><span class="smallcaps shout">s</span></p>\n',
    ),
    "a semicolon inside a style value": (
        [{"t": "Table", "c": [
            ["", [], []], [None, []], [[{"t": "AlignRight"}, {"t": "ColWidthDefault"}]], [["", [], []], []],
            [[["", [], []], 0, [], [[["", [], []], [[
                ["", [], [["style", "background: url('data:image/png;base64,AAAA'); color: red"]]],
                {"t": "AlignDefault"}, 1, 1, [{"t": "Plain", "c": [_text("x")]}],
            ]]]]]],
            [["", [], []], []],
        ]}],
        "<table>\n<tbody>\n<tr>\n"
        "<td style=\"text-align: right; background: url(&#39;data:image/png;base64,AAAA&#39;); color: red;\">x</td>\n"
        "</tr>\n</tbody>\n</table>\n",
    ),
    "a wrapper division": (
        [{"t": "Div", "c": [["w", [], [["wrapper", "1"]]], _para(_text("p"))]}],
        '<div id="w" data-wrapper="1">\n<p>p</p>\n</div>\n',
    ),
}


def document_of(blocks):
    return json.dumps({"pandoc-api-version": [1, 24], "meta": {}, "blocks": blocks}).encode()


# Formulas whose comment Pandoc lets swallow the closing delimiter, and our
# LaTeX for each. See docs/latex.md.
MATH_COMMENTS = {
    "x % a \\%": "\\(x % a \\%\n\\)\n",
    "x \\\\% c": "\\(x \\\\% c\n\\)\n",
}


def formula(source):
    block = {"t": "Para", "c": [{"t": "Math", "c": [{"t": "InlineMath"}, source]}]}
    return json.dumps({"pandoc-api-version": [1, 24], "meta": {}, "blocks": [block]}).encode()


# Documented in docs/latex.md and docs/typst.md. Expected text is our output.
DIFFERENCES = {
    "latex": {},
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
                    convert(writer_input(source.read_bytes(), to), to).decode(), stored(source, to).read_text()
                )

    def test_html_differences(self):
        for name, (blocks, expected) in HTML_DIFFERENCES.items():
            with self.subTest(name):
                self.assertEqual(convert(document_of(blocks), "html").decode(), expected)

    def test_markdown_input(self):
        source = b"# Tea *time*\n\n- [x] steep\n\n| a |\n|--:|\n| 1 |\n"
        expected = {
            "html": (
                '<h1 id="tea-time">Tea <em>time</em></h1>\n'
                '<ul class="task-list">\n<li><label><input type="checkbox" checked="" />steep</label></li>\n</ul>\n'
                '<table>\n<thead>\n<tr>\n<th style="text-align: right;">a</th>\n</tr>\n</thead>\n'
                '<tbody>\n<tr>\n<td style="text-align: right;">1</td>\n</tr>\n</tbody>\n</table>\n'
            ),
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

    def test_latex_refuses_code_that_ends_its_environment(self):
        # LaTeX would end the block early. Pandoc avoids it with highlighted output.
        code = {"t": "CodeBlock", "c": [["", [], []], "a\n\\end{verbatim}\nb"]}
        noted = {"t": "Para", "c": [{"t": "Note", "c": [{"t": "CodeBlock", "c": [["", [], []], "\\end{Verbatim}"]}]}]}
        for block, name in ((code, "verbatim"), (noted, "Verbatim")):
            with self.subTest(name):
                document = json.dumps({"pandoc-api-version": [1, 24], "meta": {}, "blocks": [block]}).encode()
                result = subprocess.run([CLI, "-t", "latex"], input=document, env={}, capture_output=True)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, b"")
                self.assertIn(f"\\end{{{name}}}", result.stderr.decode())
                self.assertEqual(subprocess.run([CLI, "-t", "html"], input=document, env={}, capture_output=True).returncode, 0)

    def test_math_comments_do_not_swallow_the_delimiter(self):
        for source, expected in MATH_COMMENTS.items():
            with self.subTest(source=source):
                self.assertEqual(convert(formula(source), "latex").decode(), expected)
        for source in ("a \\% b", "a \\\\\\% b"):
            with self.subTest(source=source):
                self.assertEqual(convert(formula(source), "latex").decode(), f"\\({source}\\)\n")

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

    def test_html_differences_are_differences(self):
        for name, (blocks, expected) in HTML_DIFFERENCES.items():
            with self.subTest(name):
                self.assertNotEqual(pandoc(document_of(blocks), "html").decode(), expected)

    def test_math_comments_differ_from_pandoc(self):
        for source, expected in MATH_COMMENTS.items():
            with self.subTest(source=source):
                self.assertNotEqual(pandoc(formula(source), "latex").decode(), expected)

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
