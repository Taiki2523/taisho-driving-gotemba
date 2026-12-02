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


def load_trip(path):
    trip = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    check_keys(trip, ("title", "trip_date", "updated_at", "events", "cost",
                      "vehicle_status", "official_links"), "trip")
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
        require(isinstance(time, str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", time),
                f"{event_id}: expected HH:MM")
        require(time > previous, f"{event_id}: event times must increase")
        previous = time
    require(nonblank(events[0]["location"]), "meetup.location: expected nonempty text")

    cost = trip["cost"]
    check_keys(cost, ("total_yen", "participant_count", "status"), "cost")
    require(type(cost["total_yen"]) is int and cost["total_yen"] >= 0,
            "cost.total_yen: expected nonnegative integer")
    require(type(cost["participant_count"]) is int and cost["participant_count"] > 0,
            "cost.participant_count: expected positive integer")
    require(cost["status"] in ("estimated", "confirmed"), "cost.status: invalid status")
    require(trip["vehicle_status"] in ("pending", "confirmed"), "vehicle_status: invalid status")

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
