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
  const cost = describeCost(trip.cost);

  return (
    <main className={styles.page}>
      <SectionNavigation />
      <div className={styles.screens}>
        <section className={styles.overview} aria-labelledby="overview">
          <header className={styles.hero}>
            <div>
              <time className={styles.date} dateTime={trip.trip_date}>
                {formatTripDate(trip.trip_date)}
              </time>
              <h1 id="overview" tabIndex={-1} className={styles.title}>{trip.title}</h1>
            </div>
            <div className={`${styles.card} ${styles.meetup}`}>
              <h2>集合 <span className={styles.status}>{describeEvent(meetup).status}</span></h2>
              <time className={styles.meetupTime} dateTime={meetup.time}>
                {formatMeetupTime(meetup.time)}
              </time>
              <p className={styles.location}>{meetup.location}</p>
            </div>
          </header>
          <div className={styles.card}>
            <h2>車の手配 <span className={styles.status}>{describeVehicle(trip.vehicle_status)}</span></h2>
          </div>
          <footer className={styles.footer}>
            最終更新 <time dateTime={trip.updated_at}>{formatUpdatedAt(trip.updated_at)}</time>
          </footer>
        </section>

        <section className={`${styles.card} ${styles.screen}`} aria-labelledby="schedule">
          <h2 id="schedule" tabIndex={-1}>当日の行程</h2>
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
                  <span>{row.label}</span>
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
          <h2 id="cost" tabIndex={-1}>費用</h2>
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
              <caption>車・高速代（{cost.status}）</caption>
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
          <h2 id="travel-info" tabIndex={-1}>交通・駐車場</h2>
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
