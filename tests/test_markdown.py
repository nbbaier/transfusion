"""Read CommonMark and GFM without Pandoc, then check the stored references against Pandoc 3.15."""

import json
from pathlib import Path
import subprocess
import unittest

from footnote_fixtures import cases as footnote_cases
from metadata_fixtures import cases as metadata_cases, pandoc_reads
from pandoc_json import structural_json, tagged_nodes


ROOT = Path(__file__).resolve().parents[1]
CLI = str(ROOT / "transfusion")
DIALECTS = ("commonmark", "gfm")
SOURCES = {
    dialect: sorted((ROOT / "tests/fixtures" / dialect).glob("*.md")) for dialect in DIALECTS
}

# Pandoc converts its input to Unicode's composed form. Transfusion does not.
UNNORMALIZED = "e\u0301\n"

# Documented in docs/commonmark.md. Expected text is our output for the body.
COMMONMARK_DIFFERENCES = {
    "```\nopen fence\n": "<pre><code>open fence</code></pre>\n",
    "<style>\nopen\n": "<style>\nopen\n",
    "- item\n<b>\n": "<ul>\n<li>item <b></li>\n</ul>\n",
    "-     code\n\n- loose\n": (
        "<ul>\n<li><pre><code>code</code></pre></li>\n<li><p>loose</p></li>\n</ul>\n"
    ),
    "one\rtwo": "<p>one two</p>\n",
    "``` a\\`b\n": "<p>``` a`b</p>\n",
    "![![alt](inner)](outer)\n": '<p><img src="outer" alt="alt" /></p>\n',
    "- [a]: /x\n\n  text [a]\n- b\n": '<ul>\n<li>text <a href="/x">a</a></li>\n<li>b</li>\n</ul>\n',
    UNNORMALIZED: "<p>e\u0301</p>\n",
}

NOTE_START = (
    '<p>x<a href="#fn1" class="footnote-ref" id="fnref1" role="doc-noteref"><sup>1</sup></a></p>\n'
    '<section id="footnotes" class="footnotes footnotes-end-of-document" role="doc-endnotes">\n'
    '<hr />\n<ol>\n<li id="fn1">'
)
NOTE_BACK = ' href="#fnref1" class="footnote-back" role="doc-backlink">\u21a9\ufe0e'
NOTE_END = "</li>\n</ol>\n</section>\n"

TABLE = "<table>\n<thead>\n<tr>\n<th>a</th>\n</tr>\n</thead>\n<tbody>\n<tr>\n<td>b</td>\n</tr>\n"

# Documented in docs/gfm.md. The parser follows GitHub's specification here.
GFM_DIFFERENCES = {
    "| a |\n|---|\n| b |\nc\n": TABLE + "<tr>\n<td>c</td>\n</tr>\n</tbody>\n</table>\n",
    "text\n| a |\n|---|\n| b |\n": "<p>text</p>\n" + TABLE + "</tbody>\n</table>\n",
    "~one~ and ~~~three~~~\n": "<p><del>one</del> and ~~~three~~~</p>\n",
    "- [ ]\n": "<ul>\n<li>[ ]</li>\n</ul>\n",
    "mailto:a@b.co xmpp:a@b.co\n": (
        '<p><a href="mailto:a@b.co">mailto:a@b.co</a> <a href="xmpp:a@b.co">xmpp:a@b.co</a></p>\n'
    ),
    "<http://a.b/c d>\n": '<p>&lt;<a href="http://a.b/c">http://a.b/c</a> d&gt;</p>\n',
    "_a@b.de_\n": '<p><em><a href="mailto:a@b.de">a@b.de</a></em></p>\n',
    "_me@b.de now_\n": '<p><em><a href="mailto:me@b.de">me@b.de</a> now</em></p>\n',
    "a\\_b@c.de\n": '<p><a href="mailto:a_b@c.de">a_b@c.de</a></p>\n',
    "a&#64;b.de\n": '<p><a href="mailto:a@b.de">a@b.de</a></p>\n',
    "<http://x/[^b c]>\n\n[^b c]: n\n": (
        '<p>&lt;<a href="http://x/[^b c]&gt;">http://x/[^b c]&gt;</a></p>\n'
    ),
    "# Tea \u2615\n": '<h1 id="tea-">Tea \u2615</h1>\n',
    "# " + UNNORMALIZED: '<h1 id="e\u0301">e\u0301</h1>\n',
    # Footnotes. A tab before raw HTML, and a link label that a note and
    # the text both define.
    "[^1]:\t<p>\n\nx[^1]\n": NOTE_START + "   <p>\n\n<a" + NOTE_BACK + "</a>" + NOTE_END,
    "x[^1] [y]\n\n[y]: text\n\n[^1]: n\n\n    [y]: note\n": (
        NOTE_START.replace("</p>", ' <a href="note">y</a></p>') + "<p>n<a" + NOTE_BACK + "</a></p>" + NOTE_END
    ),
}

