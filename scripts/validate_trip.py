"""Validate the public trip data before a static build."""

import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
EVENT_LABELS = {
    "meetup": "集合",
    "arrive": "御殿場プレミアム・アウトレット到着",
    "regroup": "車に集合",
    "depart": "現地出発",
    "return_vehicle": "車両返却",
    "dismiss": "川崎駅で解散",
}
TIMED_DETAILS = {"vehicle_checkout", "depart_kawasaki", "lunch", "return_check"}
DETAIL_PARENTS = {
    "travel_rest": "meetup",
    "outbound_route": "depart_kawasaki",
    "outbound_rest": "depart_kawasaki",
    "return_route": "depart",
}
COST_ITEMS = ("time_yen", "distance_yen", "coverage_yen", "tolls_yen", "fuel_parking_yen")
LINKS = {"road": "tomei.c-nexco.co.jp", "parking": "www.premiumoutlets.co.jp"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_keys(value, keys, field):
    require(isinstance(value, dict) and value.keys() == set(keys),
            f"{field}: missing or unknown fields")


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "JSON contains duplicate fields")
    return result


def check_time(value, field):
    require(isinstance(value, str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value),
            f"{field}: expected HH:MM")


def check_event_details(details, events):
    require(isinstance(details, list), "event_details: expected a list")
    detail_ids = set()
    times = {event["time"] for event in events}
    for detail in details:
        require(isinstance(detail, dict), "event_details: expected an object")
        detail_id = detail.get("id")
        require(isinstance(detail_id, str) and
                (detail_id in TIMED_DETAILS or detail_id in DETAIL_PARENTS),
                "event_details: unknown ID")
        require(detail_id not in detail_ids, f"{detail_id}: duplicate ID")
        detail_ids.add(detail_id)
        keys = ["id"]
        if detail_id in TIMED_DETAILS:
            keys.append("time")
        if detail_id == "lunch" and "end_time" in detail:
            keys.append("end_time")
        check_keys(detail, keys, detail_id)
        if detail_id in TIMED_DETAILS:
            time = detail["time"]
            check_time(time, detail_id)
            require(time not in times, f"{detail_id}: duplicate start time")
            times.add(time)
        if "end_time" in detail:
            check_time(detail["end_time"], "lunch.end_time")
            require(detail["end_time"] > detail["time"], "lunch.end_time: must follow start time")
    available_ids = detail_ids | {event["id"] for event in events}
    for detail_id, parent in DETAIL_PARENTS.items():
        require(detail_id not in detail_ids or parent in available_ids,
                f"{detail_id}: missing corresponding event {parent}")


def check_vehicle_booking(booking, events, details):
    check_keys(booking, ("station", "model", "starts_at", "ends_at", "coverage_enrolled"),
               "vehicle_booking")
    for key in ("station", "model"):
        require(nonblank(booking[key]), f"vehicle_booking.{key}: expected nonempty text")
    require(type(booking["coverage_enrolled"]) is bool,
            "vehicle_booking.coverage_enrolled: expected boolean")
    start, end = booking["starts_at"], booking["ends_at"]
    check_time(start, "vehicle_booking.starts_at")
    check_time(end, "vehicle_booking.ends_at")
    require(start < end, "vehicle_booking.ends_at: must follow starts_at")
    times = {event["id"]: event["time"] for event in events}
    require(start <= times["return_vehicle"] <= end,
            "return_vehicle: must be within the reservation window")
    for detail in details:
        if detail["id"] == "vehicle_checkout":
            require(max(start, times["meetup"]) <= detail["time"] < times["arrive"],
                    "vehicle_checkout: must follow meetup and reservation start, before arrival")


def load_trip(path):
    trip = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    keys = ["title", "trip_date", "updated_at", "events", "event_details", "cost",
            "vehicle_status", "official_links"]
    if isinstance(trip, dict) and trip.get("vehicle_status") == "confirmed":
        keys.append("vehicle_booking")
    check_keys(trip, keys, "trip")
    require(nonblank(trip["title"]), "title: expected nonempty text")

    trip_date = trip["trip_date"]
    require(isinstance(trip_date, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", trip_date),
            "trip_date: expected YYYY-MM-DD")
    date.fromisoformat(trip_date)

    updated = trip["updated_at"]
    require(isinstance(updated, str) and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]+)?)?\+09:00",
        updated,
    ), "updated_at: expected ISO 8601 timestamp with +09:00 offset")
    datetime.fromisoformat(updated)

    events = trip["events"]
    require(isinstance(events, list) and len(events) == len(EVENT_LABELS),
            "events: expected the six itinerary events")
    previous = ""
    for event, event_id in zip(events, EVENT_LABELS):
        keys = ["id", "time", "status"]
        if event_id == "meetup":
            keys.append("location")
        check_keys(event, keys, event_id)
        require(event["id"] == event_id, f"events: expected {event_id}")
        require(event["status"] in ("confirmed", "planned"), f"{event_id}: invalid status")
        time = event["time"]
        check_time(time, event_id)
        require(time > previous, f"{event_id}: event times must increase")
        previous = time
    require(nonblank(events[0]["location"]), "meetup.location: expected nonempty text")

    check_event_details(trip["event_details"], events)

    cost = trip["cost"]
    check_keys(cost, ("items", "participant_count", "driver_count", "status"), "cost")
    check_keys(cost["items"], COST_ITEMS, "cost.items")
    for key, amount in cost["items"].items():
        require(type(amount) is int and amount >= 0,
                f"cost.items.{key}: expected nonnegative integer")
    for key, expected in (("participant_count", 4), ("driver_count", 2)):
        require(type(cost[key]) is int and cost[key] == expected, f"cost.{key}: expected {expected}")
    require(cost["status"] in ("estimated", "confirmed"), "cost.status: invalid status")
    require(trip["vehicle_status"] in ("pending", "confirmed"), "vehicle_status: invalid status")

    if trip["vehicle_status"] == "confirmed":
        check_vehicle_booking(trip["vehicle_booking"], events, trip["event_details"])

    links = trip["official_links"]
    check_keys(links, LINKS, "official_links")
    for key, host in LINKS.items():
        url = links[key]
        require(isinstance(url, str) and re.fullmatch(r"[^\s\\\x00-\x1f\x7f]+", url),
                f"official_links.{key}: invalid URL")
        parsed = urlsplit(url)
        require(parsed.scheme == "https" and parsed.netloc.lower() == host,
                f"official_links.{key}: expected HTTPS link to {host}")
    return trip


if __name__ == "__main__":
    try:
        load_trip(ROOT / "trip.json")
    except (OSError, ValueError) as error:
        print(f"Trip validation failed: {error}", file=sys.stderr)
        sys.exit(1)
