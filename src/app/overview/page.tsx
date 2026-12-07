import { Fragment } from "react";
import {
  describeCost,
  describeEvent,
  describeSchedule,
  describeVehicle,
  formatMeetupTime,
  formatTripDate,
  formatUpdatedAt,
  trip,
} from "../../lib/trip";
import CostCalculationDialog from "./_components/cost-calculation-dialog";
import SectionNavigation from "./_components/section-navigation";
import styles from "./overview.module.css";

export const metadata = { title: trip.title };

export default function OverviewPage() {
  const [meetup] = trip.events;
  const booking = trip.vehicle_booking;
  const cost = describeCost(trip.cost, booking);

  return (
    <main className={styles.page}>
      <SectionNavigation />
      <div className={styles.screens}>
        <section className={styles.overview} aria-labelledby="overview">
          <h1 id="overview" tabIndex={-1} className={styles.title}>{trip.title}</h1>
          <time className={styles.date} dateTime={trip.trip_date}>
            {formatTripDate(trip.trip_date)}
          </time>
          <div className={`${styles.card} ${styles.meetup}`}>
            <h2>集合</h2>
            <span className={styles.status}>{describeEvent(meetup).status}</span>
            <time className={styles.meetupTime} dateTime={meetup.time}>
              {formatMeetupTime(meetup.time)}
            </time>
            <p className={styles.location}>{meetup.location}</p>
          </div>
          <div className={styles.card}>
            <h2>車の手配</h2>
            <span className={styles.status}>{describeVehicle(trip.vehicle_status)}</span>
            {booking && (
              <div className={styles.note}>
                <p>{booking.model}</p>
                <p>貸出・返却先 {booking.station}</p>
                <p>予約枠 <time dateTime={trip.trip_date}>{formatTripDate(trip.trip_date)}</time>{" "}
                  <time dateTime={booking.starts_at}>{booking.starts_at}</time>〜<time dateTime={booking.ends_at}>{booking.ends_at}</time>
                </p>
              </div>
            )}
          </div>
          <footer className={styles.footer}>
            最終更新 <time dateTime={trip.updated_at}>{formatUpdatedAt(trip.updated_at)}</time>
          </footer>
        </section>

        <section className={`${styles.card} ${styles.screen}`} aria-labelledby="schedule">
          <h1 id="schedule" tabIndex={-1}>当日の行程</h1>
          {booking && (
            <div className={styles.note}>
              <p>集合後に貸出先の{booking.station}へ移動</p>
              <p>予約開始 <time dateTime={booking.starts_at}>{booking.starts_at}</time></p>
              <p>予約上の返却期限 <time dateTime={booking.ends_at}>{booking.ends_at}</time></p>
            </div>
          )}
          <label className={styles.detailToggle}>
            <input type="checkbox" aria-controls="itinerary" />
            詳細を表示
          </label>
          <ol id="itinerary" className={styles.timeline} role="list">
            {describeSchedule(trip).map((row) => (
              <Fragment key={row.id}>
                <li className={row.detail ? styles.detailRow : undefined}>
                  <span>
                    <time dateTime={row.time}>{row.time}</time>
                    {row.endTime && <>〜<time dateTime={row.endTime}>{row.endTime}</time></>}
                  </span>
                  <span>
                    {row.label}
                    {row.id === "meetup" && <>・{meetup.location}</>}
                    {row.id === "return_vehicle" && booking && (
                      <span className={styles.eventLocation}>{booking.station}</span>
                    )}
                  </span>
                  {row.status && <span className={styles.status}>{row.status}</span>}
                </li>
                {row.notes.map(note => (
                  <li key={note.id} className={`${styles.detailRow} ${styles.detailNote}`}>{note.label}</li>
                ))}
              </Fragment>
            ))}
          </ol>
        </section>

        <section className={`${styles.card} ${styles.screen}`} aria-labelledby="cost">
          <h1 id="cost" tabIndex={-1}>費用</h1>
          <fieldset className={styles.costRoles}>
            <legend>1人あたりの負担</legend>
            <div className={styles.roleOptions}>
              <label><input type="radio" name="cost-role" value="passenger" defaultChecked /> 同乗者</label>
              <label><input type="radio" name="cost-role" value="driver" /> 運転手</label>
            </div>
            <p className={styles.passengerShare}><strong>{cost.share}円</strong> 共通費用を同乗者{cost.count}人で均等割り</p>
            <p className={styles.driverShare}><strong>0円</strong> 運転手{cost.drivers}人は共通費用免除</p>
          </fieldset>
          <p className={styles.note}>電車・食事・買い物は各自負担</p>
          <details className={styles.costBreakdown}>
            <summary>共通費用の内訳（{cost.status}{cost.total}円）</summary>
            <table className={styles.costTable}>
              <caption>
                車・高速代（{cost.status}）
                {booking && <p>距離料金は走行距離のうち20kmを超えた分にかかります。</p>}
              </caption>
              <thead>
                <tr><th scope="col">費目</th><th scope="col">金額</th></tr>
              </thead>
              <tbody>
                {cost.items.map(({ label, amount }) => (
                  <tr key={label}><th scope="row">{label}</th><td>{amount}円</td></tr>
                ))}
              </tbody>
              <tfoot>
                <tr><th scope="row">{cost.status}合計</th><td>{cost.total}円</td></tr>
              </tfoot>
            </table>
          </details>
          <CostCalculationDialog />
        </section>

        <section className={`${styles.card} ${styles.screen}`} aria-labelledby="travel-info">
          <h1 id="travel-info" tabIndex={-1}>交通・駐車場</h1>
          <div className={styles.officialLinks}>
            <a className="outlined-link" href={trip.official_links.road}>
              NEXCO中日本の東名道路情報
            </a>
            <a className="outlined-link" href={trip.official_links.parking}>
              アウトレットのアクセス・駐車場案内
            </a>
          </div>
        </section>
      </div>
    </main>
  );
}
