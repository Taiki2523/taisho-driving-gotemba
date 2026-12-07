import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.validate_trip import load_trip

ROOT = Path(__file__).resolve().parents[1]
BOOKING = {
    "station": "プレジリア武蔵小杉",
    "model": "アクア（ハイブリッド）",
    "starts_at": "09:00",
    "ends_at": "21:00",
    "coverage_enrolled": True,
}


class TripValidationTests(unittest.TestCase):
    def test_current_trip(self):
        load_trip(ROOT / "trip.json")

    def test_booking_validation(self):
        trip = json.loads((ROOT / "trip.json").read_text(encoding="utf-8"))
        trip.pop("vehicle_booking", None)
        pending = dict(trip, vehicle_status="pending")
        confirmed = dict(trip, vehicle_status="confirmed", vehicle_booking=BOOKING)
        checkout = lambda time: [{"id": "vehicle_checkout", "time": time}]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trip.json"
            for valid in (pending, confirmed, dict(confirmed, event_details=checkout("09:15")),
                          dict(confirmed, vehicle_booking=dict(BOOKING, ends_at="18:15"))):
                path.write_text(json.dumps(valid))
                self.assertEqual(load_trip(path), valid)

            invalid = {
                "missing booking": dict(pending, vehicle_status="confirmed"),
                "pending with booking": dict(confirmed, vehicle_status="pending"),
                "pending unknown field": dict(pending, member_number="PRIVATE"),
                "checkout before meetup": dict(confirmed, event_details=checkout("08:59"),
                                               vehicle_booking=dict(BOOKING, starts_at="08:00")),
                "checkout before start": dict(confirmed, event_details=checkout("09:05"),
                                              vehicle_booking=dict(BOOKING, starts_at="09:10")),
                "checkout after arrival": dict(confirmed, event_details=checkout("11:26")),
            }
            for key in BOOKING:
                invalid[f"missing {key}"] = dict(confirmed, vehicle_booking={
                    name: value for name, value in BOOKING.items() if name != key
                })
            for changes in ({"member_number": "PRIVATE"}, {"station": " "}, {"model": ""},
                            {"starts_at": "9:00"}, {"ends_at": "24:00"},
                            {"coverage_enrolled": 1}, {"ends_at": "09:00"},
                            {"ends_at": "18:14"}, {"starts_at": "18:16"}):
                invalid[str(changes)] = dict(confirmed, vehicle_booking=dict(BOOKING, **changes))
            for name, value in invalid.items():
                with self.subTest(name=name):
                    path.write_text(json.dumps(value))
                    with self.assertRaises(ValueError):
                        load_trip(path)

            path.write_text(json.dumps(confirmed).replace(
                '"starts_at":', '"starts_at": "09:00", "starts_at":', 1
            ))
            with self.assertRaisesRegex(ValueError, "duplicate fields"):
                load_trip(path)

    def test_rejects_invalid_input(self):
        valid = (ROOT / "trip.json").read_text(encoding="utf-8")
        fixture = json.loads(valid)
        fixture["event_details"] = [
            {"id": "vehicle_checkout", "time": "09:15"},
            {"id": "depart_kawasaki", "time": "09:25"},
            {"id": "outbound_route"},
            {"id": "lunch", "time": "11:30", "end_time": "12:15"},
        ]
        valid = json.dumps(fixture)
        edits = {
            "missing meetup": lambda trip: trip["events"][0].pop("location"),
            "out of order": lambda trip: trip["events"][1].update(time="08:00"),
            "missing item": lambda trip: trip["cost"]["items"].pop("time_yen"),
            "negative item": lambda trip: trip["cost"]["items"].update(distance_yen=-1),
            "invalid participants": lambda trip: trip["cost"].update(participant_count=5),
            "invalid drivers": lambda trip: trip["cost"].update(driver_count=1),
            "unknown detail": lambda trip: trip["event_details"].append({"id": "unknown"}),
            "duplicate detail": lambda trip: trip["event_details"].append(trip["event_details"][0]),
            "duplicate time": lambda trip: trip["event_details"][0].update(time=trip["events"][0]["time"]),
            "duplicate detail time": lambda trip: trip["event_details"][0].update(time=trip["event_details"][1]["time"]),
            "reversed lunch": lambda trip: next(
                detail for detail in trip["event_details"] if detail["id"] == "lunch"
            ).update(end_time="11:00"),
            "missing parent": lambda trip: trip.update(event_details=[
                detail for detail in trip["event_details"] if detail["id"] != "depart_kawasaki"
            ]),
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
            trip = json.loads((ROOT / "trip.json").read_text(encoding="utf-8"))
            trip.update(vehicle_status="confirmed", vehicle_booking=dict(BOOKING, ends_at="18:14"))
            (root / "trip.json").write_text(json.dumps(trip))
            (root / "out").mkdir()
            previous = root / "out" / "overview.html"
            previous.write_text("previous release")

            result = subprocess.run([sys.executable, str(validator)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("return_vehicle", result.stderr)
            self.assertEqual(previous.read_text(), "previous release")
