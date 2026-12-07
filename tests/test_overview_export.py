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
    r'|(?:member|membership)[_ -]?(?:number|id)|会員番号'
    r'|参加者名|連絡先|予約番号|車両番号',
    re.IGNORECASE,
)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.text = []
        self.rows = []
        self.row = None
        self.hidden_depth = 0
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        if tag in {"script", "style"}:
            self.hidden_depth += 1
        if tag == "tr":
            self.row = []

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.hidden_depth -= 1
        if tag == "tr" and self.row is not None:
            self.rows.append("".join(self.row))
            self.row = None

    def handle_data(self, data):
        if not self.hidden_depth:
            self.text.append(data)
            if self.row is not None:
                self.row.append(data)

    def attributes(self, tag, attribute):
        return [attrs[attribute] for name, attrs in self.tags
                if name == tag and attribute in attrs]


class OverviewExportTests(unittest.TestCase):
    def test_entry_and_overview_match_public_contract(self):
        trip = json.loads((ROOT / "trip.json").read_text(encoding="utf-8"))
        entry = Page(OUT / "index.html")
        overview = Page(OUT / "overview.html")
        self.assertIn(PREFIX + "overview.html", entry.attributes("a", "href"))
        refresh = [attrs.get("content") for tag, attrs in entry.tags
                   if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh"]
        self.assertEqual(refresh, [f"0; url={PREFIX}overview.html"])
        self.assertEqual(overview.attributes("html", "lang"), ["ja"])

        meetup, *events = trip["events"]
        hour, minute = meetup["time"].split(":")
        visible = "".join(overview.text)
        cost = trip["cost"]
        total = sum(cost["items"].values())
        count = cost["participant_count"] - cost["driver_count"]
        share, remainder = divmod(total, count)
        share += int(remainder * 2 >= count)
        approximate = cost["status"] == "estimated" or remainder != 0
        for value in (trip["title"], meetup["location"], f"{int(hour)}:{minute}",
                      "電車・食事・買い物は各自負担",
                      "集合", "御殿場プレミアム・アウトレット到着", "車に集合",
                      "返却先への到着見込みを確認", "移動中は必要に応じて休憩",
                      "現地出発", "車両返却", "武蔵小杉駅で解散",
                      "手配中" if trip["vehicle_status"] == "pending" else "予約確定"):
            self.assertIn(value, visible)
        self.assertIn("最終更新", visible)
        if booking := trip.get("vehicle_booking"):
            target = next(event["time"] for event in events if event["id"] == "return_vehicle")
            for value in (booking["model"], f'{booking["starts_at"]}〜{booking["ends_at"]}',
                          f'貸出・返却先 {booking["station"]}', f'集合・{meetup["location"]}',
                          f'{target}車両返却{booking["station"]}目標',
                          f'予約上の返却期限 {booking["ends_at"]}'):
                self.assertIn(value, visible)
        if booking:
            self.assertIn("走行距離のうち20kmを超えた分", visible)
            expected_status = "概算" if cost["status"] == "estimated" else "確定"
            self.assertIn(f"共通費用の内訳（{expected_status}{total:,}円）", visible)
        time_label = "予約時の時間料金" if booking else "車の時間料金"
        coverage_label = "安心補償"
        if booking:
            coverage_label += "（加入済み）" if booking["coverage_enrolled"] else "（未加入）"
        items = (
            (time_label, "time_yen"),
            ("距離料金", "distance_yen"),
            (coverage_label, "coverage_yen"),
            ("往復高速代", "tolls_yen"),
            ("燃料追加・駐車費", "fuel_parking_yen"),
        )
        status = "概算" if cost["status"] == "estimated" else "確定"
        self.assertIn(f"{'約' if approximate else ''}{share:,}円 共通費用を同乗者{count}人で均等割り", visible)
        self.assertIn(f"0円 運転手{cost['driver_count']}人は共通費用免除", visible)
        self.assertEqual(overview.rows, [
            "費目金額",
            *(f"{label}{cost['items'][key]:,}円" for label, key in items),
            f"{status}合計{total:,}円",
        ])
        times = overview.attributes("time", "datetime")
        self.assertIn(trip["trip_date"], times)
        self.assertIn(trip["updated_at"], times)
        return_check = next(detail for detail in trip["event_details"] if detail["id"] == "return_check")
        self.assertIn(return_check["time"], times)
        for event in (meetup, *events):
            self.assertIn(event["time"], times)
        hrefs = overview.attributes("a", "href")
        self.assertEqual([href for href in hrefs if href.startswith("https://")],
                         [trip["official_links"][key] for key in ("road", "parking")])
        for section in ("overview", "schedule", "cost", "travel-info"):
            self.assertIn("#" + section, hrefs)
            self.assertTrue(any(tag in {"h1", "h2"} and attrs.get("id") == section
                                and attrs.get("tabindex") == "-1" for tag, attrs in overview.tags))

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
        self.assertNotRegex((ROOT / "trip.json").read_text(encoding="utf-8"), PRIVATE_FIELD)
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
