"""Write standalone documents without Pandoc, then check the stored ones against Pandoc 3.15."""

import json
import shutil
import subprocess
import unittest

from standalone_fixtures import CASES, PANDOC, ROOT, STANDALONE, pandoc, stored
from test_writers import SPECIFICATIONS, specification_document
from writer_fixtures import SOURCES, reference_input, writer_input


CLI = str(ROOT / "transfusion")
TEMPLATES = ROOT / "data/templates"
PANDOC_GENERATOR = 'content="pandoc 3.15"'


def run(arguments, document=b""):
    # An empty environment leaves no PATH on which to find Pandoc.
    return subprocess.run([CLI, *arguments], input=document, env={}, cwd=STANDALONE, capture_output=True)


def version():
    return run(["--version"]).stdout.decode().splitlines()[0].split()[1]


def without_heading_languages(value):
    """The document without `lang` on its headings. See docs/latex.md."""
    if isinstance(value, list):
        return [without_heading_languages(item) for item in value]
    if not isinstance(value, dict):
        return value
    if value.get("t") == "Header":
        level, (identifier, classes, pairs), inlines = value["c"]
        pairs = [pair for pair in pairs if pair[0] != "lang"]
        return {"t": "Header", "c": [level, [identifier, classes, pairs], without_heading_languages(inlines)]}
    return {key: without_heading_languages(item) for key, item in value.items()}


HEADING_IN_GERMAN = json.dumps({
    "pandoc-api-version": [1, 24],
    "meta": {},
    "blocks": [{"t": "Header", "c": [1, ["h", [], [["lang", "de"]]], [{"t": "Str", "c": "Tee"}]]}],
}).encode()


def as_ours(page):
    """Pandoc's page with the one line that names the program changed."""
    return page.replace(PANDOC_GENERATOR, f'content="transfusion {version()}"')


