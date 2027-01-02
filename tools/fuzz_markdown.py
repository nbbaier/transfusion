"""Feed mixed and damaged Markdown to the reader and report crashes and hangs.

    python3 -B tools/fuzz_markdown.py [--count N] [--seed N] [--seconds N] [--compare]

Each input is made from pieces of the stored documents under
`tests/fixtures/pandoc-markdown` and `tests/fixtures/markdown`: blocks
from several of them in one document, then lines and characters moved,
doubled, dropped and replaced. The reader must answer within `--seconds`
with exit code 0, or with the code of an error it reports on purpose.
A failing input is printed and saved under `--keep`.

With `--compare`, each result is also compared with Pandoc on the
`PATH`, and the number that differ is printed. Differences are expected:
see `docs/markdown.md`.
"""

import argparse
import json
from pathlib import Path
import random
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CLI = str(ROOT / "transfusion")
CORPUS = ROOT / "tests/fixtures/pandoc-markdown"

# Exit codes the reader gives on purpose: bad YAML metadata, and a TeX
# macro that expands to itself.
REPORTED = (0, 64, 91)

MARKS = list("*_`~^[](){}<>#|:+-=\\$@!&\"'%;/.\n\t ") + [
    "\n\n", "    ", "```", "~~~", ":::", "---", "$$", "[^", "^[", "](", "]:", "<div>", "</div>", "<!--", "-->",
    "\\begin{a}", "\\end{a}", "\\newcommand{\\a}{b}", "| ", "+--", "(@)", "1. ", "- ", "> ", "\u00a0", "\u65e5", "\u0301", "\r\n",
]


def pieces():
    """The blocks of every stored document, as text."""
    texts = [path.read_text(encoding="utf-8") for path in sorted((ROOT / "tests/fixtures/markdown").glob("*.md"))]
    stored = json.loads((CORPUS / "commands.json").read_text(encoding="utf-8"))
    texts += [(CORPUS / document["file"]).read_text(encoding="utf-8") for document in stored["documents"]]
    texts += [case["input"] for case in stored["cases"]]
    blocks = []
    for text in texts:
        blocks += [block for block in text.split("\n\n") if block.strip()]
    return blocks


def damaged(text, chance):
    for _ in range(chance.randrange(0, 6)):
        if not text:
            break
        at = chance.randrange(len(text))
        kind = chance.randrange(7)
        if kind == 0:
            text = text[:at] + chance.choice(MARKS) + text[at:]
        elif kind == 1:
            text = text[:at] + text[at + chance.randrange(1, 4):]
        elif kind == 2:
            end = min(len(text), at + chance.randrange(1, 30))
            text = text[:end] + text[at:end] * chance.randrange(1, 4) + text[end:]
        elif kind == 3:
            lines = text.split("\n")
            chance.shuffle(lines)
            text = "\n".join(lines)
        elif kind == 4:
            text = "\n".join(" " * chance.randrange(0, 6) + line for line in text.split("\n"))
        elif kind == 5:
            text = text[:at]
        else:
            text = text[:at] + chance.choice(MARKS) * chance.randrange(2, 40) + text[at:]
    return text


def document(blocks, chance):
    chosen = [damaged(chance.choice(blocks), chance) for _ in range(chance.randrange(1, 7))]
    return chance.choice(["\n\n", "\n\n", "\n"]).join(chosen) + chance.choice(["\n", "", "\n\n"])


def run(count, seed, seconds, compare=False, keep=None):
    """Read `count` documents. Gives the failing inputs and how many differ from Pandoc."""
    chance = random.Random(seed)
    blocks = pieces()
    failures, differing = [], 0
    for number in range(count):
        text = document(blocks, chance)
        data = text.encode("utf-8", "surrogatepass")
        try:
            result = subprocess.run([CLI, "-f", "markdown", "-t", "json"], input=data, capture_output=True, timeout=seconds)
            problem = None if result.returncode in REPORTED else f"exit code {result.returncode}: {result.stderr[:200]!r}"
            if result.returncode == 0:
                json.loads(result.stdout)
        except subprocess.TimeoutExpired:
            result, problem = None, f"no answer in {seconds} seconds"
        except ValueError:
            problem = "the output is not JSON"
        if problem:
            failures.append((number, problem, text))
            if keep:
                keep.mkdir(parents=True, exist_ok=True)
                (keep / f"seed-{seed}-{number}.md").write_bytes(data)
        elif compare and result.returncode == 0:
            # Pandoc takes very long over some damaged input. Those are skipped.
            try:
                theirs = subprocess.run(["pandoc", "-f", "markdown", "-t", "json"], input=data, capture_output=True, timeout=5)
            except subprocess.TimeoutExpired:
                continue
            if theirs.returncode == 0 and json.loads(theirs.stdout) != json.loads(result.stdout):
                differing += 1
                if keep:
                    keep.mkdir(parents=True, exist_ok=True)
                    (keep / f"differs-{seed}-{number}.md").write_bytes(data)
    return failures, differing


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--count", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--seconds", type=float, default=20)
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--keep", type=Path, default=None, help="a folder for the inputs that fail")
    options = parser.parse_args()
    failures, differing = run(options.count, options.seed, options.seconds, options.compare, options.keep)
    for number, problem, text in failures:
        print(f"--- input {number}: {problem}\n{text!r}")
    print(f"{options.count} read, {len(failures)} failed" + (f", {differing} differ from Pandoc" if options.compare else ""))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
