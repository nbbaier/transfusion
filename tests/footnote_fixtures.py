"""Rebuild the stored Pandoc 3.15 JSON of the GFM footnote cases.

    python3 -B tests/footnote_fixtures.py

`tests/fixtures/gfm/footnote-cases.json` maps each source to the blocks that
`pandoc -f gfm` reads from it. To add a case, add its source with any value
and run this.
"""

import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "tests/fixtures/gfm/footnote-cases.json"


def cases():
    return json.loads(CASES.read_text(encoding="utf-8"))


def pandoc_blocks(source):
    command = ["pandoc", "-f", "gfm", "--preserve-tabs", "-t", "json"]
    return json.loads(subprocess.check_output(command, input=source.encode()))["blocks"]


def main():
    stored = {source: pandoc_blocks(source) for source in cases()}
    CASES.write_text(json.dumps(stored, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(stored)} cases")


if __name__ == "__main__":
    main()
