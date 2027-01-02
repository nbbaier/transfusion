"""Compile the standalone Typst that Transfusion writes for each fixture.

    python3 -B tools/compile_typst.py [--typst PATH] [FILE.json ...]

Needs the `typst` program, from https://github.com/typst/typst/releases.
Images are replaced by empty boxes. Prints one line per fixture that does not compile. Exits with 1 if one
fails that is not listed below, or if a listed one compiles.
"""

from pathlib import Path
import argparse
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"

# Fixtures that do not compile, and why. Pandoc 3.15 writes the same Typst
# for each, apart from math.
EXPECTED = {
    "authors.json": "a bibliography file that does not exist",
    "book.json": "a bibliography file that does not exist",
    "block-markup.json": "a link to an identifier that is not in the document",
    "citations.json": "citations without a bibliography",
    "images-links.json": "an image width in picas, a unit Typst lacks",
    "inline-markup.json": "a link to an identifier that is not in the document",
    "language-tags.json": "a language tag that Typst does not accept",
    "raised-notes.json": "a link to an identifier that is not in the document",
    "table-spans.json": "a table head whose only row has no cells",
    "typst-markup.json": "raw Typst that names an unknown variable",
}


PLACEHOLDER = b"#let image(..arguments) = box(width: 1em, height: 1em)\n"


def sources():
    found = [*FIXTURES.glob("*.json"), *FIXTURES.glob("writers/*.json"), *FIXTURES.glob("standalone/*.json")]
    return sorted(path for path in found if b'"blocks"' in path.read_bytes())


def failure(source, typst):
    """The first error of a compilation, or None."""
    written = subprocess.run(
        [ROOT / "transfusion", "-f", "json", "-t", "typst", "-s", source], capture_output=True
    )
    if written.returncode != 0:
        return "not written: " + written.stderr.decode().strip()
    with tempfile.TemporaryDirectory() as directory:
        # Images are not read, so a fixture may name a file that does not exist.
        Path(directory, "document.typ").write_bytes(PLACEHOLDER + written.stdout)
        run = subprocess.run([typst, "compile", "document.typ"], cwd=directory, capture_output=True)
        if run.returncode == 0:
            return None
        lines = run.stderr.decode(errors="replace").splitlines()
        errors = [line for line in lines if line.startswith("error")]
        return errors[0] if errors else "failed without an error line"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--typst", default="typst")
    parser.add_argument("files", nargs="*", type=Path)
    arguments = parser.parse_args()
    failed = 0
    count = 0
    for source in arguments.files or sources():
        count += 1
        error = failure(source.resolve(), arguments.typst)
        if error:
            print(f"{source.name}: {error}")
        if bool(error) != (source.name in EXPECTED):
            failed += 1
            print(f"{source.name}: {'failed' if error else 'compiled'} unexpectedly")
    print(f"{count} compilations, {failed} unexpected")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