class StandalonePage(unittest.TestCase):
    def test_stored_pages(self):
        for name, arguments in CASES.items():
            with self.subTest(name):
                result = run(arguments)
                self.assertEqual(result.returncode, 0, result.stderr.decode())
                self.assertEqual(result.stdout.decode(), as_ours(stored(name).read_text()))

    def test_page_names_its_generator(self):
        page = run(["plain.json", "-s"]).stdout.decode()
        self.assertIn(f'<meta name="generator" content="transfusion {version()}" />', page)
        self.assertNotIn("pandoc", page.split("<style>")[0])

    def test_title_falls_back_to_the_input_name(self):
        self.assertIn("<title>plain</title>", run(["plain.json", "-s"]).stdout.decode())
        piped = run(["-s", "-f", "json", "-t", "html"], (STANDALONE / "plain.json").read_bytes())
        self.assertIn("<title>-</title>", piped.stdout.decode())

    def test_page_loads_mathjax_only_for_math(self):
        self.assertIn("tex-chtml.js", run(["document.json", "-s"]).stdout.decode())
        self.assertNotIn("<script", run(["plain.json", "-s"]).stdout.decode())

    def test_deprecated_mathjax_option(self):
        result = run(["document.json", "-s", "--mathjax=https://example.org/m.js"])
        self.assertIn('src="https://example.org/m.js"', result.stdout.decode())
        self.assertIn("Deprecated: --mathjax", result.stderr.decode())

    def test_template_option_replaces_the_default(self):
        result = run(["plain.json", "-s", "--template", "../templates/variables.tpl"])
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertNotIn("<!DOCTYPE html>", result.stdout.decode())

    def test_print_default_template(self):
        for option in (["-D", "html"], ["--print-default-template=html5"]):
            with self.subTest(option=option):
                printed = run(option).stdout.decode()
                source = (TEMPLATES / "default.html5").read_text()
                self.assertEqual(printed, source.replace("pandoc $pandoc-version$", "transfusion $transfusion-version$"))
        for to in ("latex", "typst"):
            with self.subTest(to=to):
                self.assertEqual(run(["-D", to]).stdout.decode(), (TEMPLATES / f"default.{to}").read_text())

    def test_book_has_chapters(self):
        heading = {"t": "Header", "c": [1, ["h", [], []], [{"t": "Str", "c": "H"}]]}
        document = json.dumps({"pandoc-api-version": [1, 24], "meta": {}, "blocks": [heading]}).encode()
        for options, command in (([], "\\section{H}"), (["-V", "documentclass=book"], "\\chapter{H}")):
            for standalone in ([], ["-s"]):
                with self.subTest(options=options, standalone=standalone):
                    page = run(["-f", "json", "-t", "latex", *options, *standalone], document).stdout.decode()
                    self.assertIn(command + "\\label{h}", page)

    def test_heading_language_loads_babel(self):
        # Pandoc writes the environment and does not load the package.
        page = run(["-f", "json", "-t", "latex", "-s"], HEADING_IN_GERMAN).stdout.decode()
        self.assertIn("\\begin{otherlanguage}{ngerman}", page)
        self.assertIn("{babel}", page)
        self.assertIn("  ngerman,\n  english,\n", page)

    def test_typst_bibliography_names_are_plain(self):
        # Pandoc escapes the name as markup inside a string, which Typst rejects.
        meta = {"bibliography": {"t": "MetaInlines", "c": [{"t": "Str", "c": "my_refs.bib"}]}}
        document = json.dumps({"pandoc-api-version": [1, 24], "meta": meta, "blocks": []}).encode()
        page = run(["-f", "json", "-t", "typst", "-s"], document).stdout.decode()
        self.assertIn('#bibliography(("my_refs.bib"))', page)

    def test_csquotes_false_is_false(self):
        # Pandoc takes the field for true and writes \enquote without the package.
        quoted = {"t": "Para", "c": [{"t": "Quoted", "c": [{"t": "DoubleQuote"}, [{"t": "Str", "c": "q"}]]}]}
        meta = {"csquotes": {"t": "MetaBool", "c": False}}
        document = json.dumps({"pandoc-api-version": [1, 24], "meta": meta, "blocks": [quoted]}).encode()
        self.assertEqual(run(["-f", "json", "-t", "latex"], document).stdout.decode(), "``q''\n")
        meta["csquotes"]["c"] = True
        document = json.dumps({"pandoc-api-version": [1, 24], "meta": meta, "blocks": [quoted]}).encode()
        self.assertEqual(run(["-f", "json", "-t", "latex"], document).stdout.decode(), "\\enquote{q}\n")

    def test_contents_need_a_standalone_document(self):
        fragment = run(["outline.json", "-t", "html", "--toc"]).stdout.decode()
        self.assertNotIn("toc-", fragment)
        page = run(["outline.json", "-t", "html", "--toc", "-s", "--wrap=none"]).stdout.decode()
        self.assertIn('<nav id="TOC" role="doc-toc">', page)
        # The entry keeps the formatting and drops the link and the note.
        self.assertIn('<li><a href="#first-part-link" id="toc-first-part-link">First <em>part</em> link</a>', page)
        self.assertNotIn('id="toc-hidden"', page)
        self.assertIn('id="toc-plain"', page)

    def test_shift_is_written_to_json(self):
        document = json.loads(run(["outline.json", "-t", "json", "--shift-heading-level-by=-1"]).stdout)
        self.assertEqual(document["blocks"][0]["t"], "Para")
        self.assertEqual(document["meta"]["title"]["t"], "MetaInlines")
        self.assertEqual(document["blocks"][1]["c"][0], 1)

    def test_failures(self):
        cases = [
            (["plain.json", "-s", "--math-method=katex"], 6, "not supported yet"),
            (["plain.json", "--toc-depth=7"], 6, "1-6"),
            (["plain.json", "--toc-depth=x"], 6, "1-6"),
            (["plain.json", "--toc=maybe"], 6, "true or false"),
            (["plain.json", "--number-offset=a"], 6, "list of numbers"),
            (["plain.json", "--top-level-division=page"], 6, "section, chapter, part"),
            (["plain.json", "--shift-heading-level-by=x"], 6, "number of levels"),
            (["plain.json", "-s", "--math-method=nope"], 6, "Unknown math method"),
            (["plain.json", "-H", "missing.html"], 1, "missing.html"),
            (["-D", "json"], 6, "no default template"),
            (["-D", "docx"], 22, "docx"),
        ]
        for arguments, code, message in cases:
            with self.subTest(arguments=arguments):
                result = run(arguments)
                self.assertEqual(result.returncode, code)
                self.assertEqual(result.stdout, b"")
                self.assertIn(message, result.stderr.decode())

    def test_embedded_templates_are_current(self):
        generator = ROOT / "tools/embed_templates.py"
        namespace = {"__file__": str(generator), "__name__": "embed_templates"}
        exec(compile(generator.read_text(), str(generator), "exec"), namespace)
        self.assertEqual((ROOT / "lib/default_templates.blood").read_text(), namespace["generated"]())


