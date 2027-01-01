"""Read Pandoc's Markdown without Pandoc, then check the stored references against Pandoc 3.15."""

import json
import shutil
import subprocess
import time
import unittest

from markdown_fixtures import PANDOC_FORMAT, ROOT, expected, sources


CLI = str(ROOT / "transfusion")


def read(text, *options):
    return subprocess.run([CLI, "-f", "markdown", "-t", "json", *options], input=text.encode(), capture_output=True, timeout=30)


def blocks(text):
    result = read(text)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["blocks"]


class PandocMarkdown(unittest.TestCase):
    def test_stored_documents(self):
        self.assertGreaterEqual(len(sources()), 19)
        for source in sources():
            with self.subTest(source=source.name):
                result = subprocess.run([CLI, "-f", "markdown", "-t", "json", str(source)], capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), json.loads(expected(source).read_text()))

    @unittest.skipUnless(shutil.which("pandoc"), "needs Pandoc 3.15")
    def test_references_match_pandoc(self):
        for source in sources():
            with self.subTest(source=source.name):
                result = subprocess.run(["pandoc", "-f", PANDOC_FORMAT, "-t", "json", str(source)], capture_output=True, check=True)
                self.assertEqual(json.loads(result.stdout), json.loads(expected(source).read_text()))

    def test_emphasis_is_not_commonmark(self):
        word = lambda text: {"t": "Str", "c": text}
        self.assertEqual(blocks("a_b_c\n"), [{"t": "Para", "c": [word("a_b_c")]}])
        self.assertEqual(blocks("*a**b*\n"), [{"t": "Para", "c": [word("*a**b*")]}])
        self.assertEqual(blocks("*open\n"), [{"t": "Para", "c": [word("*open")]}])
        nested = blocks("*a **b** c*\n")[0]["c"]
        self.assertEqual(nested[0]["t"], "Emph")
        self.assertEqual(nested[0]["c"][2], {"t": "Strong", "c": [word("b")]})

    def test_identifiers(self):
        document = blocks("# One\n\n# One\n\n# One {#two .c k=v}\n\n# 1\n")
        self.assertEqual([block["c"][1] for block in document], [
            ["one", [], []], ["one-1", [], []], ["two", ["c"], [["k", "v"]]], ["section", [], []],
        ])

    def test_reference_links(self):
        word = lambda text: {"t": "Str", "c": text}
        link = lambda text, target, title="": {"t": "Link", "c": [["", [], []], [word(text)], [target, title]]}
        space = {"t": "Space"}
        # A definition may come after its use, and a key ignores case and spacing.
        document = blocks("[a][KEY  one] [key][] [Key] [none]\n\n[key]: /u 'T'\n[Key ONE]: /v\n")
        self.assertEqual(document, [{"t": "Para", "c": [
            link("a", "/v"), space, link("key", "/u", "T"), space, link("Key", "/u", "T"), space, word("[none]"),
        ]}])
        # A heading can be named, and a definition with the same key wins.
        document = blocks("# My Heading\n\n# Other\n\n[My heading] [other]\n\n[other]: /defined\n")
        self.assertEqual(document[2]["c"], [{
            "t": "Link", "c": [["", [], []], [word("My"), space, word("heading")], ["#my-heading", ""]],
        }, space, link("other", "/defined")])
        # An undefined reference keeps what is inside it.
        self.assertEqual(blocks("[*a* b][c]\n")[0]["c"], [
            word("["), {"t": "Emph", "c": [word("a")]}, space, word("b][c]"),
        ])

    def test_link_addresses_and_titles(self):
        target = lambda text: blocks(text)[0]["c"][0]["c"][2]
        self.assertEqual(target("[a](<b c> 'd')\n"), ["b%20c", "d"])
        self.assertEqual(target("[a](b(c(d))e)\n"), ["b(c(d))e", ""])
        self.assertEqual(target('[a](b\\)c "d \\" e")\n'), ["b)c", 'd " e'])
        self.assertEqual(target('[a](b "c "d" e")\n'), ["b", 'c "d" e'])
        self.assertEqual(target("[a](b (c))\n"), ["b%20(c)", ""])
        self.assertEqual(target("<https://a.b/c[d]>\n"), ["https://a.b/c%5Bd%5D", ""])
        self.assertEqual(blocks("<x@y.z>\n")[0]["c"][0]["c"], [["", ["email"], []], [{"t": "Str", "c": "x@y.z"}], ["mailto:x@y.z", ""]])
        self.assertEqual(blocks('[a](b "c\n')[0]["c"][0], {"t": "Str", "c": "[a](b"})

    def test_figures(self):
        figure = blocks('![A *b*](c.png "T"){#f .k w=1}\n')[0]
        self.assertEqual(figure["t"], "Figure")
        self.assertEqual(figure["c"][0], ["f", [], []])
        self.assertEqual(figure["c"][2][0]["c"][0]["c"][0], ["", ["k"], [["w", "1"]]])
        self.assertEqual(figure["c"][1][1][0]["c"], figure["c"][2][0]["c"][0]["c"][1])
        self.assertEqual(blocks("![](c.png)\n")[0]["t"], "Para")
        self.assertEqual(blocks("![a](c.png) b\n")[0]["t"], "Para")
        self.assertEqual(blocks("![a][r]\n\n[r]: c.png\n")[0]["t"], "Figure")

    def test_smart_punctuation(self):
        word = lambda text: {"t": "Str", "c": text}
        self.assertEqual(blocks("\"a\" 'b' it's\n")[0]["c"], [
            {"t": "Quoted", "c": [{"t": "DoubleQuote"}, [word("a")]]}, {"t": "Space"},
            {"t": "Quoted", "c": [{"t": "SingleQuote"}, [word("b")]]}, {"t": "Space"}, word("it\u2019s"),
        ])
        self.assertEqual(blocks("a--b---c...\n")[0]["c"], [word("a\u2013b\u2014c\u2026")])
        self.assertEqual(blocks("\"open\n")[0]["c"], [word("\u201copen")])
        self.assertEqual(blocks("Mr. X etc. y\n")[0]["c"], [word("Mr.\u00a0X"), {"t": "Space"}, word("etc."), {"t": "Space"}, word("y")])

    def test_spans_and_marks(self):
        first = lambda text: blocks(text)[0]["c"][0]
        word = lambda text: {"t": "Str", "c": text}
        self.assertEqual(first("[a]{#i .c k=v}\n"), {"t": "Span", "c": [["i", ["c"], [["k", "v"]]], [word("a")]]})
        self.assertEqual(first("[a]{.smallcaps .ul}\n"), {"t": "SmallCaps", "c": [{"t": "Underline", "c": [word("a")]}]})
        self.assertEqual(first("`a`{.b}\n"), {"t": "Code", "c": [["", ["b"], []], "a"]})
        self.assertEqual(first("~~a b~~\n"), {"t": "Strikeout", "c": [word("a"), {"t": "Space"}, word("b")]})
        self.assertEqual(first("^a\\ b^\n"), {"t": "Superscript", "c": [word("a\u00a0b")]})
        self.assertEqual(first("~a b~\n"), word("~a"))

    def test_lists(self):
        word = lambda text: {"t": "Str", "c": text}
        plain = lambda text: [{"t": "Plain", "c": [word(text)]}]
        para = lambda text: [{"t": "Para", "c": [word(text)]}]
        self.assertEqual(blocks("- a\n+ b\n"), [{"t": "BulletList", "c": [plain("a"), plain("b")]}])
        # One blank line between items makes every item a paragraph.
        self.assertEqual(blocks("- a\n- b\n\n- c\n"), [{"t": "BulletList", "c": [para("a"), para("b"), para("c")]}])
        # The marker's width is the indentation, not CommonMark's content column.
        nested = blocks("- a\n  - b\n\n        code\n")[0]["c"][0]
        self.assertEqual(nested[1]["c"][0][1], {"t": "CodeBlock", "c": [["", [], []], "code"]})
        self.assertEqual(blocks("text\n- a\n")[0]["t"], "Para")
        self.assertEqual(len(blocks("text\n- a\n")), 1)

    def test_ordered_list_markers(self):
        attributes = lambda text: blocks(text)[0]["c"][0]
        style = lambda number, name, delim: [number, {"t": name}, {"t": delim}]
        self.assertEqual(attributes("3. a\n"), style(3, "Decimal", "Period"))
        self.assertEqual(attributes("#. a\n"), style(1, "DefaultStyle", "DefaultDelim"))
        self.assertEqual(attributes("b) a\n"), style(2, "LowerAlpha", "OneParen"))
        self.assertEqual(attributes("(C) a\n"), style(3, "UpperAlpha", "TwoParens"))
        self.assertEqual(attributes("xiv. a\n"), style(14, "LowerRoman", "Period"))
        self.assertEqual(attributes("IX) a\n"), style(9, "UpperRoman", "OneParen"))
        self.assertEqual(attributes("i. a\n"), style(1, "LowerRoman", "Period"))
        self.assertEqual(attributes("v. a\n"), style(22, "LowerAlpha", "Period"))
        # An initial is not a marker, unless two spaces follow it.
        self.assertEqual(blocks("B. Russell\n")[0]["t"], "Para")
        self.assertEqual(attributes("B.  Russell\n"), style(2, "UpperAlpha", "Period"))
        self.assertEqual(blocks("p. 5\n")[0]["t"], "Para")
        # A new style starts a new list.
        self.assertEqual([block["t"] for block in blocks("1. a\n\na) b\n")], ["OrderedList", "OrderedList"])

    def test_check_boxes(self):
        items = blocks("- [ ] a\n- [x] b\n- [y] c\n")[0]["c"]
        self.assertEqual([item[0]["c"][0]["c"] for item in items], ["\u2610", "\u2612", "[y]"])
        linked = blocks("- [x] a\n\n[x]: /u\n")[0]["c"][0][0]["c"][0]
        self.assertEqual(linked["t"], "Link")

    def test_block_quotes_and_code(self):
        word = lambda text: {"t": "Str", "c": text}
        quote = blocks("> a\nb\n> > c\n")[0]
        self.assertEqual(quote["t"], "BlockQuote")
        self.assertEqual(quote["c"][0]["c"], [word("a"), {"t": "SoftBreak"}, word("b"), {"t": "SoftBreak"}, word(">"), {"t": "Space"}, word("c")])
        self.assertEqual(blocks("a\n> b\n")[0]["t"], "Para")
        self.assertEqual(blocks("    a\n\n     b\n\nc\n")[0], {"t": "CodeBlock", "c": [["", [], []], "a\n\n b"]})
        self.assertEqual(blocks("a\n    b\n")[0]["t"], "Para")

    def test_fenced_code(self):
        code = lambda identifier, classes, pairs, text: {"t": "CodeBlock", "c": [[identifier, classes, pairs], text]}
        self.assertEqual(blocks("```\na\n\n b\n```\n"), [code("", [], [], "a\n\n b")])
        self.assertEqual(blocks("~~~ Python\na\n~~~~\n"), [code("", ["python"], [], "a")])
        self.assertEqual(blocks('``` {.haskell .numberLines startFrom="10"}\na\n```\n'),
                         [code("", ["haskell", "numberLines"], [["startFrom", "10"]], "a")])
        self.assertEqual(blocks("```c++ {#i .b}\na\n```\n"), [code("i", ["cpp", "b"], [], "a")])
        # Only a fence at least as long closes one, and only of the same kind.
        self.assertEqual(blocks("````\n```\n~~~~\n````\n"), [code("", [], [], "```\n~~~~")])
        # A fence that is never closed is not code.
        self.assertEqual(blocks("```\na\n")[0]["t"], "Para")
        # Backticks end a paragraph. Tildes do not.
        self.assertEqual([block["t"] for block in blocks("a\n```\nb\n```\n")], ["Para", "CodeBlock"])
        self.assertEqual([block["t"] for block in blocks("a\n~~~\nb\n~~~\n")], ["Para"])

    def test_raw_attribute(self):
        self.assertEqual(blocks("```{=html}\n<b>\n```\n"), [{"t": "RawBlock", "c": ["html", "<b>"]}])
        self.assertEqual(blocks("`<b>`{=html}\n")[0]["c"], [{"t": "RawInline", "c": ["html", "<b>"]}])
        self.assertEqual(blocks("`a`{.b}\n")[0]["c"], [{"t": "Code", "c": [["", ["b"], []], "a"]}])

    def test_line_endings_and_tabs(self):
        self.assertEqual(blocks("a\r\nb\r\n"), blocks("a\nb\n"))
        self.assertEqual(blocks("a\tb"), blocks("a b\n"))
        self.assertEqual(blocks(""), [])

    def test_formats_are_selected(self):
        listed = subprocess.run([CLI, "--list-input-formats"], capture_output=True).stdout.decode().split()
        self.assertIn("markdown", listed)
        # Pandoc's Markdown is asked for by name. Until the reader is
        # complete, a Markdown file without `-f` is still read as GFM.
        text = "# A\n\n~~gone~~ H~2~O\n"
        named = subprocess.run([CLI, "--from=markdown", "-t", "json"], input=text.encode(), capture_output=True)
        self.assertEqual(json.loads(named.stdout)["blocks"], blocks(text))
        self.assertIn("Subscript", named.stdout.decode())
        by_gfm = subprocess.run([CLI, "--from=gfm", "-t", "json"], input=text.encode(), capture_output=True)
        self.assertNotIn("Subscript", by_gfm.stdout.decode())
        source = ROOT / "tests/fixtures/markdown/headings.md"
        by_extension = subprocess.run([CLI, "-t", "json", str(source)], capture_output=True)
        by_gfm = subprocess.run([CLI, "-f", "gfm", "-t", "json", str(source)], capture_output=True)
        self.assertEqual(by_extension.stdout, by_gfm.stdout)

    def test_hard_input_is_quick(self):
        cases = {
            "openers": "*a " * 20000,
            "strong openers": "**a " * 20000,
            "triple openers": "***a _b " * 10000,
            "backticks": "`a " * 20000,
            "backtick runs": "`" * 300 + "a" + " ``" * 3000,
            "closed pairs": "_a_ " * 20000,
            "one long paragraph": "word\n" * 50000,
            "braces in a heading": "# " + "{ " * 5000,
            "entities": "&amp; &#65; &nope; " * 10000,
            "marks": "*" * 50000,
            "nested": "*a _b " * 300 + "c" + "_ *" * 300,
            "open brackets": "[" * 20000,
            "nested brackets": "[" * 2000 + "a" + "]" * 2000,
            "nested images": "![" * 300 + "a" + "]" * 300,
            "bracket pairs": "[a]" * 20000,
            "quotes in turn": "\"a 'b " * 3000,
            "quotes in a title": '[a](u "' + 'a"' * 5000,
            "open parentheses": "[a](" + "(" * 20000,
            "definitions": "[a]: u\n" * 5000,
            "strikeout openers": "~~a " * 20000,
            "angle brackets": "<https://a.b" * 5000,
            "bullets on one line": "- " * 5000 + "a\n",
            "quotes on one line": "> " * 5000 + "a\n",
            "deeper and deeper": "".join("  " * level + "- a\n" for level in range(300)),
            "long list": "- item\n" * 50000,
            "loose list": "1. item\n\n" * 20000,
            "lazy lines": "- a\n" + "lazy\n" * 50000,
            "quoted lines": "> line\n" * 50000,
            "code lines": "    code\n" * 50000,
            "long numeral": "M" * 50000 + ". a\n",
            "unclosed fences": "```a\n" * 50000,
            "shorter and shorter fences": "".join("`" * (3 + (1500 - index) % 1500) + "\n" for index in range(1500)),
            "fences after items": "- a\n```a\n" * 20000,
            "fences in brackets": "[a\n```b\n] " * 20000,
            "long code": "```\n" + "line\n" * 100000 + "```\n",
            "many links": 'A [link](https://example.com/a "title"), *emphasis* and "a quotation". ' * 5000,
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                start = time.monotonic()
                result = read(text)
                self.assertEqual(result.returncode, 0, result.stderr[:200])
                json.loads(result.stdout)
                self.assertLess(time.monotonic() - start, 5)

    def test_odd_input_does_not_crash(self):
        for text in ("\x00", "\\", "&", "`", "#", "# {", "{#", "*\n", "_", "a\n=", "\n\n\n", " ", "\t", "\ufffe", "\u2028", "# \\", "``` `", "&#x110000;", "&#;",
                     "[", "]", "[]", "[]()", "![", "![]", "[a](", "[a]:", "[]:", "<", "<a@", "<http:", "\"", "'", "~~", "^", "[a]{", "[a][", "[\n\n]", "```", "```\n", "```\n```", "~~~a", "```{", "```{=", "`a`{=", "`a`{=x",
                     "-", "- ", "-\n-", "1.", "1. ", "(", "(1", "#.", ">", "> ", ">\n>", "    ", "    a", "- >", "> -", "- - -", "-   \n\n\n    a"):
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.returncode, 0, result.stderr[:200])
                json.loads(result.stdout)


if __name__ == "__main__":
    unittest.main()
