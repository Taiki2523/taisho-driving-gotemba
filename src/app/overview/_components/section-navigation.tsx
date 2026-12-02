"use client";

import { useRef } from "react";
import styles from "../overview.module.css";

const sections = [
  { id: "overview", label: "概要" },
  { id: "schedule", label: "当日の行程" },
  { id: "cost", label: "費用" },
  { id: "travel-info", label: "交通・駐車場" },
];

export default function SectionNavigation() {
  const drawer = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);

  return (
    <div className={styles.navigation}>
      <button
        ref={trigger}
        className={styles.menuButton}
        type="button"
        aria-label="メニューを開く"
        aria-haspopup="dialog"
        onClick={() => drawer.current?.showModal()}
      >
        <span className={styles.hamburger} aria-hidden="true" />
      </button>
      <dialog
        ref={drawer}
        className={styles.drawer}
        aria-labelledby="drawer-title"
        onClick={(event) => {
          if (event.target === event.currentTarget) event.currentTarget.close();
        }}
        onClose={() => {
          if (document.activeElement === document.body) {
            trigger.current?.focus({ preventScroll: true });
          }
        }}
      >
        <div className={styles.drawerContent}>
          <div className={styles.drawerHeader}>
            <h2 id="drawer-title">メニュー</h2>
            <form method="dialog">
              <button className={styles.menuButton} type="submit" aria-label="メニューを閉じる">×</button>
            </form>
          </div>
          <nav aria-label="しおり内の案内">
            <ul>
              {sections.map(({ id, label }) => (
                <li key={id}>
                  <a
                    href={`#${id}`}
                    onClick={(event) => {
                      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
                      drawer.current?.close();
                      requestAnimationFrame(() => {
                        document.getElementById(id)?.focus({ preventScroll: true });
                      });
                    }}
                  >
                    {label}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        </div>
      </dialog>
      <noscript>
        <style>{`.${styles.menuButton} { display: none; }`}</style>
        <nav aria-label="しおり内の案内" className={styles.fallbackNavigation}>
          {sections.map(({ id, label }) => <a key={id} href={`#${id}`}>{label}</a>)}
        </nav>
      </noscript>
    </div>
  );
}
