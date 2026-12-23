"""Run the promotion example as an external Pandoc filter."""

import json
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class HeadingFilter(unittest.TestCase):
    def test_promote_nested_heading_only(self):
        source = (ROOT / "tests/fixtures/headings.json").read_bytes()
        expected = json.loads(source)
        note = expected["blocks"][1]["c"][0]
        note["c"][0]["c"][0] = 1

        actual = subprocess.check_output(
            ["pandoc", "-f", "json", "-t", "json", "--filter", str(ROOT / "examples/promote")],
            input=source,
        )
        self.assertEqual(json.loads(actual), expected)


if __name__ == "__main__":
    unittest.main()
