"""Read Pandoc's Markdown without Pandoc, then check the stored references against Pandoc 3.15."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import unittest

from markdown_fixtures import PANDOC_FORMAT, ROOT, SWITCHED, SWITCHES, expected, sources, without


CLI = str(ROOT / "transfusion")


def read(text, *options):
    return subprocess.run([CLI, "-f", "markdown", "-t", "json", *options], input=text.encode(), capture_output=True, timeout=30)


def meta(text):
    result = read(text)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["meta"]


def blocks(text):
    result = read(text)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["blocks"]


def nested_grid(depth):
    text = "+---+\n| a |\n+---+\n"
    for _ in range(depth):
        lines = text.rstrip("\n").split("\n")
        width = max(len(line) for line in lines)
        border = "+" + "-" * (width + 2) + "+\n"
        text = border + "".join("| " + line.ljust(width) + " |\n" for line in lines) + border
    return text


class PandocMarkdown(unittest.TestCase):
    def test_stored_documents(self):
        self.assertGreaterEqual(len(sources()), 38)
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

    def test_math(self):
        math = lambda kind, text: {"t": "Math", "c": [{"t": kind}, text]}
        self.assertEqual(blocks("$a + b$\n")[0]["c"], [math("InlineMath", "a + b")])
        self.assertEqual(blocks("$$\na\n$$\n")[0]["c"], [math("DisplayMath", "\na\n")])
        # A dollar before a space, or a closing one before a digit, is money.
        self.assertNotIn("Math", json.dumps(blocks("$5 and $10, $ a$, $a$5\n")))
        # A group hides a dollar, and a backslash escapes one.
        self.assertEqual(blocks("$a{$}b\\$c$\n")[0]["c"], [math("InlineMath", "a{$}b\\$c")])
        self.assertEqual(blocks("\\$a$\n")[0]["c"], [{"t": "Str", "c": "$a$"}])
        # Math is not empty, and does not cross a blank line.
        self.assertNotIn("Math", json.dumps(blocks("$$$$\n\n$a\n\nb$\n")))
        self.assertEqual(blocks("$x$'s\n")[0]["c"], [math("InlineMath", "x"), {"t": "Str", "c": "\u2019s"}])

    def test_raw_tex(self):
        raw = lambda text: {"t": "RawInline", "c": ["tex", text]}
        block = lambda text: {"t": "RawBlock", "c": ["tex", text]}
        self.assertEqual(blocks("a \\foo[o]{b}{c} d\n")[0]["c"][2], raw("\\foo[o]{b}{c}"))
        # A command Pandoc knows takes the arguments it has, and no more.
        self.assertEqual(blocks("\\textbf{a}{b}\n")[0]["c"], [raw("\\textbf{a}"), {"t": "Str", "c": "{b}"}])
        self.assertEqual(blocks("\\LaTeX{} x\n")[0]["c"][0], raw("\\LaTeX{}"))
        # A backslash before something else is not a command.
        self.assertEqual(blocks("a \\1 b\n")[0]["c"][2], {"t": "Str", "c": "\\1"})
        self.assertEqual(blocks("\\begin{center}\n*a*\n\\end{center}\n"), [block("\\begin{center}\n*a*\n\\end{center}")])
        self.assertEqual(blocks("\\section{A}\\label{a}\n"), [block("\\section{A}\\label{a}")])
        # An unknown command is a block only when it stands alone.
        self.assertEqual(blocks("\\unknown{a}\n\nb\n")[0], block("\\unknown{a}"))
        self.assertEqual(blocks("\\unknown{a} b\n")[0]["t"], "Para")
        # A block command ends a paragraph. A math environment does not.
        self.assertEqual([item["t"] for item in blocks("a\n\\item\nb\n")], ["Plain", "RawBlock", "Para"])
        self.assertEqual([item["t"] for item in blocks("a \\begin{equation} b \\end{equation} c\n")], ["Para"])
        self.assertEqual(blocks("\\startitemize\n\\item a\n\\stopitemize\n"), [block("\\startitemize\n\\item a\n\\stopitemize")])
        # An environment that never ends is not raw TeX.
        self.assertEqual(blocks("\\begin{a}\n\nb\n")[0]["t"], "Para")

    def test_macros(self):
        math = lambda text: blocks(text)[-1]["c"][0]["c"][1]
        self.assertEqual(math("\\newcommand{\\R}{\\mathbb{R}}\n\n$x \\in \\R$\n"), "x \\in \\mathbb{R}")
        self.assertEqual(math("\\newcommand{\\p}[2]{(#1, #2)}\n\n$\\p{a}{b}$\n"), "(a, b)")
        self.assertEqual(math("\\newcommand{\\o}[2][x]{#1#2}\n\n$\\o{1}\\o[y]{2}$\n"), "x1y2")
        self.assertEqual(math("\\def\\s#1#2{#2#1}\n\n$\\s ab$\n"), "ba")
        # `\newcommand` keeps a definition, `\renewcommand` replaces it.
        self.assertEqual(math("\\newcommand{\\a}{1}\n\\newcommand{\\a}{2}\n\n$\\a$\n"), "1")
        self.assertEqual(math("\\newcommand{\\a}{1}\n\\renewcommand{\\a}{2}\n\n$\\a$\n"), "2")
        self.assertEqual(math("\\DeclareMathOperator{\\tr}{tr}\n\n$\\tr$\n"), "\\mathop{\\mathrm{tr}}")
        # A definition does not reach back, and is kept in the output.
        document = blocks("$\\a$\n\n\\newcommand{\\a}{1}\n\n\\a{} b\n")
        self.assertEqual(document[0]["c"][0]["c"][1], "\\a")
        self.assertEqual(document[1], {"t": "RawBlock", "c": ["tex", "\\newcommand{\\a}{1}"]})
        self.assertEqual(document[2]["c"][0], {"t": "RawInline", "c": ["tex", "1{}"]})

    def test_macro_loops_fail(self):
        # A macro that never stops expanding is an error, as in Pandoc.
        for text, name in (("\\newcommand{\\a}{\\a}\n\n$\\a$\n", "a"),
                           ("\\newcommand{\\a}{\\b}\n\\newcommand{\\b}{\\a x}\n\n\\a{}\n", "a"),
                           ("\\def\\small{\\foo\\small}\n\n$\\small$\n", "small")):
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.returncode, 91)
                self.assertEqual(result.stdout, b"")
                self.assertEqual(result.stderr.decode(), f"Loop encountered in expanding macro {name}\n")
        # A macro that is never used does no harm.
        self.assertEqual(read("\\newcommand{\\a}{\\a}\n\nx\n").returncode, 0)
        # One that loops is found at once, however often it is used.
        start = time.monotonic()
        self.assertEqual(read("\\newcommand{\\a}{\\a}\n\n" + "x " * 200000 + "$\\a$\n").returncode, 91)
        self.assertLess(time.monotonic() - start, 5)

    def test_raw_html(self):
        raw = lambda text: {"t": "RawBlock", "c": ["html", text]}
        inline = lambda text: {"t": "RawInline", "c": ["html", text]}
        word = lambda text: {"t": "Str", "c": text}
        # The tags of a block element are raw HTML and its content is Markdown.
        self.assertEqual(blocks("<section>\n\n*a*\n\n</section>\n"), [
            raw("<section>"), {"t": "Para", "c": [{"t": "Emph", "c": [word("a")]}]}, raw("</section>"),
        ])
        # Pandoc writes the opening tag out again when it finds the closing tag.
        self.assertEqual(blocks("<p class=a  id='b'>x</p>\n")[0], raw('<p class="a" id="b">'))
        self.assertEqual(blocks("<p class=a  id='b'>x\n")[0], raw("<p class=a  id='b'>"))
        # The content of these four is kept as it is.
        for name in ("pre", "script", "style", "textarea"):
            with self.subTest(name=name):
                text = f"<{name}>\n*a*\n\n</{name}>"
                self.assertEqual(blocks(text + "\n"), [raw(text)])
        # Tags among inlines, and what is no tag.
        self.assertEqual(blocks("a <b>c</b> <!-- d -->\n")[0]["c"], [
            word("a"), {"t": "Space"}, inline("<b>"), word("c"), inline("</b>"), {"t": "Space"}, inline("<!-- d -->"),
        ])
        for text in ("a < b", "a<b", "<1>", "<a.b>", "<a:>", "<!-- a", "<!-- a --!>", "<a b=\"c>", "</>", "<>"):
            with self.subTest(text=text):
                self.assertNotIn("RawInline", json.dumps(blocks(text + "\n")))
        # A tag that only a block can be ends a paragraph.
        self.assertEqual([block["t"] for block in blocks("a <hr> b\n")], ["Plain", "RawBlock", "Para"])
        # An element whose opening tag Pandoc does not take for a tag is raw as a whole.
        self.assertEqual(blocks("<div @x>\n*a*\n</div>\n"), [raw("<div @x>\n*a*\n</div>")])

    def test_divisions_and_spans(self):
        word = lambda text: {"t": "Str", "c": text}
        para = lambda text: {"t": "Para", "c": [word(text)]}
        div = lambda attr, *content: {"t": "Div", "c": [attr, list(content)]}
        self.assertEqual(blocks('<div id="i" class="a b" k="v">\n\nx\n\n</div>\n'), [div(["i", ["a", "b"], [["k", "v"]]], para("x"))])
        self.assertEqual(blocks("<div>\nx\n</div>\n"), [div(["", [], []], para("x"))])
        self.assertEqual(blocks("<div>\nx\n"), [div(["", [], []], para("x"))])
        self.assertEqual(blocks("::: a\nx\n:::\n"), [div(["", ["a"], []], para("x"))])
        self.assertEqual(blocks("::: {#i .a k=v}\nx\n:::\n"), [div(["i", ["a"], [["k", "v"]]], para("x"))])
        self.assertEqual(blocks(":::: a ::::\n::: b\nx\n:::\n::::\n"), [div(["", ["a"], []], div(["", ["b"], []], para("x")))])
        # A line of colons needs a name or attributes to start a division.
        self.assertEqual(blocks(":::\nx\n")[0]["t"], "Para")
        span = blocks('<span id="i" class="a">x</span> <span class="smallcaps">y</span> <span>z\n')[0]["c"]
        self.assertEqual(span[0], {"t": "Span", "c": [["i", ["a"], []], [word("x")]]})
        self.assertEqual(span[2], {"t": "SmallCaps", "c": [word("y")]})
        self.assertEqual(span[4], {"t": "RawInline", "c": ["html", "<span>"]})
        # A list item and a paragraph stop at the end of a division.
        self.assertEqual(blocks("<div>\n- a\n</div>\n")[0]["c"][1][0]["t"], "BulletList")
        self.assertEqual(blocks("::: a\n- a\n:::\n")[0]["c"][1][0]["t"], "BulletList")

    def test_definition_lists(self):
        word = lambda text: {"t": "Str", "c": text}
        plain = lambda text: {"t": "Plain", "c": [word(text)]}
        para = lambda text: {"t": "Para", "c": [word(text)]}
        entries = lambda text: blocks(text)[0]["c"]
        self.assertEqual(blocks("T\n: a\n: b\n"), [{"t": "DefinitionList", "c": [[[word("T")], [[plain("a")], [plain("b")]]]]}])
        # A blank line after the term makes the definitions loose.
        self.assertEqual(entries("T\n\n: a\n\n: b\n"), [[[word("T")], [[para("a")], [para("b")]]]])
        self.assertEqual(entries("T\n~ a\n\n    b\n"), [[[word("T")], [[plain("a"), plain("b")]]]])
        self.assertEqual(entries("S\n: a\n\nT\n: b\n"), [[[word("S")], [[plain("a")]]], [[word("T")], [[plain("b")]]]])
        # A definition needs a term on one line right before it.
        self.assertEqual(blocks(": a\n")[0]["t"], "Para")
        self.assertEqual(blocks("a\nb\n: c\n")[0]["t"], "Para")
        self.assertEqual(blocks("T\n:a\n")[0]["t"], "Para")

    def test_example_lists(self):
        document = blocks("(@) a\n(@x) b\n\ntext @x and a@y\n\n(@) c\n\ntext\n\n(@x) d\n\n5@. e\n@. f\n")
        attributes = lambda number, delim: [number, {"t": "Example"}, {"t": delim}]
        self.assertEqual(document[0]["c"][0], attributes(1, "TwoParens"))
        self.assertEqual(len(document[0]["c"][1]), 2)
        self.assertEqual(document[1]["c"][2:], [{"t": "Str", "c": "2"}, {"t": "Space"}, {"t": "Str", "c": "and"}, {"t": "Space"}, {"t": "Str", "c": "a@y"}])
        self.assertEqual(document[2]["c"][0], attributes(3, "TwoParens"))
        # A label that is used again keeps its number.
        self.assertEqual(document[4]["c"][0], attributes(2, "TwoParens"))
        self.assertEqual(document[5]["c"][0], attributes(5, "Period"))
        self.assertEqual(len(document[5]["c"][1]), 2)
        # A reference may come before its example.
        self.assertEqual(blocks("@x\n\n(@x) a\n")[0]["c"], [{"t": "Str", "c": "1"}])

    def test_line_blocks(self):
        word = lambda text: {"t": "Str", "c": text}
        space = {"t": "Space"}
        self.assertEqual(blocks("| a\n|   b *c*\n|\n| d\n e\n"), [{"t": "LineBlock", "c": [
            [word("a")], [word("\u00a0\u00a0b"), space, {"t": "Emph", "c": [word("c")]}], [], [word("d"), space, word("e")],
        ]}])
        self.assertEqual(blocks("|a\n")[0]["t"], "Para")

    def test_footnotes(self):
        word = lambda text: {"t": "Str", "c": text}
        para = lambda *inlines: {"t": "Para", "c": list(inlines)}
        note = lambda *content: {"t": "Note", "c": list(content)}
        self.assertEqual(blocks("a[^1]\n\n[^1]: n\n"), [para(word("a"), note(para(word("n"))))])
        # The text may come first, and an undefined reference is text.
        self.assertEqual(blocks("[^1]: n\n\na[^1] [^2]\n"), [para(word("a"), note(para(word("n"))), {"t": "Space"}, word("[^2]"))])
        several = blocks("a[^1]\n\n[^1]: n\n\n    more\n\n        code\n\nafter\n")
        self.assertEqual([block["t"] for block in several[0]["c"][1]["c"]], ["Para", "Para", "CodeBlock"])
        self.assertEqual(several[1], para(word("after")))
        self.assertEqual(blocks("a^[*n*]\n"), [para(word("a"), note(para({"t": "Emph", "c": [word("n")]})))])
        self.assertEqual(blocks("^[a ^[b]]\n")[0]["c"][0]["c"][0]["c"][2], note(para(word("b"))))
        # A note in the text of a note is left as written.
        self.assertEqual(blocks("[^1]\n\n[^1]: x [^1]\n")[0]["c"][0]["c"][0]["c"][2], word("[^1]"))
        # `^[a](b)^` is superscript.
        self.assertEqual(blocks("^[a](b)^\n")[0]["c"][0]["t"], "Superscript")

    def test_citations(self):
        word = lambda text: {"t": "Str", "c": text}
        space = {"t": "Space"}
        def citation(key, mode, number, prefix=(), suffix=()):
            return {"citationId": key, "citationPrefix": list(prefix), "citationSuffix": list(suffix),
                    "citationMode": {"t": mode}, "citationNoteNum": number, "citationHash": 0}
        cite = lambda citations, *text: {"t": "Cite", "c": [citations, list(text)]}
        self.assertEqual(blocks("@a\n")[0]["c"], [cite([citation("a", "AuthorInText", 1)], word("@a"))])
        self.assertEqual(blocks("[@a]\n")[0]["c"], [cite([citation("a", "NormalCitation", 1)], word("[@a]"))])
        self.assertEqual(blocks("[-@a]\n")[0]["c"][0]["c"][0], [citation("a", "SuppressAuthor", 1)])
        self.assertEqual(blocks("[see @a, p. 3; @b]\n")[0]["c"], [cite(
            [citation("a", "NormalCitation", 1, [word("see")], [word(","), space, word("p.\u00a03")]), citation("b", "NormalCitation", 1)],
            word("[see"), space, word("@a,"), space, word("p."), space, word("3;"), space, word("@b]"),
        )])
        self.assertEqual(blocks("@a [p. 3]\n")[0]["c"], [cite(
            [citation("a", "AuthorInText", 1, [], [word("p.\u00a03")])], word("@a"), space, word("[p."), space, word("3]"),
        )])
        # Each citation outside a note has the next note number.
        numbers = [inline["c"][0][0]["citationNoteNum"] for inline in blocks("@a, [@b] -@c\n")[0]["c"] if inline["t"] == "Cite"]
        self.assertEqual(numbers, [1, 2, 3])
        self.assertEqual(blocks("@{a.b,c}\n")[0]["c"][0]["c"][0][0]["citationId"], "a.b,c")
        self.assertEqual(blocks("@a.b.\n")[0]["c"][0]["c"][0][0]["citationId"], "a.b")
        for text in ("a@b", "@", "@-a", "[@a; b]"):
            with self.subTest(text=text):
                self.assertNotIn("NormalCitation", json.dumps(blocks(text + "\n")))
        self.assertNotIn("Cite", json.dumps(blocks("a@b @ @-a\n")))
        # A link, a span and a reference definition win over a citation.
        self.assertEqual(blocks("[@a](u)\n")[0]["c"][0]["t"], "Link")
        self.assertEqual(blocks("[@a]{.c}\n")[0]["c"][0]["t"], "Span")
        # The number of an example wins over a citation.
        self.assertEqual(blocks("(@a) x\n\n@a\n")[1]["c"], [word("1")])
        # Citations in a note have the number of the reference to it.
        document = blocks("@a[^n] x[^n]\n\n[^n]: [@b]\n")[0]["c"]
        self.assertEqual([item["c"][0]["c"][0]["c"][0][0]["citationNoteNum"] for item in document if item["t"] == "Note"], [2, 3])

    def test_pipe_tables(self):
        word = lambda text: {"t": "Str", "c": text}
        none = ["", [], []]
        cell = lambda *inlines: [none, {"t": "AlignDefault"}, 1, 1, [{"t": "Plain", "c": list(inlines)}] if inlines else []]
        row = lambda *cells: [none, list(cells)]
        def table(aligns, head, rows, caption=(), attr=none, widths=None):
            columns = [[{"t": align}, {"t": "ColWidth", "c": widths[index]} if widths else {"t": "ColWidthDefault"}] for index, align in enumerate(aligns)]
            return {"t": "Table", "c": [attr, [None, [{"t": "Plain", "c": list(caption)}] if caption else []], columns, [none, head], [[none, 0, [], rows]], [none, []]]}
        default = "AlignDefault"
        self.assertEqual(blocks("| a | b |\n|---|---|\n| 1 | 2 |\n"), [table([default, default], [row(cell(word("a")), cell(word("b")))], [row(cell(word("1")), cell(word("2")))])])
        self.assertEqual(blocks("a|b\n-|-\n1|2\n"), blocks("| a | b |\n|---|---|\n| 1 | 2 |\n"))
        aligned = blocks("|a|b|c|d|\n|:-|-:|:-:|-|\n")[0]["c"][2]
        self.assertEqual([column[0]["t"] for column in aligned], ["AlignLeft", "AlignRight", "AlignCenter", default])
        # No header when the first row is empty, and rows fit the columns.
        self.assertEqual(blocks("| | |\n|-|-|\n|1|\n|1|2|3|\n"), [table([default, default], [], [row(cell(word("1")), cell()), row(cell(word("1")), cell(word("2")))])])
        # A pipe in code or after a backslash parts no cells.
        self.assertEqual(blocks("| `a|b` | c \\| d |\n|---|---|\n")[0]["c"][3][1], [row(cell({"t": "Code", "c": [none, "a|b"]}), cell(word("c"), {"t": "Space"}, word("|"), {"t": "Space"}, word("d")))])
        # One column needs an outer pipe.
        self.assertEqual(blocks("|a|\n|-|\n")[0]["t"], "Table")
        self.assertNotEqual(blocks("a\n-\n")[0]["t"], "Table")
        # A line longer than 72 columns, or than `--columns`, gives widths.
        long = "| " + "a" * 80 + " | b |\n|---|------|\n"
        self.assertEqual([column[1] for column in blocks(long)[0]["c"][2]], [{"t": "ColWidth", "c": 1 / 3}, {"t": "ColWidth", "c": 2 / 3}])
        short = "| aaaa | bbbb |\n|--|--|\n"
        self.assertEqual(blocks(short)[0]["c"][2][0][1], {"t": "ColWidthDefault"})
        narrow = json.loads(read(short, "--columns=10").stdout)["blocks"]
        self.assertEqual(narrow[0]["c"][2][0][1], {"t": "ColWidth", "c": 0.5})
        for text in ("| a | b |\n| c | d |\n", "    | a |\n    |---|\n", "text\n| a |\n|---|\n", "| a |\n|===|\n"):
            with self.subTest(text=text):
                self.assertNotIn("Table", [block["t"] for block in blocks(text)])

    def test_citation_in_note_after_failed_brackets(self):
        # A bracket that comes to nothing does not end the note early.
        numbers = lambda text: re.findall(rb'"citationNoteNum":(\d+)', read(text).stdout)
        self.assertEqual(numbers("[^a]: [@a^[x]\n\n[^a]\n"), [b"2"])
        self.assertEqual(numbers("[^a]: ^[x] @a\n\nx[^a]\n"), [b"3"])

    def test_simple_tables(self):
        word = lambda text: {"t": "Str", "c": text}
        none = ["", [], []]
        cell = lambda *inlines: [none, {"t": "AlignDefault"}, 1, 1, [{"t": "Plain", "c": list(inlines)}] if inlines else []]
        row = lambda *cells: [none, list(cells)]
        table = blocks("  Right Left    Center  Default\n------- ------ -------- -------\n     12 12        12    12\n")[0]
        self.assertEqual(table["t"], "Table")
        self.assertEqual([column[0]["t"] for column in table["c"][2]], ["AlignRight", "AlignLeft", "AlignCenter", "AlignDefault"])
        self.assertEqual([column[1]["t"] for column in table["c"][2]], ["ColWidthDefault"] * 4)
        self.assertEqual(table["c"][3][1], [row(cell(word("Right")), cell(word("Left")), cell(word("Center")), cell(word("Default")))])
        self.assertEqual(table["c"][4][0][3], [row(cell(word("12")), cell(word("12")), cell(word("12")), cell(word("12")))])
        # Without a header, the first row aligns and a line of dashes ends it.
        headless = blocks("--- ---\n  1 2\n--- ---\n")[0]
        self.assertEqual(headless["c"][3][1], [])
        self.assertEqual([column[0]["t"] for column in headless["c"][2]], ["AlignRight", "AlignLeft"])
        self.assertNotEqual(blocks("--- ---\n  1 2\n")[0]["t"], "Table")
        # Text past the last column stays in the last cell.
        self.assertEqual(blocks("a   b\n--- ---\n1   2   3\n4\n")[0]["c"][4][0][3], [row(cell(word("1")), cell(word("2"), {"t": "Space"}, word("3"))), row(cell(word("4")), cell())])
        # Wide characters take two columns.
        self.assertEqual(blocks("a    b\n---- ---\n\u65e5\u672c x\n")[0]["c"][4][0][3], [row(cell(word("\u65e5\u672c")), cell(word("x")))])
        # A combining mark takes no column.
        self.assertEqual(blocks("\u0301}\n -\n]\n")[0]["c"][3][1], [])
        # Inside a list item a table needs a blank line or dashes after it.
        self.assertEqual(blocks("- a   b\n  --- ---\n  1   2\n- c\n")[0]["c"][0][0]["t"], "Plain")
        self.assertEqual(blocks("- a   b\n  --- ---\n  1   2\n\n- c\n")[0]["c"][0][0]["t"], "Table")
        for text in ("a   b\n--- ---\n", "text\na   b\n--- ---\n1   2\n", "    a   b\n    --- ---\n    1   2\n"):
            with self.subTest(text=text):
                self.assertNotIn("Table", [block["t"] for block in blocks(text)])

    def test_multiline_tables(self):
        word = lambda text: {"t": "Str", "c": text}
        text = "-------------\n First  Second\n  one   col\n------- -----\n  a     b\n  c\n\n  d     e\n-------------\n"
        table = blocks(text)[0]
        self.assertEqual(table["t"], "Table")
        self.assertEqual([column[0]["t"] for column in table["c"][2]], ["AlignCenter", "AlignLeft"])
        self.assertEqual([column[1] for column in table["c"][2]], [{"t": "ColWidth", "c": 8 / 72}, {"t": "ColWidth", "c": 8 / 72}])
        head = table["c"][3][1][0][1]
        self.assertEqual(head[0][4], [{"t": "Plain", "c": [word("First"), {"t": "SoftBreak"}, word("one")]}])
        rows = table["c"][4][0][3]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][1][0][4], [{"t": "Plain", "c": [word("a"), {"t": "SoftBreak"}, word("c")]}])
        # `--columns` sets the line that the widths are shares of.
        narrow = json.loads(read(text, "--columns=20").stdout)["blocks"][0]
        self.assertEqual([column[1]["c"] for column in narrow["c"][2]], [8 / 20, 8 / 20])
        # Without a header, and with a caption.
        headless = blocks("----- -----\n  a     b\n\n  c     d\n----- -----\n\n: cap\n")[0]
        self.assertEqual(headless["c"][3][1], [])
        self.assertEqual(len(headless["c"][4][0][3]), 2)
        self.assertEqual(headless["c"][1][1], [{"t": "Plain", "c": [word("cap")]}])
        # A multiline table needs its last line of dashes.
        self.assertNotIn("Table", [block["t"] for block in blocks("-------\na   b\n\n3   4\n\ntext\n")])

    def test_grid_tables(self):
        word = lambda text: {"t": "Str", "c": text}
        none = ["", [], []]
        cell = lambda blocks, rows=1, columns=1: [none, {"t": "AlignDefault"}, rows, columns, blocks]
        plain = lambda text: [{"t": "Plain", "c": [word(text)]}]
        table = blocks("+---+----+\n| a | b  |\n+===+====+\n| 1 | 2  |\n+---+----+\n")[0]
        self.assertEqual(table["t"], "Table")
        self.assertEqual(table["c"][2], [[{"t": "AlignDefault"}, {"t": "ColWidth", "c": 4 / 72}], [{"t": "AlignDefault"}, {"t": "ColWidth", "c": 5 / 72}]])
        self.assertEqual(table["c"][3][1], [[none, [cell(plain("a")), cell(plain("b"))]]])
        self.assertEqual(table["c"][4][0][3], [[none, [cell(plain("1")), cell(plain("2"))]]])
        # Colons align, in the `=` border or else in the first line.
        aligned = lambda text: [column[0]["t"] for column in blocks(text)[0]["c"][2]]
        self.assertEqual(aligned("+---+---+---+\n| a | b | c |\n+:==+==:+:=:+\n| 1 | 2 | 3 |\n+---+---+---+\n"), ["AlignLeft", "AlignRight", "AlignCenter"])
        self.assertEqual(aligned("+:--+--:+\n| a | b |\n+---+---+\n"), ["AlignLeft", "AlignRight"])
        # A footer stands between two `=` borders at the end.
        footed = blocks("+---+\n| h |\n+===+\n| b |\n+===+\n| f |\n+===+\n")[0]
        self.assertEqual(footed["c"][5][1], [[none, [cell(plain("f"))]]])
        self.assertEqual(footed["c"][4][0][3], [[none, [cell(plain("b"))]]])
        # Cells span columns and rows.
        spanned = blocks("+---+---+\n| a     |\n+---+---+\n| b | c |\n+   +---+\n|   | d |\n+---+---+\n")[0]["c"][4][0][3]
        self.assertEqual(spanned[0][1], [cell(plain("a"), 1, 2)])
        self.assertEqual(spanned[1][1], [cell(plain("b"), 2, 1), cell(plain("c"))])
        self.assertEqual(spanned[2][1], [cell(plain("d"))])
        # Blocks in a cell, and then every cell holds paragraphs.
        blocky = blocks("+-----+-----+\n| - a | b   |\n| - c |     |\n+-----+-----+\n")[0]["c"][4][0][3][0][1]
        self.assertEqual(blocky[0][4][0]["t"], "BulletList")
        self.assertEqual(blocky[1][4][0]["t"], "Para")
        nested = blocks("+-------+\n| +---+ |\n| | a | |\n| +---+ |\n+-------+\n")[0]["c"][4][0][3][0][1][0][4][0]
        self.assertEqual(nested["t"], "Table")
        # `--columns` sets the line that the widths are shares of.
        narrow = json.loads(read("+---+----+\n| a | b  |\n+---+----+\n", "--columns=20").stdout)["blocks"][0]
        self.assertEqual([column[1]["c"] for column in narrow["c"][2]], [4 / 20, 5 / 20])
        # The last column may lack its border, and an indent is allowed.
        self.assertEqual(blocks("+---+---+\n| a | long text\n+---+---+\n")[0]["t"], "Table")
        self.assertEqual(blocks("  +---+\n  | a |\n  +---+\n")[0]["t"], "Table")
        for text in ("+---+\n| a |\n", "+---+\ntext\n", "    +---+\n    | a |\n    +---+\n", "text\n+---+\n| a |\n+---+\n"):
            with self.subTest(text=text):
                self.assertNotIn("Table", [block["t"] for block in blocks(text)])

    def test_broken_grid_tables_are_read(self):
        # Pandoc stops with an error on these.
        for text in ("+---+\n| a |\n+====\n", "+---+\n| a |\n+===:\n", "+---+\n|\u0301\n| a |\n+---+\n"):
            with self.subTest(text=text):
                self.assertEqual(read(text).returncode, 0)

    def test_a_table_that_is_looked_for_leaves_no_trace(self):
        # The caption is tried as a definition first. The heading in the
        # cell must get its identifier once.
        document = blocks("Term\n\n: cap\n\n+---+\n| # |\n+---+\n")
        self.assertEqual(document[1]["c"][4][0][3][0][1][0][4][0]["c"][1][0], "section")

    def test_table_captions(self):
        word = lambda text: {"t": "Str", "c": text}
        text = "| a |\n|---|\n| 1 |\n"
        caption = lambda block: block["c"][1][1]
        plain = lambda *inlines: [{"t": "Plain", "c": list(inlines)}]
        self.assertEqual(caption(blocks(text + "\nTable: cap\n")[0]), plain(word("cap")))
        self.assertEqual(caption(blocks("Table: cap\n\n" + text)[0]), plain(word("cap")))
        self.assertEqual(caption(blocks(text + "\n: *cap*\n  more\n")[0]), plain({"t": "Emph", "c": [word("cap")]}, {"t": "SoftBreak"}, word("more")))
        self.assertEqual(caption(blocks(text + ": cap\n")[0]), plain(word("cap")))
        self.assertEqual(caption(blocks(": first\n\n" + text + "\n: second\n")[0]), plain(word("first")))
        attributed = blocks(text + "\nTable: cap {#i .c k=v}\n")[0]
        self.assertEqual(attributed["c"][0], ["i", ["c"], [["k", "v"]]])
        self.assertEqual(caption(attributed), plain(word("cap")))
        # A caption with no table is a paragraph.
        self.assertEqual(blocks("Table: cap\n")[0]["t"], "Para")
        # After a blank line, a caption for a table is not a definition.
        self.assertEqual([block["t"] for block in blocks("Term\n\n: cap\n\n" + text)], ["Para", "Table"])
        self.assertEqual([block["t"] for block in blocks("Term\n: def\n\n" + text)], ["DefinitionList", "Table"])
        # Links and notes in cells and captions are resolved.
        resolved = blocks("| [x] |\n|---|\n\n: see [x]\n\n[x]: /u\n")[0]
        self.assertEqual(resolved["c"][3][1][0][1][0][4][0]["c"][0]["t"], "Link")
        self.assertEqual(caption(resolved)[0]["c"][2]["t"], "Link")

    def test_yaml_metadata(self):
        word = lambda text: {"t": "Str", "c": text}
        inlines = lambda *items: {"t": "MetaInlines", "c": list(items)}
        self.assertEqual(meta("---\ntitle: A *b*\n---\n"), {"title": inlines(word("A"), {"t": "Space"}, {"t": "Emph", "c": [word("b")]})})
        # A string that ends with a line ending is blocks.
        self.assertEqual(meta("---\na: |\n  x\n---\n"), {"a": {"t": "MetaBlocks", "c": [{"t": "Para", "c": [word("x")]}]}})
        self.assertEqual(meta("---\na: |-\n  x\n---\n"), {"a": inlines(word("x"))})
        # The scalars of YAML 1.2: `yes` is text.
        self.assertEqual(meta("---\na: true\nb: FALSE\nc: yes\nd: ~\ne:\nf: 'true'\n---\n"), {
            "a": {"t": "MetaBool", "c": True}, "b": {"t": "MetaBool", "c": False}, "c": inlines(word("yes")),
            "d": {"t": "MetaString", "c": ""}, "e": {"t": "MetaString", "c": ""}, "f": inlines(word("true")),
        })
        for written, shown in (("1", "1"), ("1.50", "1.5"), ("1e3", "1000"), ("0x1F", "31"), ("0o17", "15"), ("010", "10"), ("-3", "-3"), ("+4", "4"),
                               (".5", "0.5"), ("1e100", "1.0e100"), ("0.05", "5.0e-2"), ("12345678.5", "1.23456785e7"), ("1234567.5", "1234567.5"),
                               ("9223372036854775807", "9223372036854775807"), ("9223372036854775808", "9.223372036854775808e18"),
                               (".inf", "+inf"), ("-.INF", "-inf"), ("1_000", "1_000"), ("2020-01-02", "2020-01-02")):
            with self.subTest(written=written):
                self.assertEqual(meta(f"---\na: {written}\n---\n"), {"a": inlines(word(shown))})
        self.assertEqual(meta("---\na: .nan\n---\n"), {"a": {"t": "MetaString", "c": ""}})
        self.assertEqual(meta("---\na: [x, {b: true}]\n---\n"), {"a": {"t": "MetaList", "c": [inlines(word("x")), {"t": "MetaMap", "c": {"b": {"t": "MetaBool", "c": True}}}]}})
        # A field whose name ends with an underscore is left out.
        self.assertEqual(meta("---\na_: 1\nb: 2\n---\n"), {"b": inlines(word("2"))})
        self.assertEqual(meta("---\na: &x v\nb: *x\n---\n"), {"a": inlines(word("v")), "b": inlines(word("v"))})
        # The later of two blocks wins, and a block can end with dots.
        self.assertEqual(meta("---\na: 1\nb: 1\n---\n\nx\n\n---\na: 2\n...\n"), {"a": inlines(word("2")), "b": inlines(word("1"))})
        # Links and notes in metadata are resolved with the document's.
        self.assertEqual(meta("---\na: '[x]'\n---\n\n[x]: /u\n")["a"]["c"][0]["t"], "Link")
        self.assertEqual(meta("---\na: 'x[^n]'\n---\n\n[^n]: note\n")["a"]["c"][1]["t"], "Note")
        # Comments alone, or nothing, set nothing.
        self.assertEqual(json.loads(read("---\n# c\n---\n").stdout)["blocks"], [])
        self.assertEqual(json.loads(read("---\n---\n").stdout)["blocks"], [])

    def test_what_is_not_metadata(self):
        rule = {"t": "HorizontalRule"}
        # A blank line after it, no closing line, text before it, or YAML
        # that is not a mapping.
        for text in ("---\n\na: 1\n---\n", "---\na: 1\n", "x\n---\na: 1\n---\n", " ---\na: 1\n---\n", "---\n- a\n---\n", "---\nscalar\n---\n"):
            with self.subTest(text=text):
                result = json.loads(read(text).stdout)
                self.assertEqual(result["meta"], {})
                self.assertNotEqual(result["blocks"], [])
        self.assertEqual(blocks("---\n\na\n")[0], rule)

    def test_bad_yaml_fails(self):
        for text, line in (("---\na: [\n---\n", 3), ("x\n\n---\na: 1\na: 2\n---\n", 5), ("---\na: *b\n---\n", 2), ("---\n? [a]\n: b\n---\n", 1),
                           ("---\na: !!bool x\n---\n", 1), ("---\na: &n [*n]\n---\n", 1), ("---\na: 'x\n---\n", 3)):
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.returncode, 64)
                self.assertEqual(result.stdout, b"")
                self.assertTrue(result.stderr.decode().startswith(f"Error parsing YAML metadata at line {line}, column "), result.stderr)

    def test_title_block(self):
        word = lambda text: {"t": "Str", "c": text}
        inlines = lambda *items: {"t": "MetaInlines", "c": list(items)}
        self.assertEqual(meta("% T\n% A; B\n% D\n"), {"title": inlines(word("T")), "author": {"t": "MetaList", "c": [inlines(word("A")), inlines(word("B"))]}, "date": inlines(word("D"))})
        # A line that starts with a space continues, and parts two authors.
        self.assertEqual(meta("% T\n  u\n% A\n  B\n"), {"title": inlines(word("T"), {"t": "SoftBreak"}, word("u")), "author": {"t": "MetaList", "c": [inlines(word("A")), inlines(word("B"))]}})
        self.assertEqual(meta("%\n% A\n"), {"author": {"t": "MetaList", "c": [inlines(word("A"))]}})
        # A semicolon inside code does not part authors.
        self.assertEqual(len(meta("% T\n% `a;b`; c\n")["author"]["c"]), 2)
        # Only at the very start.
        self.assertEqual(meta("\n% T\n"), {})
        self.assertEqual(meta("% T\n\n---\ntitle: U\n---\n"), {"title": inlines(word("U"))})

    def test_metadata_files(self):
        import tempfile
        from pathlib import Path
        word = lambda text: {"t": "Str", "c": text}
        inlines = lambda *items: {"t": "MetaInlines", "c": list(items)}
        with tempfile.TemporaryDirectory() as folder:
            first = Path(folder) / "first.yaml"
            second = Path(folder) / "second.yaml"
            first.write_text("title: '*F*'\nk: first\nonly: |\n  f\n")
            second.write_text("---\nk: second\n...\n")
            text = "---\ntitle: D\n---\n"
            result = json.loads(read(text, "--metadata-file", str(first), f"--metadata-file={second}", "-M", "m=cli").stdout)["meta"]
            # A later file wins over an earlier one, the document over
            # both, and `-M` over all.
            self.assertEqual(result, {"title": inlines(word("D")), "k": inlines(word("second")), "only": {"t": "MetaBlocks", "c": [{"t": "Para", "c": [word("f")]}]},
                                      "m": {"t": "MetaString", "c": "cli"}})
            result = json.loads(read(text, "--metadata-file", str(first), "-M", "title=cli").stdout)["meta"]
            self.assertEqual(result["title"], {"t": "MetaString", "c": "cli"})
            # It applies whatever the input format is.
            html = subprocess.run([CLI, "-f", "html", "-t", "json", "--metadata-file", str(second)], input=b"<p>x</p>", capture_output=True)
            self.assertEqual(json.loads(html.stdout)["meta"], {"k": inlines(word("second"))})
            missing = read("x\n", "--metadata-file", str(Path(folder) / "none.yaml"))
            self.assertEqual(missing.returncode, 98)
            self.assertEqual(missing.stderr.decode(), f"Could not find metadata file '{Path(folder) / 'none.yaml'}'\n")
            first.write_text("- a\n")
            self.assertEqual(read("x\n", "--metadata-file", str(first)).returncode, 64)
            first.write_text("a: [\n")
            bad = read("x\n", "--metadata-file", str(first))
            self.assertEqual(bad.returncode, 64)
            self.assertTrue(bad.stderr.decode().startswith(f'Error parsing YAML metadata at "{first}" (line '), bad.stderr)
            first.write_text("")
            self.assertEqual(json.loads(read("x\n", "--metadata-file", str(first)).stdout)["meta"], {})

    def test_each_extension_can_be_switched_off(self):
        self.assertEqual(len(SWITCHES), 47)
        everything = subprocess.run([CLI, "-f", "markdown", "-t", "json", str(SWITCHED)], capture_output=True)
        self.assertEqual(everything.returncode, 0, everything.stderr)
        for name in SWITCHES:
            with self.subTest(extension=name):
                result = subprocess.run([CLI, "-f", f"markdown-{name}", "-t", "json", str(SWITCHED)], capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), json.loads(without(name).read_text()))
                # The document uses every extension, so each switch shows.
                self.assertNotEqual(result.stdout, everything.stdout)

    @unittest.skipUnless(shutil.which("pandoc"), "needs Pandoc 3.15")
    def test_switched_references_match_pandoc(self):
        for name in SWITCHES:
            with self.subTest(extension=name):
                result = subprocess.run(
                    ["pandoc", "-f", f"markdown-{name}", "-t", "json", str(SWITCHED)], capture_output=True, check=True,
                )
                self.assertEqual(json.loads(result.stdout), json.loads(without(name).read_text()))

    def test_switches(self):
        def through(form, text):
            result = subprocess.run([CLI, "-f", form, "-t", "json"], input=text.encode(), capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)["blocks"]

        quoted = [{"t": "Para", "c": [{"t": "Quoted", "c": [{"t": "DoubleQuote"}, [{"t": "Str", "c": "a"}]]}]}]
        plain = [{"t": "Para", "c": [{"t": "Str", "c": '"a"'}]}]
        self.assertEqual(through("markdown", '"a"'), quoted)
        self.assertEqual(through("markdown-smart", '"a"'), plain)
        # As in Pandoc, `+` wins over `-` wherever the two stand.
        self.assertEqual(through("markdown-smart+smart", '"a"'), quoted)
        self.assertEqual(through("markdown+smart-smart", '"a"'), quoted)
        self.assertEqual(through("markdown-smart-smart", '"a"'), plain)
        # Several at once.
        both = through("markdown-smart-strikeout-subscript", '"a" ~~b~~')
        self.assertEqual(both, [{"t": "Para", "c": [{"t": "Str", "c": '"a"'}, {"t": "Space"}, {"t": "Str", "c": "~~b~~"}]}])
        image = through("markdown-implicit_figures", "![a](b.png)")
        self.assertEqual(image[0]["t"], "Para")
        self.assertEqual(image[0]["c"][0]["t"], "Image")
        # A switch that states the default changes nothing.
        self.assertEqual(through("gfm-smart", '"a"'), plain)
        self.assertEqual(through("commonmark+raw_html", "<b>a</b>"), through("commonmark", "<b>a</b>"))
        self.assertEqual(through("html-smart", "<p>a</p>"), through("html", "<p>a</p>"))

    def test_switches_that_are_refused(self):
        cases = [
            ("markdown+emoji", "Switching the extension 'emoji' on for markdown is not supported yet."),
            ("markdown-smart+hard_line_breaks", "Switching the extension 'hard_line_breaks' on for markdown is not supported yet."),
            ("gfm+smart", "Switching the extension 'smart' on for gfm is not supported yet."),
            ("gfm-footnotes", "Switching the extension 'footnotes' off for gfm is not supported yet."),
            ("commonmark+pipe_tables", "Switching the extension 'pipe_tables' on for commonmark is not supported yet."),
            ("html+smart", "Switching the extension 'smart' on for html is not supported yet."),
            # Pandoc's own message for a name the format does not have.
            ("markdown+nope", "The extension 'nope' is not supported for markdown.\nUse --list-extensions=markdown to list supported extensions."),
            ("markdown+", "The extension '' is not supported for markdown.\nUse --list-extensions=markdown to list supported extensions."),
            ("gfm+grid_tables", "The extension 'grid_tables' is not supported for gfm.\nUse --list-extensions=gfm to list supported extensions."),
            ("json+smart", "The extension 'smart' is not supported for json.\nUse --list-extensions=json to list supported extensions."),
        ]
        for form, message in cases:
            with self.subTest(form=form):
                result = subprocess.run([CLI, "-f", form, "-t", "json"], input=b"a", capture_output=True)
                self.assertEqual(result.returncode, 23)
                self.assertEqual(result.stderr.decode(), message + "\n")
        result = subprocess.run([CLI, "-f", "json", "-t", "html+nope"], input=b"{}", capture_output=True)
        self.assertEqual(result.returncode, 23)
        self.assertIn("The extension 'nope' is not supported for html.", result.stderr.decode())
        # Pandoc's other Markdown formats are not read yet, with or without switches.
        for form in ("markdown_strict", "markdown_mmd", "markdown_phpextra", "markdown_github", "markdown_strict+smart"):
            with self.subTest(form=form):
                result = subprocess.run([CLI, "-f", form, "-t", "json"], input=b"a", capture_output=True)
                self.assertEqual(result.returncode, 21)
                self.assertEqual(result.stderr.decode(), f"Cannot read {form.split('+')[0]} yet.\n")

    def test_list_extensions(self):
        def listed(*options):
            result = subprocess.run([CLI, *options], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.decode().splitlines()

        lines = listed("--list-extensions")
        self.assertEqual(lines, listed("--list-extensions=markdown"))
        self.assertEqual(len(lines), 74)
        # What is on by default can be switched, and nothing else yet.
        self.assertEqual(sorted(line[1:] for line in lines if line.startswith("+")), sorted(SWITCHES))
        self.assertIn("+smart", lines)
        self.assertIn("-emoji (cannot be switched yet)", lines)
        self.assertEqual(listed("--list-extensions=json"), ["-east_asian_line_breaks (cannot be switched yet)"])
        gfm = listed("--list-extensions=gfm")
        self.assertEqual(len(gfm), 30)
        self.assertIn("+footnotes (cannot be switched yet)", gfm)
        self.assertEqual(listed("--list-extensions=html5"), listed("--list-extensions=html"))
        for form in ("commonmark", "html", "latex", "typst"):
            self.assertTrue(all(line.endswith(" (cannot be switched yet)") for line in listed(f"--list-extensions={form}")))
        unknown = subprocess.run([CLI, "--list-extensions=docx"], capture_output=True)
        self.assertEqual(unknown.returncode, 6)
        self.assertIn("docx is not a format that Transfusion reads or writes", unknown.stderr.decode())

    @unittest.skipUnless(shutil.which("pandoc"), "needs Pandoc 3.15")
    def test_extension_lists_match_pandoc(self):
        for form in ("markdown", "gfm", "commonmark", "html", "json", "latex", "typst"):
            with self.subTest(form=form):
                ours = subprocess.run([CLI, f"--list-extensions={form}"], capture_output=True).stdout.decode()
                theirs = subprocess.run(["pandoc", f"--list-extensions={form}"], capture_output=True).stdout.decode()
                self.assertEqual(ours.replace(" (cannot be switched yet)", ""), theirs)

    def test_line_endings_and_tabs(self):
        self.assertEqual(blocks("a\r\nb\r\n"), blocks("a\nb\n"))
        self.assertEqual(blocks("a\tb"), blocks("a b\n"))
        self.assertEqual(blocks(""), [])

    def test_formats_are_selected(self):
        listed = subprocess.run([CLI, "--list-input-formats"], capture_output=True).stdout.decode().split()
        self.assertIn("markdown", listed)
        text = "# A\n\n~~gone~~ H~2~O\n"
        named = subprocess.run([CLI, "--from=markdown", "-t", "json"], input=text.encode(), capture_output=True)
        self.assertEqual(json.loads(named.stdout)["blocks"], blocks(text))
        self.assertIn("Subscript", named.stdout.decode())
        by_gfm = subprocess.run([CLI, "--from=gfm", "-t", "json"], input=text.encode(), capture_output=True)
        self.assertNotIn("Subscript", by_gfm.stdout.decode())
        # A Markdown file without `-f` is Pandoc's Markdown, as is
        # standard input named `-`, and a file Transfusion cannot place.
        source = ROOT / "tests/fixtures/markdown/headings.md"
        by_name = subprocess.run([CLI, "-f", "markdown", "-t", "json", str(source)], capture_output=True)
        by_gfm = subprocess.run([CLI, "-f", "gfm", "-t", "json", str(source)], capture_output=True)
        self.assertNotEqual(by_name.stdout, by_gfm.stdout)
        with tempfile.TemporaryDirectory() as folder:
            for extension in (".md", ".markdown", ".mdown", ".mdwn", ".mkd", ".mkdn", ".rmd", ".Rmd", ".text", ".txt", ".MD", ".unknown"):
                with self.subTest(extension=extension):
                    copy = Path(folder) / ("headings" + extension)
                    copy.write_bytes(source.read_bytes())
                    by_extension = subprocess.run([CLI, "-t", "json", str(copy)], capture_output=True)
                    self.assertEqual(by_extension.stdout, by_name.stdout)
        piped = subprocess.run([CLI, "-t", "json", "-"], input=source.read_bytes(), capture_output=True)
        self.assertEqual(piped.stdout, by_name.stdout)

    def test_what_pandocs_own_tests_showed(self):
        raw = lambda text: {"t": "RawBlock", "c": ["tex", text]}
        word = lambda text: {"t": "Str", "c": text}
        # Between `\makeatletter` and `\makeatother`, `@` belongs to a name.
        section = "\\makeatletter\n\\beamer@ignorenonframefalse\n\\makeatother"
        self.assertEqual(blocks(section + "\n"), [raw(section)])
        self.assertEqual(blocks("\\makeatletter\n\\a@b\n")[0]["t"], "RawBlock")
        self.assertEqual(len(blocks("\\makeatletter\n\\a@b\n")), 2)
        # `\write` takes a stream and a group, `\titleformat` its own arguments.
        self.assertEqual(blocks("\\write18{git --version}\n"), [raw("\\write18{git --version}")])
        self.assertEqual(blocks("\\write\\foo{x}\n"), [raw("\\write\\foo{x}")])
        title = "\\titleformat{\\chapter}[display]{\\bfseries}{\\thechapter{}}{20pt}{\\Huge}"
        self.assertEqual(blocks(title + "\n"), [raw(title)])
        self.assertEqual(blocks("\\titleformat*{\\section}{\\bfseries} x\n"), [raw("\\titleformat*{\\section}{\\bfseries}"), {"t": "Para", "c": [word("x")]}])
        self.assertEqual(blocks("\\titleformat{a}\n"), [{"t": "Para", "c": [word("\\titleformat{a}")]}])
        # `\hypertarget` takes a name and then one thing more, even a letter.
        self.assertEqual(blocks("x \\hypertarget{a} etc\n")[0]["c"][2:], [{"t": "RawInline", "c": ["tex", "\\hypertarget{a} e"]}, word("tc")])
        # A font switch ends before a brace that is never closed.
        self.assertEqual(blocks("\\em a { b\n")[0]["c"][0], {"t": "RawInline", "c": ["tex", "\\em a "]})
        # Two quotes are an empty value, and a third is no value at all.
        self.assertEqual(blocks('[a]{t="" u=""}\n')[0]["c"], [{"t": "Span", "c": [["", [], [["t", ""], ["u", ""]]], [word("a")]]}])
        self.assertEqual(blocks('[a]{t="""}\n')[0]["c"][0]["t"], "Str")
        # A table can start a definition at the very end of the text.
        for end in ("", "\n", "\n\nx\n"):
            with self.subTest(end=end):
                listed = blocks("g\n\n: a  b\n-- --\n1  2" + end)[0]
                self.assertEqual(listed["c"][0][1][0][0]["t"], "Table")
        # A kind of table that fails leaves the count of citations alone.
        table = blocks("a  b\n-- --\n@c 2\n\n@d\n")
        self.assertEqual(table[1]["c"][0]["c"][0][0]["citationNoteNum"], 2)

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
            "ampersands": "&" * 100000,
            "a run of backticks": "`" * 100000,
            "addresses without an end": "[a](<" * 20000 + ">",
            "a long parameter text": "\\def\\a" + "+" * 200010 + "{x}",
            "borders without cells": "+" + "---+" * 10000 + "\n|" + " " * 39999 + "|\n" + "+---+\n" * 10000 + "+" + "---+" * 10000 + "\n",
            "nested": "*a _b " * 300 + "c" + "_ *" * 300,
            "terms": "Term\n: a\n" * 30000,
            "definitions": "T\n" + ": a\n\n" * 30000,
            "definitions in definitions": "T\n" + ": " * 3000 + "x\n",
            "colons": ":" * 100000,
            "lines of a block": "| a\n" * 50000,
            "one long line of a block": "| a\n" + " b\n" * 50000,
            "examples": "".join(f"(@a{index}) x\n" for index in range(30000)),
            "references to examples": "@a " * 100000,
            "note references": "[^a] " * 50000 + "\n\n[^a]: x\n",
            "note texts": "".join(f"[^{index}]: x\n" for index in range(30000)),
            "notes in the text": "^[a] " * 50000,
            "open notes in the text": "^[a " * 50000,
            "notes in notes": "^[" * 5000 + "a" + "]" * 5000,
            "a note that refers to itself": "[^a]: " + "[^a] " * 20000 + "\n\n[^a]\n",
            "keys": "@a " * 100000,
            "citations": "[see @a, p. 3; @b] " * 20000,
            "brackets before a key": "[a " * 50000 + "@x",
            "citations in citations": "[see @a " * 5000 + "]" * 5000,
            "locators in locators": "@a [" * 5000 + "x" + "]" * 5000,
            "many citations in one": "[@a" + "; @b" * 50000,
            "a long prefix": "[" + "see " * 50000 + "@a",
            "open braces in keys": "@{" * 100000,
            "addresses": "a@b.c " * 100000,
            "a long table": "| a | b |\n|---|---|\n" + "| 1 | 2 |\n" * 30000,
            "a wide table": "|" + " a |" * 5000 + "\n|" + "---|" * 5000 + "\n" + ("|" + " 1 |" * 5000 + "\n") * 10,
            "many tables": "| a |\n|---|\n| 1 |\n\n" * 15000,
            "rows without a line of dashes": "| a | b |\n" * 50000,
            "pipes": "|" * 100000,
            "lines of dashes": "|---|\n" * 50000,
            "captions": "Table: x\n\n" * 30000,
            "captions after terms": "Term\n\n: x\n\n" * 20000,
            "a long caption": "Table: " + "word " * 100000 + "\n",
            "backticks in a row": "| " + "`a " * 20000 + "|\n|---|\n",
            "tags in a row": "| " + "<a " * 20000 + "|\n|---|\n",
            "code open over rows": "| `a |\n|---|\n" + "| b |\n" * 30000,
            "a long grid table": "+---+---+---+\n" + "| a | a | a |\n+---+---+---+\n" * 20000,
            "a wide grid table": "+" + "---+" * 3000 + "\n" + ("|" + " a |" * 3000 + "\n+" + "---+" * 3000 + "\n") * 20,
            "many grid tables": "+---+---+\n| a | a |\n+---+---+\n\n" * 10000,
            "a grid of corners": ("+" * 300 + "\n") * 300,
            "borders with no cells": "+-+\n" + ("+" + "-+" * 200 + "\n") * 400,
            "a grid table with no end": "+---+---+\n" + "| a | b |\n" * 30000,
            "a grid table with one long line": "+---+\n| " + "a" * 20000 + "\n" + "| a |\n" * 20000 + "+---+\n",
            "grid tables in grid tables": nested_grid(120),
            "grid lines that end with no width": "+---+\n" + "| a\u0301\u0301\n" * 20000 + "+---+\n",
            "grid borders on a line of cells": "<td>+-+" * 30000,
            "a long simple table": "a   b\n--- ---\n" + "1   2\n" * 30000,
            "a wide simple table": "a " * 5000 + "\n" + "- " * 5000 + "\n" + ("1 " * 5000 + "\n") * 10,
            "many simple tables": "a   b\n--- ---\n1   2\n\n" * 15000,
            "lines of dash groups": "--- ---\n" * 50000,
            "dashes under text": "text\n--- ---\n" * 30000,
            "a long multiline table": "-------\na   b\n--- ---\n" + "1   2\n\n" * 30000 + "-------\n",
            "a multiline table with no end": "-------\na   b\n--- ---\n" + "1   2\n\n" * 30000,
            "a headless table with no end": "--- ---\n" + "1   2\n" * 30000,
            "headings with no dashes": ("-------\n" + "a   b\n" * 200 + "\n") * 150,
            "wide characters in a table": "\u65e5\u672c   \u8a9e\n---- ----\n" + "\u65e5\u672c\u8a9e \u65e5\u672c\u8a9e\n" * 20000,
            "metadata blocks": "---\na: b\n---\n\n" * 20000,
            "open metadata blocks": "---\na: b\n" * 30000,
            "a long list in metadata": "---\na:\n" + "  - x\n" * 50000 + "---\n",
            "a long text in metadata": "---\na: |\n" + "  line *x*\n" * 50000 + "---\n",
            "rules": "---\n\n" * 50000,
            "authors": "% t\n% " + "a; " * 50000 + "\n",
            "a long title": "% t\n" + " x\n" * 50000,
            "quotations in metadata": "---\na: '" + "> " * 3000 + "x'\n---\n",
            "the same heading": "# x\n\n" * 70000,
            "open divisions": "<div>\n" * 30000,
            "open divisions on a line": "<div>" * 50000,
            "open spans": "<span>a " * 50000,
            "two spans and one end": "<span>a <span>a </span> " * 20000,
            "open quotes in tags": "<a b=\"\n" * 50000,
            "open pre": "<pre>\n" * 50000,
            "open comments": "<!-- a\n" * 50000,
            "less than": "a<b " * 100000,
            "cells": "<td>x" * 40000,
            "cells with pipes": "<td>x|" * 40000,
            "cells over dashes": "<td>x" * 40000 + "\n" + "- " * 40000 + "\n",
            "open fences": "::: a\n" * 30000,
            "sections": "<section>\nx\n</section>\n" * 20000,
            "odd opening tags": "<p @x>a" * 20000,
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
            "dollars": "$a " * 60000,
            "dollars and braces": "${" * 300000,
            "math comments": "$a %\n" * 30000,
            "unclosed commands": "\\foo{" * 300000,
            "unclosed options": "\\foo[" * 300000,
            "commands in commands": "\\emph\\textbf" * 300000,
            "commands on lines": "\\textbf\n" * 300000,
            "commands in brackets": "[\\foo{" * 300000,
            "unclosed environments": "\\begin{a}\n" * 100000,
            "environments inside each other": "".join("\\begin{a%d}\n" % index for index in range(50000)),
            "unclosed ConTeXt": "\\startfoo\n" * 100000,
            "headings with labels": "\\section{a}\n" * 100000,
            "macros used often": "\\newcommand{\\y}{Y}\n\n" + "$\\y$ \\y{} " * 100000,
            "macros that double": "".join("\\newcommand{\\m%s}{\\m%s\\m%s}\n\n" % (chr(98 + index), chr(97 + index), chr(97 + index)) for index in range(14))
                                  + "\\newcommand{\\ma}{x}\n\n" + "$\\mo$ \\mo{}\n\n" * 200,
            "long text with braces": "a{" * 900000,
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
                     "-", "- ", "-\n-", "1.", "1. ", "(", "(1", "#.", ">", "> ", ">\n>", "    ", "    a", "- >", "> -", "- - -", "-   \n\n\n    a",
                     "$", "$$", "$$$", "${", "$a", "$\\", "$%", "$a%", "\\a", "\\a{", "\\a[", "\\begin", "\\begin{", "\\begin{a}", "\\end{a}", "\\newcommand", "\\newcommand{", "\\newcommand{\\a}",
                     "\\def", "\\def\\a", "\\def\\a#", "\\let", "\\let\\a", "\\start", "\\start[", "\\startx", "\\verb", "\\verb|", "\\hskip", "\\textbf\\", "\\newcommand{\\a}[9]{#9}\n\n$\\a$",
                     "\\newenvironment{a}{", "\\newcommand{\\a}{#1}\n\n\\a", "\\def\\a#1#3{}\n\n\\a",
                     "<a", "<a ", "<a b", "<a b=", "<a b='", "</", "</a", "<!", "<!-", "<!--", "<!---", "<![CDATA[", "<?", "<?a", "<div", "<div>", "</div>", "<div/>", "<span", "<span>",
                     "</span>", "<pre>", "<pre", "</pre>", "<script>", "<a &", "<a b=&#", "<a b=&#x", "<a b=&x", ":::", "::: a", "::: {", ":::\n:::", "<div>\n</div", "<a><![CDATA[", "<a/",
                     "[^", "[^a", "[^a]", "[^a]:", "[^a]: ", "[^]:", "^[", "^[a", "^[]", "[^a]:\n\n    ", "@a", "-@", "-@a", "@{", "@{a", "@{}", "[@", "[@a", "[@a;", "[@a; ", "[-@",
                     "@a [", "@a [p", "@a []", "[;@a]", "@*", "@a [^b]", "[@a]:", "@a\n[", "[\n@a\n]",
                     "-", "--\n", "- -\n", "a\n-", "a\n-\n", "a\n-\nb", "-\na\n-", "-\na\n-\nb\n-", "--- ---\n", "--- ---\n\n--- ---", "a  b\n-- --\n\u65e5", "\u65e5\n-\n\u65e5",
                     "+", "+-", "+-+", "+-+\n", "+-+\n|", "+-+\n|\n", "+-+\n+", "+-+\n+-+", "++\n++\n", "+-+\n|\n+", "+:+\n| |\n+-+\n", "+-+\n|\u0301", "+-+\n+=", "+-+\n+=+\n+=+\n", " +-+\n |a|\n +-+",
                     "|", "||", "|\n|", "|\n|-", "|\n|-|", "a|\n-|", "|a\n|-\n|", "|\n|-|\n|", "Table:", ":", ": {", "Table: {#i}", "|a|\n|-|\n:", "|`\n|-|", "|$\n|-|", "|\\\n|-|", "|<\n|-|",
                     "---", "---\n", "---\na", "---\na:", "---\n---", "---\n...", "---\na: b\n---", "---\n:\n---\n", "---\n?\n---\n", "%", "% ", "%\n%", "%\n%\n%", "%;", "%\n%;;", "% a\n ",
                     ":", ": ", "a\n:", "a\n: ", "a\n\n:", "~", "a\n~ ", "|", "| ", "|\n|", "| a\n ", "@", "(@", "(@)", "(@) ", "@.", "@a", "(@a)", "9999999999999999999999@. a", "@a-", "a\n: \n: "):
            with self.subTest(text=text):
                result = read(text)
                self.assertEqual(result.returncode, 0, result.stderr[:200])
                json.loads(result.stdout)


if __name__ == "__main__":
    unittest.main()
