"""Run the promotion example as an external Pandoc filter."""

import json
import subprocess
import unittest
from pathlib import Path

from pandoc_json import structural_json


ROOT = Path(__file__).resolve().parents[1]


def headings(value):
    """Find headers by JSON shape, independently of Blood's typed walk."""
    if isinstance(value, dict):
        if value.get("t") == "Header":
            yield value["c"]
        for child in value.values():
            yield from headings(child)
    elif isinstance(value, list):
        for child in value:
            yield from headings(child)


class HeadingFilter(unittest.TestCase):
    def test_promote_nested_headings(self):
        source = (ROOT / "tests/fixtures/headings.json").read_bytes()
        expected = json.loads(source)
        # Explicit expected levels by identifier, including the unchanged title.
        levels = {
            "title": 1, "metadata": 2, "note": 1, "list": 3, "division": 1,
            "figure": 4, "caption": 2, "table-caption": 3, "cell": 5,
        }
        for header in headings(expected):
            header[0] = levels.pop(header[1][0])
        self.assertFalse(levels, f"Missing headings: {levels}")

        actual = subprocess.check_output(
            ["pandoc", "-f", "json", "-t", "json", "--filter", str(ROOT / "examples/promote")],
            input=source,
        )
        self.assertEqual(structural_json(actual), structural_json(json.dumps(expected)))


if __name__ == "__main__":
    unittest.main()
