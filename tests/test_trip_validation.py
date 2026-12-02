import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.validate_trip import load_trip

ROOT = Path(__file__).resolve().parents[1]


class TripValidationTests(unittest.TestCase):
    def test_current_trip(self):
        load_trip(ROOT / "trip.json")

    def test_rejects_invalid_input(self):
        valid = (ROOT / "trip.json").read_text(encoding="utf-8")
        edits = {
            "missing meetup": lambda trip: trip["events"][0].pop("location"),
            "out of order": lambda trip: trip["events"][1].update(time="08:00"),
            "unknown field": lambda trip: trip.update(reservation_number="PRIVATE"),
            "unsafe URL": lambda trip: trip["official_links"].update(
                parking="https://www.premiumoutlets.co.jp@example.com/"
            ),
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trip.json"
            for name, edit in edits.items():
                with self.subTest(name=name):
                    trip = json.loads(valid)
                    edit(trip)
                    path.write_text(json.dumps(trip), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_trip(path)
            path.write_text(valid.replace('"title":', '"title": "duplicate", "title":', 1))
            with self.assertRaisesRegex(ValueError, "duplicate fields"):
                load_trip(path)

    def test_cli_failure_preserves_previous_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "scripts").mkdir()
            validator = root / "scripts" / "validate_trip.py"
            validator.write_bytes((ROOT / "scripts" / validator.name).read_bytes())
            (root / "trip.json").write_text("{}")
            (root / "out").mkdir()
            previous = root / "out" / "overview.html"
            previous.write_text("previous release")

            result = subprocess.run([sys.executable, str(validator)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Trip validation failed", result.stderr)
            self.assertEqual(previous.read_text(), "previous release")
