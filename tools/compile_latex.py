"""Compile the standalone LaTeX that Transfusion writes for each fixture.

    python3 -B tools/compile_latex.py [--engine pdflatex] [FILE.json ...]

Needs a TeX installation with pdflatex and lualatex. On Debian or Ubuntu:

    apt-get install texlive-latex-extra texlive-luatex lmodern \\
        texlive-fonts-recommended texlive-lang-german texlive-lang-french texlive-lang-arabic

Images are not read: graphicx runs in draft mode, so a fixture may name a
file that does not exist. Prints one line per fixture that does not
compile. Exits with 1 if one fails that is not listed below, or if a listed
one compiles.
"""

from pathlib import Path
import argparse
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
ENGINES = ("pdflatex", "lualatex")

# Fixtures that do not compile in either engine, and why. Pandoc 3.15
# writes the same LaTeX for each. Most are there to test odd input.
EXPECTED = {
    "authors.json": "page and font settings written for Typst",
    "blocks-table.json": "a block quote in a cell that spans rows",
    "block-markup.json": "raw LaTeX that names an unknown command",
    "empty-content.json": "an image in a heading or caption that is not protected",
    "heading-levels.json": "a heading of level 0, a chapter, in an article",
    "images-links.json": "an SVG image, which needs the file and Inkscape",
    "inline-markup.json": "an SVG image, which needs the file and Inkscape",
    "language-tags.json": "a combining character straight after a command",
    "list-edges.json": "lists nested more than four deep",
    "literal-edges.json": "raw LaTeX that names an unknown command",
    "markdown-tables.json": "a caption on a table that is not numbered",
    "raised-notes.json": "a note of two paragraphs in a heading",
    "sections.json": "a bibliography entry outside the bibliography",
    "table-spans.json": "a caption on a table that is not numbered",
}

# Fixtures with characters that pdflatex has no glyph for.
LUALATEX_ONLY = {"literal-content.json"}


def sources():
    found = [*FIXTURES.glob("*.json"), *FIXTURES.glob("writers/*.json"), *FIXTURES.glob("standalone/*.json")]
    return sorted(path for path in found if b'"blocks"' in path.read_bytes())


def failure(source, engine):
    """The first error of a compilation, or None."""
    written = subprocess.run(
        [ROOT / "transfusion", "-f", "json", "-t", "latex", "-s", source], capture_output=True
    )
    if written.returncode != 0:
        return "not written: " + written.stderr.decode().strip()
    with tempfile.TemporaryDirectory() as directory:
        Path(directory, "document.tex").write_bytes(written.stdout)
        run = subprocess.run(
            [engine, "-interaction=nonstopmode", "-halt-on-error", "-draftmode",
             r"\PassOptionsToPackage{draft}{graphicx}\input{document.tex}"],
            cwd=directory, capture_output=True,
        )
        if run.returncode == 0:
            return None
        log = run.stdout.decode(errors="replace").splitlines()
        errors = [i for i, line in enumerate(log) if line.startswith("!")]
        return " ".join(log[errors[0]:errors[0] + 3]) if errors else "failed without an error line"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--engine", choices=ENGINES, action="append")
    parser.add_argument("files", nargs="*", type=Path)
    arguments = parser.parse_args()
    failed = 0
    count = 0
    for source in arguments.files or sources():
        for engine in arguments.engine or ENGINES:
            count += 1
            error = failure(source.resolve(), engine)
            expected = source.name in EXPECTED or (engine == "pdflatex" and source.name in LUALATEX_ONLY)
            if error:
                print(f"{source.name} ({engine}): {error}")
            if bool(error) != expected:
                failed += 1
                print(f"{source.name} ({engine}): {'failed' if error else 'compiled'} unexpectedly")
    print(f"{count} compilations, {failed} unexpected")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
