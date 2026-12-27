"""Load the specification examples, or rebuild a fixture from a specification's spec.txt.

    python3 -B tests/spec_examples.py commonmark-0.31.2 path/to/spec.txt
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
CLI = str(ROOT / "transfusion")
FIXTURES = ROOT / "tests/fixtures/spec"
FENCE = "`" * 32


def dialect(name):
    """The fixture `gfm-0.29.jsonl` holds examples for `-f gfm`."""
    return name.split("-")[0]


def load(name):
    with open(FIXTURES / f"{name}.jsonl", encoding="utf-8") as lines:
        return [json.loads(line) for line in lines]


def extract(text):
    """Yield the examples of a spec.txt in the format both specifications share."""
    section, number, lines = "", 0, iter(text.split("\n"))
    for line in lines:
        if re.match(r"#{1,6} ", line):
            section = line.lstrip("#").strip()
        if not line.startswith(FENCE + " example"):
            continue
        source = []
        for line in lines:
            if line == ".":
                break
            source.append(line + "\n")
        for line in lines:
            if line == FENCE:
                break
        number += 1
        # The specifications print a tab as an arrow.
        yield {"example": number, "section": section, "markdown": "".join(source).replace("→", "\t")}


def run_all(command, examples):
    """Run `command` once per example, feeding it the Markdown source."""
    def run(example):
        return subprocess.run(
            command, input=example["markdown"].encode(), capture_output=True, timeout=60
        )
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(run, examples))


def pandoc_command(name):
    return ["pandoc", "-f", dialect(name), "--preserve-tabs", "-t", "json"]


def main(name, spec):
    examples = list(extract(Path(spec).read_text(encoding="utf-8")))
    for example, result in zip(examples, run_all(pandoc_command(name), examples)):
        result.check_returncode()
        example["pandoc"] = json.loads(result.stdout)
    with open(FIXTURES / f"{name}.jsonl", "w", encoding="utf-8") as out:
        for example in examples:
            out.write(json.dumps(example, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"{name}: {len(examples)} examples")


if __name__ == "__main__":
    main(*sys.argv[1:])
