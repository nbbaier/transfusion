"""Build tests/fixtures/pandoc-markdown from a checkout of Pandoc 3.15.

    python3 -B tools/pandoc_markdown_corpus.py PATH_TO_PANDOC

Copies Pandoc's own Markdown test documents, and takes each case with
Markdown input out of `test/command/*.md`. Pandoc 3.15 must be on the
`PATH`: each input is stored with the JSON Pandoc reads from it.
"""

import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

from markdown_fixtures import SWITCHES  # noqa: E402

CORPUS = ROOT / "tests/fixtures/pandoc-markdown"

# Pandoc's whole documents, by their path under `test`, and the line
# width its own tests read them with.
DOCUMENTS = (
    ("testsuite.txt", None),
    ("markdown-reader-more.txt", None),
    ("markdown-citations.txt", None),
    ("pipe-tables.txt", 80),
    ("tables.txt", 80),
    ("lhs-test.markdown", None),
    ("tables.markdown", None),
    ("writer.markdown", None),
)

CASE = re.compile(r"(?ms)^(`{3,})\s*\n% (pandoc[^\n]*)\n(.*?)^\1[ \t]*$")


def pandoc(text, form, columns):
    command = ["pandoc", "-f", form, "-t", "json"]
    if columns:
        command.append(f"--columns={columns}")
    return json.loads(subprocess.run(command, input=text.encode(), capture_output=True, check=True).stdout)


def reading(command):
    """The input format and the line width a test's command line asks for."""
    try:
        words = shlex.split(command)
    except ValueError:
        words = command.split()
    form, columns, at = "markdown", None, 1
    while at < len(words):
        word = words[at]
        if word in ("-f", "-r", "--from", "--read", "--columns") and at + 1 < len(words):
            if word == "--columns":
                columns = int(words[at + 1])
            else:
                form = words[at + 1]
            at += 2
            continue
        if word.startswith(("--from=", "--read=")):
            form = word.split("=", 1)[1]
        elif word.startswith(("-f", "-r")) and not word.startswith("--") and len(word) > 2:
            form = word[2:]
        elif word.startswith("--columns="):
            columns = int(word.split("=", 1)[1])
        at += 1
    return form, columns


def switchable(form):
    """Whether `form` is `markdown` with only extensions Transfusion can switch."""
    parts = re.split(r"(?=[+-])", form)
    return parts[0] == "markdown" and all(part[1:] in SWITCHES for part in parts[1:])


def command_cases(tests):
    cases, left_out = [], []
    for path in sorted(tests.glob("*.md")):
        number = 0
        for match in CASE.finditer(path.read_text(encoding="utf-8")):
            body = "\n" + match.group(3)
            if "\n^D\n" not in body:
                continue
            number += 1
            form, columns = reading(match.group(2))
            if re.split(r"[+-]", form)[0] != "markdown":
                continue
            if not switchable(form):
                left_out.append({"file": path.name, "number": number, "format": form})
                continue
            text = body.split("\n^D\n", 1)[0][1:] + "\n"
            cases.append({
                "file": path.name, "number": number, "format": form, "columns": columns,
                "input": text, "expected": pandoc(text, form, columns),
            })
    return cases, left_out


def main():
    source = Path(sys.argv[1]) / "test"
    documents = []
    for name, columns in DOCUMENTS:
        text = (source / name).read_bytes()
        (CORPUS / name).write_bytes(text)
        stored = CORPUS / (name + ".json")
        stored.write_text(json.dumps(pandoc(text.decode(), "markdown", columns), ensure_ascii=False) + "\n")
        documents.append({"file": name, "columns": columns})
    cases, left_out = command_cases(source / "command")
    (CORPUS / "commands.json").write_text(json.dumps(
        {"documents": documents, "cases": cases, "left_out": left_out}, ensure_ascii=False, indent=0,
    ) + "\n")
    print(f"{len(documents)} documents, {len(cases)} cases, {len(left_out)} left out")


if __name__ == "__main__":
    main()
