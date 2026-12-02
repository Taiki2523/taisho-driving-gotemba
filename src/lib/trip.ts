import { readFileSync } from "node:fs";
import { join } from "node:path";

const eventLabels = {
  meetup: "集合",
  arrive: "御殿場プレミアム・アウトレット到着",
  regroup: "車に集合",
  depart: "現地出発",
  return_vehicle: "車両返却",
  dismiss: "川崎駅で解散",
};

type EventStatus = "confirmed" | "planned";
type Meetup = { id: "meetup"; time: string; status: EventStatus; location: string };
type ItineraryEvent = {
  id: Exclude<keyof typeof eventLabels, "meetup">;
  time: string;
  status: EventStatus;
};
type Cost = { total_yen: bigint; participant_count: bigint; status: "estimated" | "confirmed" };
type Trip = {
  title: string;
  trip_date: string;
  updated_at: string;
  events: [Meetup, ...ItineraryEvent[]];
  cost: Cost;
  vehicle_status: "pending" | "confirmed";
  official_links: { road: string; parking: string };
};

// The Python prebuild validates the JSON keys, types and event order.
// Read the integer tokens directly so yen amounts retain their full precision.
export const trip: Trip = JSON.parse(
  readFileSync(join(process.cwd(), "trip.json"), "utf8"),
  (key: string, value: unknown, context?: { source: string }) =>
    (key === "total_yen" || key === "participant_count") && context ? BigInt(context.source) : value,
);

export function describeEvent(event: Meetup | ItineraryEvent) {
  return {
    label: eventLabels[event.id],
    status: event.status === "confirmed" ? "確定" : event.id === "return_vehicle" ? "目標" : "予定",
  };
}

export function formatTripDate(value: string) {
  const [year, month, day] = value.split("-").map(Number);
  const weekday = new Date(value).getUTCDay();
  return `${year}年${month}月${day}日（${"日月火水木金土"[weekday]}）`;
}

export function formatUpdatedAt(value: string) {
  const [date, time] = value.split("T");
  const [year, month, day] = date.split("-");
  return `${year}年${month}月${day}日 ${time.slice(0, 5)} JST`;
}

export function formatMeetupTime(value: string) {
  return value.replace(/^0/, "");
}

export function describeCost(cost: Cost) {
  const estimated = cost.status === "estimated";
  const remainder = cost.total_yen % cost.participant_count;
  const approximate = estimated || remainder !== BigInt(0);
  const share = cost.total_yen / cost.participant_count +
    BigInt(remainder * BigInt(2) >= cost.participant_count);
  return {
    total: cost.total_yen.toLocaleString("ja-JP"),
    count: cost.participant_count.toLocaleString("ja-JP"),
    share: `${approximate ? "約" : ""}${share.toLocaleString("ja-JP")}`,
    status: estimated ? "概算" : "確定",
  };
}

export function describeVehicle(status: Trip["vehicle_status"]) {
  return status === "pending" ? "手配中" : "手配済み";
}
