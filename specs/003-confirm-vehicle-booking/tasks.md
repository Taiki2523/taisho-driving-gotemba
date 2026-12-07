---
description: "カーシェア予約確定をしおりに反映する実装タスク"
---

# タスク — カーシェア予約の確定をしおりに反映

**入力**　[仕様](spec.md)、[計画](plan.md)、[調査](research.md)、[データモデル](data-model.md)、[公開契約](contracts/public-booking.md)、[検証手順](quickstart.md)

**凡例**　`[P]` は同じ段階の別ファイルで依存なく進められるタスク。 `[US1]`、`[US2]` は仕様のストーリーに対応する。

## フェーズ1 — 準備

- [ ] T001 `package.json` と `harness/checks` を確認し、`specs/003-confirm-vehicle-booking/quickstart.md` の手順で現行の検証を実行する。

## フェーズ2 — 予約データと公開前検証

- [ ] T002 [P] `tests/test_trip_validation.py` に予約確定と従来の手配中の正常例、予約必須項目の欠落、予約枠と返却目標の矛盾、未知キー、日時境界の異常例を追加する。既存出力を維持する事前検証のケースに予約の異常例を含める（FR-005、SC-004）。
- [ ] T003 [P] `src/lib/trip.ts` で予約状態に応じた型と状態表示を定義する。`data-model.md` の `trip.vehicle_status`、`trip.vehicle_booking`、`vehicle_booking.station`、`vehicle_booking.model`、`vehicle_booking.starts_at`、`vehicle_booking.ends_at`、`vehicle_booking.coverage_enrolled` を参照する（FR-001）。
- [ ] T004 `scripts/validate_trip.py` の既存検証を拡張する。`data-model.md` の `trip.vehicle_status`、`trip.vehicle_booking`、`vehicle_booking.station`、`vehicle_booking.model`、`vehicle_booking.starts_at`、`vehicle_booking.ends_at`、`vehicle_booking.coverage_enrolled`、`trip.trip_date`、`events.return_vehicle`、`event_details.vehicle_checkout` に従って必須条件・許可キー・時刻の整合性を検証し、T002を通す（FR-005、SC-004）。
- [ ] T005 T003とT004の完了後、`trip.json` を共有された予約条件で更新する。`data-model.md` の `trip.vehicle_status`、`trip.vehicle_booking`、`vehicle_booking.station`、`vehicle_booking.model`、`vehicle_booking.starts_at`、`vehicle_booking.ends_at`、`vehicle_booking.coverage_enrolled`、`trip.updated_at` を参照する（FR-001）。

## フェーズ3 — US1 予約と当日の行程を確認する（P1）

**独立テスト**　既存の共有パスを開いて、概要と行程から1分以内に予約確定、ステーション、予約枠、返却目標と期限を確認する。行程の詳細トグル両状態と旅行資料の記載を照合する。

- [ ] T006 [P] [US1] `tests/test_overview_export.py` を更新し、概要の予約情報、行程の地点と目標・期限、最終更新日時を確認する。公開データと付随ファイルの既存検査で追加運転者の会員番号を表すフィールドも対象にする（FR-001、FR-002、FR-004、SC-001、SC-003）。
- [ ] T007 [P] [US1] `要件定義書.md`、`docs/trip-plan.md`、`docs/schedule.md`、`docs/risk-and-alternatives.md`、`docs/line-guide.md` の手配待ち記述を更新する。予約情報の根拠と確認日、14:30の遅延判断、18:15の目標、21:00の期限、現行の集合・解散、駅からステーションまでの移動と運転担当・ETCの未確認事項を、各資料の役割に応じて記載する（FR-002、FR-004、SC-003）。
- [ ] T008 [US1] T006の確認項目に沿い、`src/app/overview/page.tsx` と必要に応じて `src/app/overview/overview.module.css` を更新する。概要に予約確定情報を表示し、行程の初期表示と詳細表示の両方で駅とステーション、18:15の目標と21:00の期限を区別できるようにする。幅320 CSSピクセルで表示を確認する（FR-001、FR-002、SC-001）。

## フェーズ4 — US2 費用見込みを確認する（P2）

**独立テスト**　費用画面だけで時間料金5,500円、加入済みの安心補償、距離料金の条件、概算13,110円、運転手0円、同乗者各約6,555円、各自負担を確認する。

- [ ] T009 [P] [US2] `tests/test_overview_export.py` に予約時の時間料金、安心補償の加入状態、概算の表示を検査する項目を追加し、既存の費用内訳・均等割の検査を活用する（FR-003、SC-002）。
- [ ] T010 [P] [US2] `docs/cost-comparison.md` の採用案Bの現行見積もりに予約済みの時間料金と安心補償加入を反映する。採択前の各案の比較記録を保持する（FR-003、FR-004、SC-002、SC-003）。
- [ ] T011 [US2] T008とT009の後、`src/app/overview/page.tsx` と必要に応じて `src/lib/trip.ts` の費用表示を更新する。`data-model.md` の `vehicle_booking.coverage_enrolled`、`cost.items`、`cost.items.time_yen`、`cost.status`、`cost.participant_count`、`cost.driver_count` に基づき、既存の計算と費用内訳から予約時の時間料金、別費目、各自負担を表示する（FR-003、SC-002）。

## 最終フェーズ — 通し検証

- [ ] T012 `specs/003-confirm-vehicle-booking/quickstart.md` に従い、`./harness/verify.sh`、既存共有パスでの動作、現行資料との突合、掲載対象外情報の点検を行う。 `.github/workflows/overview-pages.yml` で有効な既定ブランチの出力のみが公開に進むことを確認し、検証結果を報告する（SC-001〜SC-004）。

## 依存関係と進め方

- T001の後にT002とT003を並行できる。T004はT002、T005はT003とT004に依存する。
- T005の後、US1ではテスト更新T006と資料更新T007を並行できる。T008はT006の後に行い、US1の独立テストで予約・行程の最小構成を確認する。
- US2ではT006完了後にテストを更新するT009と、費用資料を更新するT010を並行できる。T011はT008と同じ画面を編集するため順番に進める。費用画面の受け入れ条件は概要・行程の操作から独立して確認できる。
- 両ストーリーの完了後にT012を実施し、全体を確認する。
