import { readFileSync } from "node:fs";
import { join } from "node:path";

const eventLabels = {
  meetup: "集合",
  arrive: "御殿場プレミアム・アウトレット到着",
  regroup: "車に集合",
  depart: "現地出発",
  return_vehicle: "車両返却",
  dismiss: "武蔵小杉駅で解散",
};

type EventStatus = "confirmed" | "planned";
type Meetup = { id: "meetup"; time: string; status: EventStatus; location: string };
type ItineraryEvent = {
  id: Exclude<keyof typeof eventLabels, "meetup">;
  time: string;
  status: EventStatus;
};
const costLabels = {
  time_yen: "車の時間料金",
  distance_yen: "距離料金",
  coverage_yen: "安心補償",
  tolls_yen: "往復高速代",
  fuel_parking_yen: "燃料追加・駐車費",
};

const timedDetailLabels = {
  vehicle_checkout: "貸出開始・車両点検",
  depart_kawasaki: "川崎から出発",
  lunch: "昼食の目安",
  return_check: "返却先への到着見込みを確認。返却目標に遅れそうなら現地出発を前倒し",
};

const detailNotes = [
  { id: "travel_rest", after: "meetup", label: "移動中は必要に応じて休憩" },
  { id: "outbound_route", after: "depart_kawasaki", label: "東名川崎IC、足柄スマートICを経由" },
  { id: "outbound_rest", after: "depart_kawasaki", label: "必要に応じて海老名SAなどで休憩" },
  { id: "return_route", after: "depart", label: "足柄スマートIC、東名川崎ICを経由" },
] as const;

type TimedDetail =
  | { id: Exclude<keyof typeof timedDetailLabels, "lunch">; time: string }
  | { id: "lunch"; time: string; end_time?: string };
type EventDetail = TimedDetail | { id: typeof detailNotes[number]["id"] };
type Cost = {
  items: Record<keyof typeof costLabels, bigint>;
  participant_count: bigint;
  driver_count: bigint;
  status: "estimated" | "confirmed";
};
type VehicleBooking = {
  station: string;
  model: string;
  starts_at: string;
  ends_at: string;
  coverage_enrolled: boolean;
};

type Trip = {
  title: string;
  trip_date: string;
  updated_at: string;
  events: [Meetup, ...ItineraryEvent[]];
  event_details: EventDetail[];
  cost: Cost;
  official_links: { road: string; parking: string };
} & (
  | { vehicle_status: "pending"; vehicle_booking?: never }
  | { vehicle_status: "confirmed"; vehicle_booking: VehicleBooking }
);

// The Python prebuild validates the JSON keys, types and event order.
// Read the integer tokens directly so yen amounts retain their full precision.
export const trip: Trip = JSON.parse(
  readFileSync(join(process.cwd(), "trip.json"), "utf8"),
  (key: string, value: unknown, context?: { source: string }) =>
    (Object.hasOwn(costLabels, key) || key === "participant_count" || key === "driver_count") && context ? BigInt(context.source) : value,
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

export function describeSchedule({ events, event_details }: Trip) {
  const rows = [
    ...events.map(event => ({
      id: event.id,
      time: event.time,
      ...describeEvent(event),
      endTime: undefined,
      detail: false,
    })),
    ...event_details.filter(detail => "time" in detail).map(detail => ({
      id: detail.id,
      time: detail.time,
      endTime: detail.id === "lunch" ? detail.end_time : undefined,
      label: timedDetailLabels[detail.id],
      status: undefined,
      detail: true,
    })),
  ].sort((left, right) => left.time.localeCompare(right.time));

  return rows.map(row => ({
    ...row,
    notes: detailNotes.filter(note =>
      note.after === row.id && event_details.some(detail => detail.id === note.id)
    ),
  }));
}

export function describeCost(cost: Cost, booking?: VehicleBooking) {
  const estimated = cost.status === "estimated";
  const total = Object.values(cost.items).reduce((sum, amount) => sum + amount, BigInt(0));
  const count = cost.participant_count - cost.driver_count;
  const remainder = total % count;
  const approximate = estimated || remainder !== BigInt(0);
  const share = total / count + BigInt(remainder * BigInt(2) >= count);
  return {
    items: (Object.keys(costLabels) as (keyof typeof costLabels)[]).map(key => {
      let label: string = costLabels[key];
      if (booking && key === "time_yen") label = "予約時の時間料金";
      if (booking && key === "coverage_yen") {
        label += booking.coverage_enrolled ? "（加入済み）" : "（未加入）";
      }
      return { label, amount: cost.items[key].toLocaleString("ja-JP") };
    }),
    total: total.toLocaleString("ja-JP"),
    drivers: cost.driver_count.toLocaleString("ja-JP"),
    count: count.toLocaleString("ja-JP"),
    share: `${approximate ? "約" : ""}${share.toLocaleString("ja-JP")}`,
    status: estimated ? "概算" : "確定",
  };
}

export function describeVehicle(status: Trip["vehicle_status"]) {
  return status === "pending" ? "手配中" : "予約確定";
}
