"""Exercise the compiled CLI against Pandoc JSON API [1, 24]."""

import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
FILTER = str(ROOT / "transfusion")
FIXTURES = ROOT / "tests/fixtures"
NOTE = (FIXTURES / "pandoc-3.15-note.json").read_bytes()


class InvalidFilterInput(unittest.TestCase):
    def assert_rejected(self, source, *diagnostics):
        result = subprocess.run([FILTER, "html"], input=source, capture_output=True)
        self.assertEqual(result.returncode, 64)
        self.assertEqual(result.stdout, b"")
        self.assertTrue(result.stderr.startswith(b"JSON parse error"))
        for message in diagnostics:
            self.assertIn(message, result.stderr)

    def test_malformed_json(self):
        self.assert_rejected(b"{", b"JSON value", b"at byte 1")

    def test_unicode_escapes(self):
        document = json.loads(NOTE)
        for text in ("\udc00", "\ud800", "\ud800x", "\ud800\ud800"):
            with self.subTest(text=repr(text)):
                document["blocks"][0]["c"][0]["c"] = text
                self.assert_rejected(json.dumps(document).encode(), b"at byte")
        document["blocks"][0]["c"][0]["c"] = "😀 and literal \\udc00"
        result = subprocess.check_output([FILTER], input=json.dumps(document).encode())
        self.assertEqual(json.loads(result), document)

    def test_invalid_inline(self):
        for node, expected in [
            ({"t": "NoSuchInline"}, b"Inline"),
            ({"t": "Space", "c": "lost"}, b"at byte"),
            ({"t": "Str", "c": 42}, b"in field c: expected str"),
        ]:
            with self.subTest(node=node):
                document = json.loads(NOTE)
                document["blocks"][0]["c"] = [node]
                self.assert_rejected(json.dumps(document).encode(), b"at byte", expected)

    def test_unexpected_fields(self):
        for location in ("document", "citation"):
            with self.subTest(location=location):
                document = json.loads((FIXTURES / "citations.json").read_bytes())
                target = document
                if location == "citation":
                    cite = next(x for x in document["blocks"][0]["c"] if x["t"] == "Cite")
                    target = cite["c"][0][0]
                target["unexpected"] = 123
                self.assert_rejected(json.dumps(document).encode(), b"at byte")

    def test_unsupported_api_version(self):
        document = json.loads(NOTE)
        document["pandoc-api-version"] = [1, 23]
        self.assert_rejected(json.dumps(document).encode(), b"pandoc-api-version", b"[1,24]")


class Options(unittest.TestCase):
    SOURCE = b"# A\n\n## *b*\n"
    HTML = b"<h1>A</h1>\n<h2><em>b</em></h2>\n"

    def run_cli(self, *args, source=SOURCE):
        return subprocess.run([FILTER, *args], input=source, capture_output=True)

    def test_format_spellings(self):
        for args in (
            ["-f", "commonmark", "-t", "html"],
            ["-t", "html", "-f", "commonmark"],
            ["--from", "commonmark", "--to", "html"],
            ["--from=commonmark", "--to=html"],
        ):
            with self.subTest(args=args):
                self.assertEqual(self.run_cli(*args).stdout, self.HTML)

    def test_json_is_the_default_format(self):
        document = self.run_cli("-f", "commonmark").stdout
        self.assertEqual(self.run_cli("-f", "commonmark", "-t", "json").stdout, document)
        for args in ([], ["-f", "json"], ["html"], ["latex"]):
            with self.subTest(args=args):
                self.assertEqual(self.run_cli(*args, source=document).stdout, document)
        self.assertEqual(self.run_cli("-t", "html", source=document).stdout, self.HTML)

    def test_promoted_headings_reach_every_output(self):
        promoted = self.run_cli("-f", "commonmark", "-t", "html", "--promote-headings")
        self.assertEqual(promoted.stdout, b"<h1>A</h1>\n<h1><em>b</em></h1>\n")

    def test_rejected_arguments(self):
        for args, code, diagnostic in [
            (["--htm"], 6, b"Unknown option --htm."),
            (["--html"], 6, b"Unknown option --html."),
            (["--from-commonmark"], 6, b"Unknown option --from-commonmark."),
            (["-t"], 6, b"Option -t requires an argument."),
            (["-o"], 6, b"Option -o requires an argument."),
            (["-f", "nope"], 21, b"Unknown input format 'nope'"),
            (["-f", "docx"], 21, b"Cannot read docx yet."),
            (["-f", "latex"], 21, b"Cannot read latex yet."),
            (["-t", "nope"], 22, b"Unknown output format 'nope'"),
            (["--to="], 22, b"Unknown output format ''"),
            (["-t", "commonmark"], 22, b"Cannot write commonmark yet."),
        ]:
            with self.subTest(args=args):
                result = self.run_cli(*args)
                self.assertEqual(result.returncode, code)
                self.assertEqual(result.stdout, b"")
                self.assertIn(diagnostic, result.stderr)


