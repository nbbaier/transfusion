"""Rebuild the stored Pandoc 3.15 results of the GFM metadata cases.

    python3 -B tests/metadata_fixtures.py

`tests/fixtures/gfm/metadata-cases.json` maps each source to what
`pandoc -f gfm` reads from it: the metadata and the blocks, or the exit
code where Pandoc refuses the YAML. To add a case, add its source with any
value and run this.
"""

import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "tests/fixtures/gfm/metadata-cases.json"


def cases():
    return json.loads(CASES.read_text(encoding="utf-8"))


def read_with(command, source):
    """The metadata and blocks that a command reads, or its exit code."""
    result = subprocess.run(command, input=source.encode(), capture_output=True)
    if result.returncode:
        return {"exit": result.returncode}
    document = json.loads(result.stdout)
    return {"meta": document["meta"], "blocks": document["blocks"]}


def pandoc_reads(source):
    return read_with(["pandoc", "-f", "gfm", "--preserve-tabs", "-t", "json"], source)


def main():
    stored = {source: pandoc_reads(source) for source in cases()}
    CASES.write_text(json.dumps(stored, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(stored)} cases")


if __name__ == "__main__":
    main()