@unittest.skipUnless(shutil.which("pandoc"), "pandoc is not installed")
class PandocReference(unittest.TestCase):
    def test_stored_pages_match_pandoc(self):
        for name in CASES:
            with self.subTest(name):
                self.assertEqual(stored(name).read_text(), pandoc(name).decode())

    def compare(self, document, to="html", extra=("-s",), wraps=("--wrap=none", "--wrap=auto", "--wrap=preserve")):
        document = writer_input(document, to)
        if to == "latex":
            document = json.dumps(without_heading_languages(json.loads(document))).encode()
        for wrap in wraps:
            options = ["-f", "json", "-t", to, *extra, wrap]
            ours = run(options, document)
            self.assertEqual(ours.returncode, 0, ours.stderr.decode())
            reference = subprocess.check_output(
                ["pandoc", *options, *(PANDOC if to == "html" else PANDOC[1:] if to == "latex" else ())],
                input=reference_input(document, to), stderr=subprocess.DEVNULL,
            )
            self.assertEqual(ours.stdout.decode(), as_ours(reference.decode()), wrap)

    def test_writer_fixtures(self):
        for to in ("html", "latex", "typst"):
            for source in SOURCES:
                with self.subTest(to=to, fixture=source.name):
                    self.compare(source.read_bytes(), to)

    def test_specification_examples(self):
        for to in ("html", "latex", "typst"):
            for name in SPECIFICATIONS:
                with self.subTest(to=to, specification=name):
                    self.compare(specification_document(name), to)

    def test_heading_language_differs_from_pandoc(self):
        options = ["-f", "json", "-t", "latex", "-s"]
        reference = subprocess.check_output(["pandoc", *options], input=HEADING_IN_GERMAN).decode()
        self.assertIn("\\begin{otherlanguage}{ngerman}", reference)
        self.assertNotIn("{babel}", reference)

    def test_typst_bibliography_differs_from_pandoc(self):
        meta = {"bibliography": {"t": "MetaInlines", "c": [{"t": "Str", "c": "my_refs.bib"}]}}
        document = json.dumps({"pandoc-api-version": [1, 24], "meta": meta, "blocks": []}).encode()
        reference = subprocess.check_output(["pandoc", "-f", "json", "-t", "typst", "-s"], input=document).decode()
        self.assertIn('"my\\_refs.bib"', reference)

    def test_document_options(self):
        sets = [
            ("--toc",), ("--toc", "--toc-depth=2", "-N"), ("-N",), ("--number-offset=1,4", "--toc"),
            ("--section-divs", "-N"), ("--top-level-division=chapter", "--toc"), ("--top-level-division=part", "-N"),
            ("--top-level-division=section", "-V", "documentclass=book"), ("--shift-heading-level-by=-1", "--toc"),
            ("--shift-heading-level-by=2", "-N"), ("--shift-heading-level-by=-3",),
        ]
        fixtures = [source for source in SOURCES if "heading" in source.name or source.name == "sections.json"]
        fixtures.append(STANDALONE / "outline.json")
        for source in fixtures:
            for to in ("html", "latex", "typst"):
                for options in sets:
                    for standalone in ((), ("-s",)):
                        with self.subTest(fixture=source.name, to=to, options=options, standalone=standalone):
                            self.compare(source.read_bytes(), to, (*options, *standalone), ("--wrap=auto",))

    def test_dates(self):
        dates = [
            "01/02/03", "01/02/2003", "1/2/2003", "2003-01-02", "2003-1-2", "02 Jan 2003", "2 Jan 2003",
            "2 January 2003", " 2 January 2003", "Jan. 2, 2003", "Jan. 02, 2003", "january 2, 2003", "Jan 2, 2003",
            "January  2,  2003", "January 2,2003", "20030102", "200301", "2003", "203", "20031", "2003-02-30",
            "2004-02-29", "1900-02-29", "2000-02-29", "13/01/2003", "1600", "1601", "9999", "10000", "May 2, 2003",
            "May. 2, 2003", "Sept. 2, 2003", "01/02/69", "01/02/68", "2003 ", "June. 15, 2020", "15 Jun 2020",
            "31 Apr 2020", "December 31, 1999", "dec. 31, 1999", "2\tJanuary\t2003", "2003-01-02T10:00",
        ]
        for date in dates:
            with self.subTest(date=date):
                document = {"pandoc-api-version": [1, 24], "meta": {"date": {"t": "MetaString", "c": date}}, "blocks": []}
                self.compare(json.dumps(document).encode())

    def test_languages(self):
        for lang in ("fr", "fr-CA", "de-DE", "es-MX", "zh-Hant", "zh-Hans-CN", "ckb-Arab", "pt-BR", "EN-us", "x", "tlh", "", "de_AT", "zh_Hant"):
            with self.subTest(lang=lang):
                meta = {
                    "lang": {"t": "MetaString", "c": lang},
                    "title": {"t": "MetaString", "c": "T"},
                    "abstract": {"t": "MetaString", "c": "A"},
                }
                self.compare(json.dumps({"pandoc-api-version": [1, 24], "meta": meta, "blocks": []}).encode())


if __name__ == "__main__":
    unittest.main()
