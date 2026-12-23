"""Exercise the compiled filter against Pandoc 3.15, JSON API [1, 24]."""

import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
FILTER = str(ROOT / "transfusion")
NOTE = (ROOT / "tests/fixtures/pandoc-3.15-note.json").read_bytes()


class IdentityFilter(unittest.TestCase):
    def test_nested_note(self):
        original = json.loads(NOTE)
        self.assertEqual(original["pandoc-api-version"], [1, 24])

        filtered = subprocess.check_output([FILTER, "html"], input=NOTE)
        self.assertEqual(json.loads(filtered), original)

        pandoc = ["pandoc", "-f", "json", "-t", "json"]
        reread = subprocess.check_output(pandoc, input=filtered)
        self.assertEqual(json.loads(reread), original)

        integrated = subprocess.check_output([*pandoc, "--filter", FILTER], input=NOTE)
        self.assertEqual(json.loads(integrated), original)


if __name__ == "__main__":
    unittest.main()
