import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PREFIX = "/taisho-driving-gotemba/"
FRAMEWORK_OUTPUT = re.compile(
    r"(?:_next/static/(?:chunks/[\w.-]+\.(?:css|js)|[\w-]+/_[\w]+Manifest\.js)"
    r"|(?:(?:overview|_not-found)/)?__next\.[\w.-]+\.txt"
    r"|(?:index|overview|_not-found)\.txt"
    r"|(?:index|overview|404|_not-found)\.html)"
)
PRIVATE_FIELD = re.compile(
    r'participant[_ -]?names?|contact[_ -]?(?:info|number|details)'
    r'|reservation[_ -]?number|vehicle[_ -]?(?:number|plate)'
    r'|参加者名|連絡先|予約番号|車両番号',
    re.IGNORECASE,
)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.text = []
        self.hidden_depth = 0
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        if tag in {"script", "style"}:
            self.hidden_depth += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden_depth -= 1

    def handle_data(self, data):
        if not self.hidden_depth:
            self.text.append(data)

    def attributes(self, tag, attribute):
        return [attrs[attribute] for name, attrs in self.tags
                if name == tag and attribute in attrs]


class OverviewExportTests(unittest.TestCase):
    def test_entry_and_overview_match_public_contract(self):
        trip = json.loads((ROOT / "trip.json").read_text(encoding="utf-8"))
        entry = Page(OUT / "index.html")
        overview = Page(OUT / "overview.html")
        self.assertIn(PREFIX + "overview.html", entry.attributes("a", "href"))
        self.assertEqual(overview.attributes("html", "lang"), ["ja"])

        meetup, *events = trip["events"]
        hour, minute = meetup["time"].split(":")
        visible = "".join(overview.text)
        cost = trip["cost"]
        total, count = cost["total_yen"], cost["participant_count"]
        share, remainder = divmod(total, count)
        share += int(remainder * 2 >= count)
        approximate = cost["status"] == "estimated" or remainder != 0
        for value in (trip["title"], meetup["location"], f"{int(hour)}:{minute}",
                      f"1人{'約' if approximate else ''}{share:,}円",
                      f"合計{total:,}円を{count:,}人で分担", "電車・食事・買い物は各自負担",
                      "手配中" if trip["vehicle_status"] == "pending" else "手配済み"):
            self.assertIn(value, visible)
        self.assertEqual(overview.attributes("time", "datetime"),
                         [trip["trip_date"], meetup["time"], *(event["time"] for event in events),
                          trip["updated_at"]])
        hrefs = overview.attributes("a", "href")
        self.assertEqual([href for href in hrefs if href.startswith("https://")],
                         [trip["official_links"][key] for key in ("road", "parking")])
        for section in ("schedule", "cost", "travel-info"):
            self.assertIn("#" + section, hrefs)
            self.assertIn(("h2", {"id": section, "tabindex": "-1"}), overview.tags)

        for page in (entry, overview):
            css = [attrs["href"] for tag, attrs in page.tags
                   if tag == "link" and attrs.get("rel") == "stylesheet"]
            scripts = page.attributes("script", "src")
            self.assertTrue(css)
            self.assertTrue(scripts)
            for url in css + scripts:
                path = urlsplit(url).path
                self.assertTrue(path.startswith(PREFIX + "_next/static/"), url)
                self.assertTrue((OUT / path.removeprefix(PREFIX)).is_file(), url)

    def test_only_public_files_and_framework_assets_are_exported(self):
        self.assertFalse(OUT.is_symlink())
        for path in OUT.rglob("*"):
            relative = path.relative_to(OUT).as_posix()
            with self.subTest(path=relative):
                self.assertFalse(path.is_symlink())
                if path.is_dir():
                    continue
                self.assertTrue(path.is_file())
                self.assertIsNotNone(FRAMEWORK_OUTPUT.fullmatch(relative))
                self.assertNotRegex(path.read_text(encoding="utf-8"), PRIVATE_FIELD)


if __name__ == "__main__":
    unittest.main()
