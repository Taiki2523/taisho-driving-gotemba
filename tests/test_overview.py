import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class OverviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for folder in ("scripts", "templates"):
            shutil.copytree(ROOT / folder, self.root / folder)
        self.trip = json.loads((ROOT / "trip.json").read_text(encoding="utf-8"))
        self.dist = self.root / "dist"
        self.overview = self.dist / "overview.html"

    def build(self):
        (self.root / "trip.json").write_text(json.dumps(self.trip), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(self.root / "scripts" / "build_overview.py")],
            capture_output=True, text=True,
        )

    def build_page(self):
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        return self.overview.read_text(encoding="utf-8")

    def test_itinerary_and_distribution(self):
        page = self.build_page()
        for text in ("2026年12月12日（土）", "8:15", "JR川崎駅中央東口改札外",
                     "10:40", "15:20", "15:30", "18:15", "18:30", "概算", "確定",
                     "13,110", "約3,278", "手配中", "電車・食事・買い物"):
            self.assertIn(text, page)
        for url in self.trip["official_links"].values():
            self.assertIn(url, page)
        self.assertEqual({p.name for p in self.dist.iterdir()}, {"index.html", "overview.html"})
        self.assertIn('href="overview.html"', (self.dist / "index.html").read_text())

    def test_escapes_text_and_attributes(self):
        self.trip["title"] = '<script>"&</script>'
        self.trip["events"][0]["location"] = '<改札>&'
        self.trip["official_links"]["road"] += '?q="&source=test'
        page = self.build_page()
        self.assertIn("&lt;script&gt;&quot;&amp;&lt;/script&gt;", page)
        self.assertIn("&lt;改札&gt;&amp;", page)
        self.assertIn('?q=&quot;&amp;source=test', page)
        self.assertNotIn("<script>", page)

    def test_updates_and_unchanged_rebuild(self):
        original = self.build_page()
        self.trip["vehicle_status"] = "confirmed"
        self.trip["updated_at"] = "2026-12-03T17:00:00+09:00"
        changed = self.build_page()
        self.assertNotEqual(original, changed)
        self.assertIn("手配済み", changed)
        self.assertIn("2026年12月03日 17:00 JST", changed)
        self.assertEqual(changed, self.build_page())

    def test_invalid_data_keeps_previous_output(self):
        original = self.build_page()
        valid = json.dumps(self.trip)
        edits = {
            "missing meetup": lambda t: t["events"][0].pop("location"),
            "out of order": lambda t: t["events"][1].update(time="08:00"),
            "unknown field": lambda t: t.update(reservation_number="PRIVATE"),
            "unsafe URL": lambda t: t["official_links"].update(
                parking="https://www.premiumoutlets.co.jp@example.com/"
            ),
        }
        for name, edit in edits.items():
            with self.subTest(name=name):
                self.trip = json.loads(valid)
                edit(self.trip)
                self.assertNotEqual(self.build().returncode, 0)
                self.assertEqual(original, self.overview.read_text(encoding="utf-8"))

    def test_refuses_extra_files_in_distribution(self):
        original = self.build_page()
        (self.dist / "private.json").write_text("{}")
        self.assertNotEqual(self.build().returncode, 0)
        self.assertEqual(original, self.overview.read_text(encoding="utf-8"))
