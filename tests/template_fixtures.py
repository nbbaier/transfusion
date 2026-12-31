"""Find the template fixtures, or rebuild their stored Pandoc 3.15 output.

    python3 -B tests/template_fixtures.py
"""

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "tests/fixtures/templates"
DOCUMENT = TEMPLATES / "document.json"

# Pandoc's options for each output format. With a template Pandoc writes
# math as MathML unless a method is named, and Transfusion writes it as
# MathJax expects.
FORMATS = {
    "html": ("--wrap=none", "--math-method=mathjax", "--syntax-highlighting=none"),
    "latex": ("--wrap=none", "--syntax-highlighting=none"),
    "typst": ("--wrap=none",),
}

# Each case is a template in the fixture directory and the options that
# both programs take.
CASES = {
    "variables": ("variables.tpl",),
    "conditionals": ("conditionals.tpl",),
    "loops": ("loops.tpl",),
    "pipes": ("pipes.tpl",),
    "nesting": ("nesting.tpl",),
    "layout": ("layout.tpl",),
    "partials": ("partials.tpl",),
    "settings": ("settings.tpl",),
    "settings-variables": (
        "settings.tpl", "-V", "title=Override", "-V", "keywords=a", "-V", "keywords=b", "-V", "flag",
    ),
    "settings-metadata": (
        "settings.tpl", "-M", "date=1 May 2027", "-M", "tags=x", "-M", "tags=y & z",
        "-M", "draft=false", "-M", "flag", "-M", "plain:TRUE",
    ),
    "settings-spellings": (
        "settings.tpl", "--variable=colon:c=d", "-Vplain=p", "--metadata=title=M *title*",
        "-Mdate:d", "-V", "body=B", "-M", "body-note=n",
    ),
    "settings-empty": ("settings.tpl", "-M", "keywords=k", "-V", "draft=", "-V", "tags=", "-M", "title="),
}


def stored(name, to):
    return TEMPLATES / "expected" / f"{name}.{to}"


def arguments(name, to):
    template, *options = CASES[name]
    return ["-f", "json", "-t", to, "--wrap=none", "--template", template, *options]


def pandoc(name, to):
    # Templates are named relative to the fixture directory.
    return subprocess.check_output(
        ["pandoc", *arguments(name, to), *FORMATS[to]], input=DOCUMENT.read_bytes(), cwd=TEMPLATES
    )


if __name__ == "__main__":
    (TEMPLATES / "expected").mkdir(exist_ok=True)
    for name in CASES:
        for to in FORMATS:
            stored(name, to).write_bytes(pandoc(name, to))