class HtmlFragment(unittest.TestCase):
    def test_omitted_raw_block_before_backlink(self):
        self.assert_fragment("A[^a]\n\n[^a]: first\n\n    ```{=latex}\n    xx\n    ```")

    def test_notes_in_link_labels_follow_the_link(self):
        html = self.render_markdown("[Text *with^[first]* more^[second]](a)")
        self.assertTrue(html.startswith('<p><a href="a">Text <em>with</em> more</a>'
                                       '<a href="#fn1"'))
        self.assertIn('</sup></a><a href="#fn2"', html)

    def markdown_document(self, markdown):
        return subprocess.check_output(
            ["pandoc", "-f", "markdown", "-t", "json"], input=markdown.encode()
        )

    def render_markdown(self, markdown):
        return subprocess.check_output([FILTER, "-t", "html", "--wrap=none"], input=self.markdown_document(markdown)).decode()

    def test_note_ids_do_not_collide_with_document_ids(self):
        html = self.render_markdown(
            "# Fnref1\n\nFirst^[one] and second^[two]\n\n[span]{#fn2}\n\n# Footnotes"
        )
        for identifier in ("fnref1", "fn2", "footnotes"):
            self.assertEqual(html.count(f'id="{identifier}"'), 1)
        for number in (1, 2):
            for target in (f"tf-fn{number}", f"tf-fnref{number}"):
                self.assertEqual(html.count(f'id="{target}"'), 1)
                self.assertIn(f'href="#{target}"', html)

    def test_figure_caption_repeating_image_alt(self):
        self.assert_fragment(
            "![A *test*](path.png)",
            '<figure>\n<img src="path.png" alt="A test" />\n'
            '<figcaption aria-hidden="true">A <em>test</em></figcaption>\n</figure>\n',
        )

    def test_multiple_notes_in_nested_quotes(self):
        self.assert_fragment(
            "> First^[*one*]\n>\n> > Second^[**two**]",
            '<blockquote>\n<p>First<a href="#fn1" class="footnote-ref" id="fnref1" '
            'role="doc-noteref"><sup>1</sup></a></p>\n'
            '<blockquote>\n<p>Second<a href="#fn2" class="footnote-ref" id="fnref2" '
            'role="doc-noteref"><sup>2</sup></a></p>\n</blockquote>\n</blockquote>\n'
            '<section id="footnotes" class="footnotes footnotes-end-of-document" role="doc-endnotes">\n'
            '<hr />\n<ol>\n<li id="fn1"><p><em>one</em>'
            '<a href="#fnref1" class="footnote-back" role="doc-backlink">↩︎</a></p></li>\n'
            '<li id="fn2"><p><strong>two</strong>'
            '<a href="#fnref2" class="footnote-back" role="doc-backlink">↩︎</a></p></li>\n'
            '</ol>\n</section>\n',
        )

    def test_quoted_attributes_and_escaped_labels(self):
        self.assert_fragment(
            'A [x & y](https://e.org/?x=1&y=2 "a &quot; b") ![alt & < >](a.png "b &quot; c")',
            '<p>A <a href="https://e.org/?x=1&amp;y=2" title="a &quot; b">x &amp; y</a> '
            '<img src="a.png" title="b &quot; c" alt="alt &amp; &lt; &gt;" /></p>\n',
        )

    def test_code_preserves_whitespace_and_escapes_markup(self):
        self.assert_fragment(
            """a `<tag> & "hi"'s`\n\n    <x>  & "abc"'s""",
            """<p>a <code>&lt;tag&gt; &amp; "hi"'s</code></p>\n"""
            "<pre><code>&lt;x&gt;  &amp; &quot;abc&quot;&#39;s</code></pre>\n",
        )

    def assert_fragment(self, markdown, expected=None):
        html = self.compare_document(self.markdown_document(markdown))
        if expected is not None:
            self.assertEqual(html, expected.encode())

    def compare_document(self, document):
        html = subprocess.check_output([FILTER, "-t", "html", "--wrap=none"], input=document)
        reference = subprocess.check_output(
            ["pandoc", "-f", "json", "-t", "html5", "--wrap=none", "--math-method=mathjax"],
            input=document,
        )
        self.assertEqual(html, reference)
        return html

    def test_task_lists(self):
        ballot = {"t": "Str", "c": "\u2610"}
        marked = {"t": "Str", "c": "\u2612"}
        space, word = {"t": "Space"}, {"t": "Str", "c": "a"}
        plain = lambda *inlines: {"t": "Plain", "c": list(inlines)}
        para = lambda *inlines: {"t": "Para", "c": list(inlines)}
        bullets = lambda *items: {"t": "BulletList", "c": [list(item) for item in items]}
        numbering = [1, {"t": "Decimal"}, {"t": "Period"}]
        for name, block, expected in [
            ("tasks", bullets([plain(ballot, space, word)], [plain(marked, space, word)]), "task-list"),
            ("box alone", bullets([plain(ballot)]), "task-list"),
            ("box and space", bullets([plain(marked, space)]), "task-list"),
            ("paragraphs", bullets([para(marked, space, word), para(word), bullets([plain(word)])]), "<p><label>"),
            ("nested", bullets([plain(marked, space, word), bullets([plain(ballot, space, word)])]), "</label>\n<ul"),
            ("mixed", bullets([plain(ballot, space, word)], [plain(word)]), "<ul>\n<li><label>"),
            ("no space", bullets([plain(marked, word)]), "<li>\u2612a</li>"),
            ("soft break", bullets([plain(ballot, {"t": "SoftBreak"}, word)]), "<li>\u2610 a</li>"),
            ("later block", bullets([para(word), plain(ballot, space, word)]), "\n\u2610 a</li>"),
            ("ordered", {"t": "OrderedList", "c": [numbering, [[plain(ballot, space, word)]]]}, '<ol type="1">'),
            ("note", bullets([plain(ballot, space, word, {"t": "Note", "c": [para(word)]})]), "</sup></a></label>"),
        ]:
            with self.subTest(name=name):
                document = {"pandoc-api-version": [1, 24], "meta": {}, "blocks": [block]}
                html = self.compare_document(json.dumps(document).encode())
                self.assertIn(expected, html.decode())

    def test_paragraph_with_formatted_unicode(self):
        self.assert_fragment("A *café* and **tea**.\n", "<p>A <em>café</em> and <strong>tea</strong>.</p>\n")

    def test_nested_formatting_escapes_text_once(self):
        self.assert_fragment(
            "*outer **inner & < > &amp;amp;** end*\n",
            "<p><em>outer <strong>inner &amp; &lt; &gt; &amp;amp;</strong> end</em></p>\n",
        )

    def test_shared_html_fragments(self):
        for fixture in sorted(FIXTURES.glob("*.json")):
            with self.subTest(fixture=fixture.name):
                self.compare_document(fixture.read_bytes())


if __name__ == "__main__":
    unittest.main()
