"use client";

import { useRef } from "react";
import styles from "../overview.module.css";

export default function CostCalculationDialog() {
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);

  return (
    <>
      <button
        ref={trigger}
        className={styles.calculationButton}
        type="button"
        aria-haspopup="dialog"
        onClick={() => dialog.current?.showModal()}
      >
        計算方法を見る
      </button>
      <dialog
        ref={dialog}
        className={styles.dialog}
        aria-labelledby="calculation-title"
        onClose={() => trigger.current?.focus({ preventScroll: true })}
      >
        <h2 id="calculation-title">距離料金の計算方法</h2>
        <p>走行距離のうち20kmを超えた分に、1kmあたり20円がかかります。</p>
        <p>B案の例（185km走行）<br />（185km − 20km）× 20円/km ＝ 3,300円</p>
        <form method="dialog">
          <button className={styles.calculationButton} type="submit">閉じる</button>
        </form>
      </dialog>
    </>
  );
}
