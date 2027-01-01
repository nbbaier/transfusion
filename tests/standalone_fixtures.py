"""Find the standalone fixtures, or rebuild their stored Pandoc 3.15 output.

    python3 -B tests/standalone_fixtures.py
"""

from pathlib import Path
import subprocess

from writer_fixtures import reference_input


ROOT = Path(__file__).resolve().parents[1]
STANDALONE = ROOT / "tests/fixtures/standalone"

# Pandoc's own options. Transfusion writes math as MathJax expects, which
# is not Pandoc's default.
PANDOC = ("--math-method=mathjax", "--syntax-highlighting=none")

# Each case is the options that both programs take, run in the fixture
# directory. `document.json` has a title block, math, a note and a
# bibliography. `plain.json` has one paragraph and no metadata.
# `book.json` sets the class, fonts, geometry and language and uses every
# package the LaTeX template loads on demand. `right-to-left.json` and
# `languages.json` name languages and a text direction. `authors.json`
# has authors with affiliations, page and font settings and a bibliography.
# `outline.json` has headings four levels deep, some of them unnumbered or
# unlisted, and one with a link and a note.
CASES = {
    "page": ("document.json", "-s", "-t", "html", "--wrap=none"),
    "page-wrapped": ("document.json", "-s", "-t", "html"),
    "untitled": ("plain.json", "-s", "-t", "html", "--wrap=none"),
    "options": (
        "plain.json", "-t", "html", "--wrap=none", "-c", "a.css", "--css=b's.css", "-T", "Pre & fix",
        "-H", "header.html", "-B", "before.html", "--include-after-body=after.html",
    ),
    "mathjax-address": (
        "document.json", "-s", "-t", "html", "--wrap=none", "--math-method=mathjax:https://example.org/mathjax.js?config=x",
    ),
    "overrides": (
        "document.json", "--standalone", "-t", "html", "--wrap=none",
        "-M", "pagetitle=Custom", "-V", "lang=de", "-M", "date=2020-01-01", "-M", "author=Solo",
    ),
    "two-inputs": ("plain.json", "document.json", "-s", "-t", "html", "--wrap=none", "-M", "title="),
    "named-template": ("plain.json", "-t", "html", "--wrap=none", "--template", "default.html5"),
    "latex-page": ("document.json", "-s", "-t", "latex", "--wrap=none"),
    "latex-untitled": ("plain.json", "-s", "-t", "latex"),
    "latex-book": ("book.json", "-s", "-t", "latex"),
    "latex-book-fragment": ("book.json", "-t", "latex"),
    "latex-right-to-left": ("right-to-left.json", "-s", "-t", "latex"),
    "latex-languages": ("languages.json", "-s", "-t", "latex", "--wrap=preserve"),
    "latex-variables": (
        "plain.json", "-s", "-t", "latex", "-V", "documentclass=report", "-V", "csquotes", "-V", "lang=fr",
        "-V", "geometry=a4paper", "-V", "fontsize=10pt", "-V", "margin-left=1in", "-V", "margin-bottom=2in",
        "-V", "papersize=A5", "-V", "bibliography=a_b.bib", "-V", "urlcolor=red", "-M", "title=Tea, and milk",
        "-M", "author=A", "-M", "author=B",
    ),
    "latex-pdf-standard": (
        "plain.json", "-s", "-t", "latex", "-V", "pdfstandard=PDF/A-2b", "-V", "pdfstandard=ua-1",
        "-V", "pdfstandard=nope", "-V", "lang=en-GB",
    ),
    "typst-page": ("document.json", "-s", "-t", "typst", "--wrap=none"),
    "typst-untitled": ("plain.json", "-s", "-t", "typst"),
    "typst-authors": ("authors.json", "-s", "-t", "typst"),
    "typst-languages": ("right-to-left.json", "-s", "-t", "typst", "-M", "lang=zh-Hant-TW", "-M", "abstract=A"),
    "typst-variables": (
        "plain.json", "-s", "-t", "typst", "-V", "lang=en-gb", "-V", "margin=1cm", "-V", "papersize=a4",
        "-V", "columns=3", "-V", "section-numbering=1.1", "-V", "mainfont=Libertinus Serif", "-V", "fontsize=11pt",
        "-V", "bibliography=a.bib", "-V", "csl=ieee", "-M", "title=T", "-M", "author=A", "-M", "author=B",
    ),
    "html-contents": ("outline.json", "-s", "-t", "html", "--toc", "-N"),
    "html-contents-depth": ("outline.json", "-s", "-t", "html", "--wrap=none", "--table-of-contents", "--toc-depth=2"),
    "html-numbers": ("outline.json", "-t", "html", "--number-sections", "--wrap=none"),
    "html-number-offset": ("outline.json", "-t", "html", "--number-offset=2,5", "--toc"),
    "html-section-divs": ("outline.json", "-t", "html", "--section-divs", "-N"),
    "html-shift-up": ("outline.json", "-s", "-t", "html", "--shift-heading-level-by=-1", "--toc", "--wrap=none", "-M", "title="),
    "html-shift-down": ("outline.json", "-t", "html", "--shift-heading-level-by=4", "-N"),
    "latex-contents": ("outline.json", "-s", "-t", "latex", "--toc", "--toc-depth=2", "-N"),
    "latex-chapters": ("outline.json", "-s", "-t", "latex", "--top-level-division=chapter", "--toc"),
    "latex-parts": ("outline.json", "-t", "latex", "--top-level-division=part"),
    "latex-sections-in-a-book": ("outline.json", "-t", "latex", "--top-level-division=section", "-V", "documentclass=book"),
    "typst-contents": ("outline.json", "-s", "-t", "typst", "--toc", "--toc-depth=2", "-N"),
    "latex-includes": ("plain.json", "-t", "latex", "-H", "header.html", "-B", "before.html", "-A", "after.html"),
}


def output_format(name):
    options = CASES[name]
    return options[options.index("-t") + 1]


def stored(name):
    return STANDALONE / "expected" / f"{name}.{output_format(name)}"


def pandoc(name):
    options = [option for option in CASES[name] if not option.startswith("--math-method")]
    methods = [option for option in CASES[name] if option.startswith("--math-method")]
    if output_format(name) == "html":
        options += methods or PANDOC[:1]
    if output_format(name) == "typst":
        # Pandoc translates formulas and Transfusion keeps their source.
        document = reference_input((STANDALONE / options[0]).read_bytes(), "typst")
        return subprocess.check_output(
            ["pandoc", "-f", "json", *options[1:]], input=document, cwd=STANDALONE, stderr=subprocess.DEVNULL
        )
    return subprocess.check_output(["pandoc", *options, PANDOC[1]], cwd=STANDALONE, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    (STANDALONE / "expected").mkdir(exist_ok=True)
    for name in CASES:
        stored(name).write_bytes(pandoc(name))
