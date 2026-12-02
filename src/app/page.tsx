import config from "../../next.config";
import styles from "./overview/overview.module.css";

export default function HomePage() {
  return (
    <main className={styles.page}>
      <a className="outlined-link" href={`${config.basePath}/overview.html`}>
        御殿場ドライブのしおりを開く
      </a>
    </main>
  );
}
