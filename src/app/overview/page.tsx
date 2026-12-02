import {
  describeCost,
  describeEvent,
  describeVehicle,
  formatMeetupTime,
  formatTripDate,
  formatUpdatedAt,
  trip,
} from "../../lib/trip";
import SectionNavigation from "./_components/section-navigation";
import styles from "./overview.module.css";

export const metadata = { title: trip.title };

export default function OverviewPage() {
  const [meetup, ...events] = trip.events;
  const cost = describeCost(trip.cost);

  return (
    <main className={styles.page}>
      <header className={styles.hero}>
        <div>
          <time className={styles.date} dateTime={trip.trip_date}>
            {formatTripDate(trip.trip_date)}
          </time>
          <h1 className={styles.title}>{trip.title}</h1>
        </div>
        <div className={`${styles.card} ${styles.meetup}`}>
          <h2>集合 <span className={styles.status}>{describeEvent(meetup).status}</span></h2>
          <time className={styles.meetupTime} dateTime={meetup.time}>
            {formatMeetupTime(meetup.time)}
          </time>
          <p className={styles.location}>{meetup.location}</p>
        </div>
      </header>
      <SectionNavigation />

      <div className={styles.content}>
        <section className={styles.card} aria-labelledby="schedule">
          <h2 id="schedule" tabIndex={-1}>当日の行程</h2>
          <ol className={styles.timeline} role="list">
            {events.map((event) => {
              const { label, status } = describeEvent(event);
              return (
                <li key={event.id}>
                  <time dateTime={event.time}>{event.time}</time>
                  <span>{label}</span>
                  <span className={styles.status}>{status}</span>
                </li>
              );
            })}
          </ol>
        </section>

        <div className={styles.details}>
          <section className={styles.card} aria-labelledby="cost">
            <h2 id="cost" tabIndex={-1}>費用 <span className={styles.status}>{cost.status}</span></h2>
            <p className={styles.amount}>1人{cost.share}円</p>
            <p>車・高速代の合計{cost.total}円を{cost.count}人で分担</p>
            <p className={styles.note}>電車・食事・買い物は各自負担</p>
          </section>

          <section className={styles.card}>
            <h2>車の手配 <span className={styles.status}>{describeVehicle(trip.vehicle_status)}</span></h2>
          </section>

          <section className={styles.card} aria-labelledby="travel-info">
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
      </div>

      <footer className={styles.footer}>
        最終更新 <time dateTime={trip.updated_at}>{formatUpdatedAt(trip.updated_at)}</time>
      </footer>
    </main>
  );
}