DIFFERENCES = {"commonmark": COMMONMARK_DIFFERENCES, "gfm": GFM_DIFFERENCES}


def convert(source, to="json", dialect="commonmark"):
    # An empty environment leaves no PATH on which to find Pandoc.
    return subprocess.check_output([CLI, "-f", dialect, "-t", to, "--wrap=none"], input=source, env={})


def pandoc(source, dialect, *args):
    return subprocess.check_output(["pandoc", "-f", dialect, "--preserve-tabs", *args], input=source)


def cases(table):
    for dialect in DIALECTS:
        for item in table[dialect]:
            yield dialect, item


class StandaloneReader(unittest.TestCase):
    def test_stored_documents(self):
        for dialect, source in cases(SOURCES):
            with self.subTest(dialect=dialect, fixture=source.name):
                expected = source.with_suffix(".json").read_bytes()
                self.assertEqual(
                    structural_json(convert(source.read_bytes(), "json", dialect)),
                    structural_json(expected),
                )

    def test_stored_fragments(self):
        for dialect, source in cases(SOURCES):
            with self.subTest(dialect=dialect, fixture=source.name):
                expected = source.with_suffix(".html").read_bytes()
                html = convert(source.read_bytes(), "html", dialect)
                self.assertEqual(html.decode(), expected.decode())

    def test_footnote_cases(self):
        for source, blocks in footnote_cases().items():
            with self.subTest(source=source):
                document = json.loads(convert(source.encode(), "json", "gfm"))
                self.assertEqual(document["blocks"], blocks)

    def test_metadata_cases(self):
        for source, expected in metadata_cases().items():
            with self.subTest(source=source):
                # An empty environment leaves no PATH on which to find Pandoc.
                result = subprocess.run([CLI, "-f", "gfm", "-t", "json"], input=source.encode(), capture_output=True, env={})
                if "exit" in expected:
                    self.assertEqual(result.returncode, expected["exit"])
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(b"Error parsing YAML metadata", result.stderr)
                    continue
                document = json.loads(result.stdout)
                self.assertEqual({"meta": document["meta"], "blocks": document["blocks"]}, expected)

    def test_commonmark_has_no_metadata(self):
        document = json.loads(convert(b"---\ntitle: a\n---\n", "json"))
        self.assertEqual(document["meta"], {})
        self.assertEqual([block["t"] for block in document["blocks"]], ["HorizontalRule", "Header"])

    def test_commonmark_has_no_footnotes(self):
        html = convert(b"a[^1]\n\n[^1]: n\n", "html")
        self.assertEqual(html.decode(), '<p>a<a href="n">^1</a></p>\n')

    def test_every_dialect_has_fixtures(self):
        for dialect in DIALECTS:
            self.assertTrue(SOURCES[dialect], dialect)

    def test_gfm_reads_the_commonmark_fixtures(self):
        # Only heading identifiers may change when the extensions are unused.
        for source in SOURCES["commonmark"]:
            with self.subTest(fixture=source.name):
                document = json.loads(convert(source.read_bytes(), "json", "gfm"))
                for node in tagged_nodes(document):
                    if node["t"] == "Header":
                        node["c"][1][0] = ""
                self.assertEqual(document, json.loads(source.with_suffix(".json").read_bytes()))

    def test_commonmark_ignores_the_extensions(self):
        html = convert(b"~~a~~ www.b.co\n\n- [x] c\n\n| d |\n|---|\n", "html")
        self.assertEqual(
            html.decode(),
            "<p>~~a~~ www.b.co</p>\n<ul>\n<li>[x] c</li>\n</ul>\n<p>| d | |---|</p>\n",
        )

    def test_invalid_utf8(self):
        for dialect in DIALECTS:
            with self.subTest(dialect=dialect):
                result = subprocess.run([CLI, "-f", dialect], input=b"ok \xff", capture_output=True, env={})
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"UTF-8 at byte 3", result.stderr)

    def test_intentional_differences_from_pandoc(self):
        for dialect, source in cases(DIFFERENCES):
            with self.subTest(dialect=dialect, source=source):
                expected = DIFFERENCES[dialect][source]
                self.assertEqual(convert(source.encode(), "html", dialect).decode(), expected)

    def test_null_characters_are_replaced(self):
        html = convert(b"a\0b `c\0`\n\n\0) no list\n\n2) list\n", "html")
        self.assertEqual(html.decode(), (
            "<p>a\ufffdb <code>c\ufffd</code></p>\n<p>\ufffd) no list</p>\n"
            '<ol start="2" type="1">\n<li>list</li>\n</ol>\n'
        ))

    def test_raw_html_passes_through_gfm(self):
        # GitHub filters these tags. Pandoc's reader and this one keep them.
        source = b"<script>alert(1)</script>\n\nA <title>t</title> and <b>bold</b>\n"
        self.assertEqual(
            convert(source, "html", "gfm").decode(),
            "<script>alert(1)</script>\n\n<p>A <title>t</title> and <b>bold</b></p>\n",
        )


