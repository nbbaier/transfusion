"""Read HTML without Pandoc, then check the stored references against Pandoc 3.15."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from pandoc_json import structural_json
import reader_fixtures


ROOT = Path(__file__).resolve().parents[1]
CLI = str(ROOT / "transfusion")
PANDOC = shutil.which("pandoc")
FIXTURES = ROOT / "tests/fixtures/html-reader"
WRITTEN = ".written.html"
SOURCES = sorted(path for path in FIXTURES.glob("*.html") if not path.name.endswith(WRITTEN))
# Documented in docs/html-reader.md. Expected text is our HTML for the source.
DIFFERENCES = {
    # Embedded content inside a paragraph does not end it.
    "<p>A chart: <canvas>no canvas</canvas> here.</p>": "<p>A chart: no canvas here.</p>\n",
    "<p>one<script>two()</script>three</p>": "<p>onethree</p>\n",
    # The tags of an inline element around a block are dropped.
    "<b>bold<p>paragraph</p>after</b>": "<p>bold</p>\n<p>paragraph</p>\n<p>after</p>\n",
    # Character references and NUL follow the HTML standard.
    "<p>&#0; and &#x110000;</p>": "<p>\ufffd and \ufffd</p>\n",
    "<p>a\0b</p>": "<p>ab</p>\n",
    # Fallback content for frames is not part of the document.
    "<p>a<iframe>fallback</iframe>b<noembed>more</noembed></p>": "<p>ab</p>\n",
    "<p>a <img alt=\"no source\"> b</p>": "<p>a b</p>\n",
    '<p><input type="checkbox"> outside a list</p>': "<p>outside a list</p>\n",
    "<div>x <em>a<button>b</button>c</em> y</div>": "<div>\nx <em>abc</em> y\n</div>\n",
    '<a href="/x"><div>card</div></a>': "<div>\ncard\n</div>\n",
    # A line break directly after `<pre>` is not part of its content.
    "<pre>\nfirst line</pre>": "first\u00a0line\n",
    "<pre>\n<code>x</code></pre>": "<pre><code>x</code></pre>\n",
    # Pandoc's command line turns a tab into spaces before it reads.
    "<pre><code>a\tb</code></pre>": "<pre><code>a\tb</code></pre>\n",
    # The start of a list is a decimal number.
    '<ol start="0x10"><li>x</li></ol>': '<ol>\n<li>x</li>\n</ol>\n',
    # Pandoc reads no table where a body of header rows ends with white space.
    "<table><tbody>\n<tr><th>a</th></tr>\n</tbody></table>": "<table>\n<tbody>\n<tr>\n<th>a</th>\n</tr>\n\n</tbody>\n</table>\n",
    # Pandoc ends a cell at a table without rows inside it.
    "<table><tr><td><table></table>x</td></tr></table>": "<table>\n<tbody>\n<tr>\n<td>x</td>\n</tr>\n</tbody>\n</table>\n",
    # Pandoc drops an element whose `type` holds "titlepage".
    '<section type="titlepage"><p>x</p></section>': '<section type="titlepage">\n<p>x</p>\n</section>\n',
    # Pandoc drops content of `dl` outside its terms and definitions.
    "<dl><dt>t</dt><dd>d</dd><p>after</p></dl>": "<p>t</p>\n<p>d</p>\n<p>after</p>\n",
    # Pandoc reads an empty first item from `script` before the first `li`.
    "<ol><script>setup()</script><li>First</li></ol>": "<ol>\n<li>First</li>\n</ol>\n",
    # Pandoc reads a task only from `type="checkbox"` in lower case.
    '<ul><li><input type="CHECKBOX" checked>done</li></ul>': '<ul class="task-list">\n<li><label><input type="checkbox" checked="" />done</label></li>\n</ul>\n',
    # Pandoc leaves text after a paragraph plain when the item has an `id`.
    '<ul><li id="x"><p>first</p>second</li></ul>': '<ul>\n<li><div id="x">\n<p>first</p>\n<p>second</p>\n</div></li>\n</ul>\n',
    # Pandoc drops the only cell of a table when its `colspan` is 0.
    '<table><tr><td colspan="0">Important</td></tr></table>': "<table>\n<tbody>\n<tr>\n<td>Important</td>\n</tr>\n</tbody>\n</table>\n",
    # Limitations: MathML without TeX, SVG, and the base address.
    "<p><math><mi>x</mi><mo>+</mo><mn>1</mn></math></p>": '<p><span class="math">x+1</span></p>\n',
    '<p>a <svg width="4" height="4"><circle r="2"/></svg> b</p>': "<p>a b</p>\n",
    '<html><head><base href="https://example.com/a/"></head><body><p><a href="b">x</a></p></body></html>': '<p><a href="b">x</a></p>\n',
    # Pandoc drops content written between head tags.
    "<head><title>T</title><p>x</p>": "<p>x</p>\n",
    # Malformed markup is read as the HTML standard reads it.
    "<p>a<em>b</p><p>c</em>d</p>": "<p>a<em>b</em></p>\n<p>cd</p>\n",
    "<b>one<i>two</b>three</i>": "<strong>one<em>two</em></strong>three\n",
}

# Differences in the metadata. Expected text is our title.
TITLE_DIFFERENCES = {
    # Markup in a title is text, as the HTML standard says.
    "<html><head><title>A <b>bold</b> title</title></head><body><p>x</p></body></html>": "A <b>bold</b> title",
}


def written(source):
    return source.with_name(source.stem + WRITTEN)


def convert(source, to="json"):
    # An empty environment leaves no PATH on which to find Pandoc.
    # The timeout fails a test where the reader hangs.
    return subprocess.check_output([CLI, "-f", "html", "-t", to, "--wrap=none"], input=source, env={}, timeout=60)


def pandoc(source, *args):
    return subprocess.check_output(["pandoc", "-f", "html", *args], input=source)


class StandaloneReader(unittest.TestCase):
    def test_stored_documents(self):
        self.assertTrue(SOURCES)
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                expected = source.with_suffix(".json").read_bytes()
                self.assertEqual(structural_json(convert(source.read_bytes())), structural_json(expected))

    def test_stored_fragments(self):
        self.assertTrue(SOURCES)
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                html = convert(source.read_bytes(), "html")
                self.assertEqual(html.decode(), written(source).read_text(encoding="utf-8"))

    def test_written_html_reads_as_pandoc_reads_it(self):
        names = [name for name, _ in reader_fixtures.written()]
        for group in ("html/blocks-table", "html/notes", "commonmark/basic", "gfm/tables"):
            self.assertIn(group, names)
        for name, path in reader_fixtures.written():
            with self.subTest(fixture=name):
                # Every file is read, so that none crashes or hangs the reader.
                document = convert(path.read_bytes())
                if name in reader_fixtures.NOT_COMPARED:
                    self.assertFalse(reader_fixtures.stored(name).exists())
                    continue
                expected = reader_fixtures.stored(name).read_bytes()
                self.assertEqual(structural_json(document), structural_json(expected))

    def test_a_note_inside_a_note_is_read_back(self):
        # Pandoc leaves a raw inline where a note refers to another note.
        note = {"t": "Note", "c": [{"t": "Para", "c": [{"t": "Str", "c": "inner"}]}, {"t": "Para", "c": [{"t": "Str", "c": "more"}]}]}
        outer = {"t": "Note", "c": [{"t": "Para", "c": [{"t": "Str", "c": "outer"}, note]}, {"t": "CodeBlock", "c": [["", [], []], "x"]}]}
        document = {"pandoc-api-version": [1, 24], "meta": {}, "blocks": [{"t": "Para", "c": [{"t": "Str", "c": "a"}, outer]}]}
        html = subprocess.check_output([CLI, "-f", "json", "-t", "html"], input=json.dumps(document).encode(), env={})
        self.assertIn(b'role="doc-endnotes"', html)
        self.assertEqual(json.loads(convert(html)), document)

    def test_notes_that_refer_to_each_other_end(self):
        source = (
            '<p><a href="#a" role="doc-noteref">1</a></p><section role="doc-endnotes"><ol>'
            '<li id="a">x<a href="#b" role="doc-noteref">2</a></li><li id="b">y<a href="#a" role="doc-noteref">1</a></li>'
            "</ol></section>"
        )
        inner = {"t": "Note", "c": [{"t": "Plain", "c": [{"t": "Str", "c": "y"}, {"t": "Note", "c": []}]}]}
        outer = {"t": "Note", "c": [{"t": "Plain", "c": [{"t": "Str", "c": "x"}, inner]}]}
        self.assertEqual(json.loads(convert(source.encode()))["blocks"], [{"t": "Para", "c": [outer]}])

    def test_intentional_differences_from_pandoc(self):
        for source, expected in DIFFERENCES.items():
            with self.subTest(source=source):
                self.assertEqual(convert(source.encode(), "html").decode(), expected)

    def test_title_differences_from_pandoc(self):
        for source, title in TITLE_DIFFERENCES.items():
            with self.subTest(source=source):
                document = json.loads(convert(source.encode()))
                words = [item.get("c", " ") for item in document["meta"]["title"]["c"]]
                self.assertEqual("".join(words), title)
                self.assertEqual([block["t"] for block in document["blocks"]], ["Para"])

    def test_html_files_are_read_as_html(self):
        with tempfile.TemporaryDirectory() as directory:
            for name in ("page.html", "page.htm", "page.xhtml"):
                with self.subTest(name=name):
                    path = Path(directory) / name
                    path.write_text("<h1>Tea</h1><p>Hot.</p>", encoding="utf-8")
                    result = subprocess.run([CLI, str(path), "-t", "json"], capture_output=True, env={})
                    self.assertEqual(result.stderr, b"")
                    self.assertEqual(json.loads(result.stdout), json.loads(convert(path.read_bytes())))

    def test_several_files_are_one_document(self):
        with tempfile.TemporaryDirectory() as directory:
            for name, text in (("a.html", "<p>one</p>"), ("b.html", "two")):
                (Path(directory) / name).write_text(text, encoding="utf-8")
            html = subprocess.check_output([CLI, "-f", "html", "a.html", "b.html"], cwd=directory, env={})
            self.assertEqual(html, b"<p>one</p>\n<p>two</p>\n")

    def test_invalid_utf8(self):
        result = subprocess.run([CLI, "-f", "html"], input=b"<p>ok \xff", capture_output=True, env={})
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"UTF-8 at byte 6", result.stderr)

    def test_a_byte_order_mark_is_dropped(self):
        source = b"<!DOCTYPE html><html><head><title>T</title></head><body><p>x</p>"
        self.assertEqual(convert(b"\xef\xbb\xbf" + source), convert(source))
        with tempfile.TemporaryDirectory() as directory:
            for name, text in (("a.html", "\ufeff<p>one</p>"), ("b.html", "\ufeff<p>two</p>")):
                (Path(directory) / name).write_text(text, encoding="utf-8")
            html = subprocess.check_output([CLI, "-f", "html", "a.html", "b.html"], cwd=directory, env={})
            self.assertEqual(html, b"<p>one</p>\n<p>two</p>\n")
            # Only one mark is dropped from a file, however many files there are.
            (Path(directory) / "a.html").write_text("\ufeff\ufeff<p>one</p>", encoding="utf-8")
            html = subprocess.check_output([CLI, "-f", "html", "a.html", "b.html"], cwd=directory, env={})
            self.assertEqual(html, b"<p>\xef\xbb\xbf</p>\n<p>one</p>\n<p>two</p>\n")

    def test_windows_1252_controls(self):
        # Pandoc reads a C1 control as the Windows-1252 character at its byte.
        html = convert("<p>a\u0096b \u0080 \u0081</p>".encode(), "html")
        self.assertEqual(html.decode(), "<p>a\u2013b \u20ac ?</p>\n")

    def test_deep_nesting(self):
        source = b"<em><b>" * 5000 + b"deep" + b"</b></em>" * 5000
        result = subprocess.run([CLI, "-f", "html", "-t", "json"], input=source, capture_output=True, env={})
        self.assertEqual(result.returncode, 0)
        self.assertIn(b'"deep"', result.stdout)


@unittest.skipUnless(PANDOC, "pandoc is not installed")
class PandocReference(unittest.TestCase):
    def test_documents_match_the_reader(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                expected = structural_json(source.with_suffix(".json").read_bytes())
                self.assertEqual(structural_json(pandoc(source.read_bytes(), "-t", "json")), expected)

    def test_written_html_matches(self):
        for name, path in reader_fixtures.written():
            if name in reader_fixtures.NOT_COMPARED:
                continue
            with self.subTest(fixture=name):
                reference = reader_fixtures.pandoc_reading(name, path.read_bytes())
                self.assertEqual(structural_json(reference), structural_json(reader_fixtures.stored(name).read_bytes()))

    def test_fragments_match_the_html5_writer(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                reference = pandoc(source.read_bytes(), "-t", "html5", "--wrap=none", "--syntax-highlighting=none", "--math-method=mathjax")
                self.assertEqual(reference.decode(), written(source).read_text(encoding="utf-8"))

    def test_documented_differences_still_differ(self):
        for source in [*DIFFERENCES, *TITLE_DIFFERENCES]:
            with self.subTest(source=source):
                reference = pandoc(source.encode(), "-t", "json")
                self.assertNotEqual(json.loads(convert(source.encode())), json.loads(reference))

    def test_pandoc_accepts_generated_json(self):
        for source in SOURCES:
            with self.subTest(fixture=source.name):
                generated = convert(source.read_bytes())
                reread = subprocess.check_output(["pandoc", "-f", "json", "-t", "json"], input=generated)
                self.assertEqual(json.loads(reread), json.loads(generated))

    def test_windows_1252_controls_match(self):
        source = "<p>" + " ".join(chr(code) for code in range(0x80, 0xA0)) + "</p>"
        self.assertEqual(json.loads(convert(source.encode())), json.loads(pandoc(source.encode(), "-t", "json")))


if __name__ == "__main__":
    unittest.main()
