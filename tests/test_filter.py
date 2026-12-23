"""Exercise the compiled filter against Pandoc 3.15, JSON API [1, 24]."""

import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
FILTER = str(ROOT / "transfusion")
FIXTURES = ROOT / "tests/fixtures"


class IdentityFilter(unittest.TestCase):
    def test_round_trips(self):
        fixtures = sorted(FIXTURES.glob("*.json"))
        self.assertTrue(fixtures)
        for fixture in fixtures:
            with self.subTest(fixture=fixture.name):
                self.check_round_trip(fixture.read_bytes())

    def check_round_trip(self, source):
        original = json.loads(source)
        self.assertEqual(original["pandoc-api-version"], [1, 24])

        filtered = subprocess.check_output([FILTER, "html"], input=source)
        self.assertEqual(json.loads(filtered), original)

        pandoc = ["pandoc", "-f", "json", "-t", "json"]
        reread = subprocess.check_output(pandoc, input=filtered)
        self.assertEqual(json.loads(reread), original)

        integrated = subprocess.check_output([*pandoc, "--filter", FILTER], input=source)
        self.assertEqual(json.loads(integrated), original)


if __name__ == "__main__":
    unittest.main()
