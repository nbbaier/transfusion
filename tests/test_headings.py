"""Run the promotion example as an external Pandoc filter."""

import json
import subprocess
import unittest
from pathlib import Path

from pandoc_json import structural_json, tagged_nodes


ROOT = Path(__file__).resolve().parents[1]


class HeadingFilter(unittest.TestCase):
    def test_promote_nested_headings(self):
        source = (ROOT / "tests/fixtures/headings.json").read_bytes()
        expected = json.loads(source)
        # Explicit expected levels by identifier, including the unchanged title.
        levels = {
            "title": 1, "metadata": 2, "note": 1, "list": 3, "division": 1,
            "figure": 4, "caption": 2, "table-caption": 3, "cell": 5,
        }
        for node in tagged_nodes(expected):
            if node["t"] == "Header":
                header = node["c"]
                header[0] = levels.pop(header[1][0])
        self.assertFalse(levels, f"Missing headings: {levels}")

        reference = structural_json(json.dumps(expected))
        promote = str(ROOT / "examples/promote")
        direct = subprocess.check_output([promote, "json"], input=source)
        self.assertEqual(structural_json(direct), reference)

        integrated = subprocess.check_output(
            ["pandoc", "-f", "json", "-t", "json", "--filter", promote],
            input=source,
        )
        self.assertEqual(structural_json(integrated), reference)


if __name__ == "__main__":
    unittest.main()