class PandocReference(unittest.TestCase):
    def test_documents_match_the_reader(self):
        for dialect, source in cases(SOURCES):
            with self.subTest(dialect=dialect, fixture=source.name):
                expected = structural_json(source.with_suffix(".json").read_bytes())
                reference = pandoc(source.read_bytes(), dialect, "-t", "json")
                self.assertEqual(structural_json(reference), expected)

    def test_footnote_cases_match_the_reader(self):
        for source, blocks in footnote_cases().items():
            with self.subTest(source=source):
                reference = json.loads(pandoc(source.encode(), "gfm", "-t", "json"))
                self.assertEqual(reference["blocks"], blocks)

    def test_metadata_cases_match_the_reader(self):
        for source, expected in metadata_cases().items():
            with self.subTest(source=source):
                self.assertEqual(pandoc_reads(source), expected)

    def test_documented_differences_still_differ(self):
        for dialect, source in cases(DIFFERENCES):
            with self.subTest(dialect=dialect, source=source):
                reference = pandoc(source.encode(), dialect, "-t", "json")
                ours = convert(source.encode(), "json", dialect)
                self.assertNotEqual(json.loads(ours), json.loads(reference))

    def test_fragments_match_the_html5_writer(self):
        for dialect, source in cases(SOURCES):
            with self.subTest(dialect=dialect, fixture=source.name):
                expected = source.with_suffix(".html").read_bytes()
                reference = pandoc(
                    source.read_bytes(), dialect,
                    "-t", "html5", "--wrap=none", "--syntax-highlighting=none",
                )
                self.assertEqual(reference.decode(), expected.decode())

    def test_raw_html_matches_the_gfm_reader(self):
        source = b"<script>alert(1)</script>\n\nA <title>t</title> and <b>bold</b>\n"
        self.assertEqual(
            json.loads(convert(source, "json", "gfm")), json.loads(pandoc(source, "gfm", "-t", "json"))
        )

    def test_pandoc_accepts_generated_json(self):
        for dialect, source in cases(SOURCES):
            with self.subTest(dialect=dialect, fixture=source.name):
                generated = convert(source.read_bytes(), "json", dialect)
                reread = subprocess.check_output(["pandoc", "-f", "json", "-t", "json"], input=generated)
                self.assertEqual(json.loads(reread), json.loads(generated))


if __name__ == "__main__":
    unittest.main()
