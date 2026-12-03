---
description: "Webしおりの4画面化、費用表、行程の詳細表示を実装するタスク"
---

# Tasks: WebしおりのUI刷新

**Input**　[spec.md](spec.md)、[plan.md](plan.md)、[research.md](research.md)、[data-model.md](data-model.md)、[公開契約](contracts/public-overview.md)、[quickstart.md](quickstart.md)

**Tests**　計画で指定された既存の入力検証・公開出力テストを更新し、各ストーリーのブラウザ受け入れを実施する。2026-12-02の旧表示の検証記録は本ファイルの Git 履歴で参照できる。初期表示と更新の受け入れはローカルプレビューで確認する。

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 `package.json` と `package-lock.json` の既存環境で `npm ci` と `npm run build` を実行し、`next.config.ts` の配信設定で `out/overview.html` が生成されることを確認する。

## Phase 2: Foundational (Blocking Prerequisites)

- [X] T002 `tests/test_trip_validation.py` の入力例を新形式に合わせ、費目の欠落・負数、採用案Bと異なる参加人数・運転手数、詳細予定の未知ID・重複ID・時刻重複・終了時刻の逆転・対応予定の欠落を拒否するケースを用意する（FR-006）。
- [X] T003 採用案Bを `trip.json` に移行し、`scripts/validate_trip.py` と `src/lib/trip.ts` の入力契約を同じ変更で更新する。data-model.md の [`Trip.title`、`Trip.trip_date`、`Trip.updated_at`、`Trip.events`、`Trip.event_details`、`Trip.cost`、`Trip.vehicle_status`、`Trip.official_links`](data-model.md#trip)、[`Trip.events[].id`、`Trip.events[].time`、`Trip.events[].status`、`Trip.events[].location`、`Trip.event_details[].id`、`Trip.event_details[].time`、`Trip.event_details[].end_time`](data-model.md#itinerary-event)、[`Trip.cost.items.time_yen`、`Trip.cost.items.distance_yen`、`Trip.cost.items.coverage_yen`、`Trip.cost.items.tolls_yen`、`Trip.cost.items.fuel_parking_yen`、`Trip.cost.participant_count`、`Trip.cost.driver_count`、`Trip.cost.status`、`Trip.vehicle_status`](data-model.md#cost-and-vehicle)、[`Trip.official_links.road`、`Trip.official_links.parking`](data-model.md#official-links-and-publication) を適用する。費目の合計と同乗者の均等割は BigInt で算出し、現行ページの呼び出しを新形式でも動作させる（FR-003、FR-006、FR-008、FR-010）。

## Phase 3: User Story 1 - 集合情報をすぐに確認する (Priority: P1) 🎯 MVP

**Goal**　共有URLを初めて開いた参加者が、旅行日と集合情報をすぐに読める。

**Independent Test**　[quickstart.md](quickstart.md) の配信パスで初期表示を開き、ローカルブラウザの初期画面で集合時刻・場所を読めることを確認する。

- [X] T004 [US1] `src/app/overview/page.tsx` で旅行日、集合時刻・場所・確定状態、車の手配状況、最終更新日時を概要にまとめ、`src/app/page.tsx` の入口リンクと共有URLの直接アクセスを確認する（FR-001〜FR-003）。
- [X] T005 [US1] [quickstart.md](quickstart.md) に沿ってローカルプレビューを開き、集合時刻・場所が初期画面に表示されることを確認して、使用したブラウザを検証記録に残す（SC-001）。

## Phase 4: User Story 2 - ドロワーで知りたい項目の画面を開く (Priority: P2)

**Goal**　ドロワーで本文を切り替え、行程・費用・交通案内を確認できる。

**Independent Test**　4画面を順に選び、本文が常に1画面分であること、費用表と計算方法、行程トグル、公式リンクを確認する。

- [X] T006 [P] [US2] `tests/test_overview_export.py` の3項目移動と4人割りの期待値を [公開契約](contracts/public-overview.md) に合わせる。静的HTMLの画面ID、費目と負担表示、主要予定、入口と公式リンクを確認し、実際の可視性と操作はブラウザ検証で確認する（FR-002、FR-003、FR-008、FR-010）。
- [X] T007 [P] [US2] `src/app/overview/_components/section-navigation.tsx` で、[公開契約](contracts/public-overview.md) の4つのフラグメントにリンクする。選択後に閉じて表示先の見出しへフォーカスを移す。選択せず閉じた場合の画面・位置、Escape 後のフォーカスを保つ（FR-002、FR-005）。
- [X] T008 [P] [US2] `src/app/overview/_components/cost-calculation-dialog.tsx` に「計算方法を見る」とラベル付きダイアログを実装する。採用案Bの距離料金の式と例、閉じるボタンと Escape、起点へのフォーカス復帰を扱う（FR-005、FR-009）。
- [X] T009 [US2] `src/app/overview/page.tsx` と `src/app/overview/overview.module.css` に4つの本文を接続する。フラグメントに対応する本文だけを表示し、フラグメントなしまたは未知の値では概要を表示する。着地点の見出しと公式リンクを置き、JS無効時の閲覧も確保する（FR-002、FR-003、FR-005）。
- [X] T010 [US2] `src/app/overview/page.tsx` で費目、概算合計、運転手0円、同乗者の1人分、各自負担を意味の通る表と補足で表示し、表の下に T008 のダイアログを接続する（FR-003、FR-008、FR-009）。
- [X] T011 [US2] `src/app/overview/page.tsx` と `src/app/overview/overview.module.css` で、主要6件と時刻付き詳細を時刻順に表示する。「詳細を表示」チェックボックスで詳細行と経由地・休憩の補足を切り替え、主要予定は常に表示する（FR-003、FR-010）。
- [X] T012 [US2] [quickstart.md](quickstart.md) に沿い、4画面、フラグメント付き直接アクセス、戻る・進む、未選択で閉じる操作、JavaScript 無効時の閲覧、費用表・ポップアップ・行程トグル・公式リンクを確認する（SC-002）。

## Phase 5: User Story 3 - 端末に合った方法で操作する (Priority: P3)

**Goal**　狭い画面でも読め、タッチとキーボードのどちらでも操作できる。

**Independent Test**　幅320で全画面を読み、キーボードで全操作に到達する。幅375・1280では仕様の配色・寸法・配置を確認する。

- [X] T013 [P] [US3] `src/app/overview/overview.module.css` で費用表・ダイアログを含む新規要素を320 CSSピクセルに収め、[DESIGN.md](../../DESIGN.md) の文字階層・配色・角丸・余白と概要のブレークポイントを確認する（FR-004、FR-007）。
- [X] T014 [P] [US3] `src/app/globals.css` のフォーカス規則をドロワー、ダイアログの開閉ボタン、行程のチェックボックス、公式リンクで確認し、必要なフォーカス表示を補う（FR-005）。
- [X] T015 [US3] [quickstart.md](quickstart.md) の全画面幅とタッチ・キーボード検証を行う。フォーカスの進み方と復帰、非表示画面のタブ順、横スクロールや文字切れ、レイアウト境界、視覚仕様を確認する（SC-002、SC-003、SC-005）。

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T016 [P] `要件定義書.md` に2026-12-02の費用負担の合意を記録し、`docs/cost-comparison.md`、`docs/trip-plan.md`、`docs/line-guide.md` の採用案Bの金額と説明をそろえる。比較時の条件、公式根拠、拘束時間、予約・運転担当の扱いを明示する（FR-008）。
- [X] T017 `./harness/verify.sh` と [quickstart.md](quickstart.md) のローカル検証を行う。有効な更新と不正入力の拒否、同一データ再ビルド時の更新日時、公開物の情報制約を確認し、チェック別の結果を本ファイルに記録する（FR-006、SC-004）。

## Dependencies & Execution Order

- **共通基盤**　T001 → T002 → T003。入力・検証器・読み込みは一緒に移行する。
- **US1**　T003 → T004 → T005。T005 のローカル確認と US2 の準備は並行できる。初期表示を変える作業の前に T005 用のビルドを取得する。
- **US2**　T003 後に T006・T007・T008 を別ファイルで並行作業できる。T009 は T004・T007 の後、T010 は T008・T009 の後、T011 は T010 の後に行う。T012 は T006 と T009〜T011 の完了後に確認する。
- **US3**　T012 の後、T013 と T014 を別ファイルで並行作業できる。両方の完了後に T015 を行う。
- **全体検証**　T015 → T016 → T017 の順で進め、旅行資料を含む変更全体をハーネスで確認する。

## Implementation Strategy

1. MVP は共通基盤と US1。共有URLと同じ配信パスで、初回の集合情報を確認する。初回に概要だけが表示される条件は、T009完了後にT012で検証する。
2. US2 で画面切り替え・費用・トグルを追加し、US3 で各端末の表示と操作を検証する。
3. 旅行資料を更新し、ローカルの検証結果を記録する。

## 検証記録

2026-12-02の実装版で以下を確認した。

- T001・T002・T003・T006　Node.js 24.13.0 で既存ロックファイルからローカルキャッシュを使って `npm ci --offline` を実行した。ビルドで `out/overview.html` を生成し、入力検証と静的出力のテスト5件が成功した。
- T004・T005　共有URLと同じローカル配信パスへの直接アクセスと入口からの遷移を確認した。375×667の初期画面で旅行日、集合時刻、集合場所、確定状態が見えた。Playwright の表示確認は Chromium で196ms、Firefox で597ms。
- T012・T015　Chromium と Firefox で4画面の排他表示、直リンクと未知のフラグメント、戻る・進む、ドロワーを選択せずに閉じたときの位置、キーボードフォーカスとタブ順、JavaScript 無効時の画面と公式リンク、費用表とダイアログ、主要6件と詳細行の切り替えを確認した。Chromium のタッチエミュレーションで各画面間の2操作での切り替えと、ダイアログとトグルの操作を確認した。320、375、767、768、1023、1024、1280 CSSピクセルで横幅と配色・余白・角丸・並びを、320 CSSピクセルで文字切れとダイアログの横幅を確認した。
- T017　隔離コピーで集合場所と更新日時を既存の出力パスに反映し、同一データで再ビルドして更新日時が変わらないことを確認した。不正入力12件はすべてビルド前検証で終了コード1となり、直前の出力ファイルのハッシュが一致した。公開物の情報制約は静的出力テストで確認した。`./harness/verify.sh` は通常のサンドボックス内で11/13件成功、全体の終了コード1。チェック7の変更ポリシーとチェック8のブランチ保護は、GitHub API に接続できず、各終了コード1。GitHub API への接続を許可した再実行では13/13件が成功し、全体の終了コード0。

## 2026-12-02 追加変更

- [X] T019 `src/app/overview/_components/section-navigation.tsx` でハンバーガーボタンとドロワーを実装し、JavaScript 無効時の画面リンクを維持する。
- [X] T020 `trip.json` と `docs/trip-plan.md` に武蔵小杉駅09:00集合と運転手2人を反映し、`src/app/overview/page.tsx` で費用の表示切り替えと展開式の内訳を実装する。

追加変更の検証では、幅320 CSSピクセルのローカルプレビューを Chromium と Firefox で開き、09:00 武蔵小杉駅の表示、ドロワーの開閉とフォーカス、費用の負担区分と内訳、JavaScript 無効時の画面移動を確認した。ハーネスは13/13件成功、終了コード0。

- [X] T021 武蔵小杉駅での集合・解散に合わせ、`trip.json` と `src/lib/trip.ts` の行程表示を更新し、`docs/schedule.md` とLINE案内に時刻の目安を反映する。

## レビュー対応

- [X] T022 `tests/test_overview_export.py` で返却見込み確認と休憩案内の公開出力を検証する。
- [X] T023 data-model.md の [`Trip.event_details[].id` と `Trip.event_details[].time`](data-model.md#itinerary-event) に従い、`trip.json`、`scripts/validate_trip.py`、`src/lib/trip.ts` に返却見込み確認と休憩案内を追加する（FR-010）。
- [X] T024 `src/app/overview/overview.module.css` で費用区分の選択状態でもフォーカス枠を視認できるようにする（FR-005）。
- [X] T025 [quickstart.md](quickstart.md) のローカルプレビューと `./harness/verify.sh` でレビュー対応を検証する。

Chromium と Firefox の幅320 CSSピクセルで、矢印キーで区分を切り替えたときのフォーカス枠と、詳細トグルによる14:30の返却見込み確認・休憩案内の表示と非表示を確認した。ハーネスは13/13件成功、終了コード0。

T022〜T025は実装・検証後に整合性分析を実施した。以降の追加タスクは、作成後かつ実装前に `$speckit-analyze` を実行する。

## ルートの自動遷移

- [X] T026 `src/app/page.tsx` の静的出力でルートから共有URLへ自動遷移させ、設定された配信パスを使う手動リンクも用意する（FR-001）。
- [X] T027 `tests/test_overview_export.py` で自動遷移の設定と手動リンクを確認し、ローカルブラウザで JavaScript 無効時も自動遷移することを確認する（FR-001、SC-001）。

T026・T027はローカルの Chromium と Firefox で、JavaScript 無効時のルートから共有URLへの自動遷移を確認した。

## 見出し配置の改訂

### US1 — 概要の見出しと集合情報

- [X] T028 [US1] `src/app/overview/page.tsx` と `src/app/overview/overview.module.css` で、旅行名を本文の左上の独立した行に置き、日付とメニューボタンは別の行に置く。集合カードを旅行名の下に置き、「集合」「車の手配」はそれぞれカード内の左上に置く。各状態バッジは見出しの下の行に移す。ローカルプレビューの初期表示で旅行日、集合時刻・場所・確定状態を確認する（FR-001、FR-007、SC-001）。

### US2 — 行程・費用・交通の見出しと画面切り替え

- [X] T029 [US2] `src/app/overview/page.tsx` と `src/app/overview/overview.module.css` で、行程・費用・交通の主見出しを各本文の左上の独立した行に置く。主見出しを `h1` にし、既存のフラグメントID、ラベル参照、フォーカスの着地点を保ち、連動する `:target` セレクターを更新する。詳細トグルや費用の操作を別の行に配置し、[公開契約](contracts/public-overview.md) に沿って各画面を開いて操作を確認する（FR-002、FR-005、FR-007、SC-002）。

### US3 — 画面幅と操作の受け入れ確認

- [X] T030 [US3] [quickstart.md](quickstart.md) に沿って全4画面を幅375・1280 CSSピクセルで開き、各見出しが該当領域の左上にあり、同じ行に他の要素がないことを確認する。幅1023・1024で概要が縦並びであること、幅320で横スクロールや文字切れがないこと、タッチ・キーボードとJavaScript無効時の画面移動が機能することを確認し、結果を `specs/002-redesign-trip-overview/tasks.md` に記録する（FR-005、FR-007、SC-002、SC-003、SC-005）。

### 全体検証

- [X] T031 `./harness/verify.sh` を実行し、通過件数、失敗したチェックと終了コードを `specs/002-redesign-trip-overview/tasks.md` に記録する。

**改訂分の依存順**　T028 → T029 → T030 → T031。T028とT029は同じTSXとCSSを編集するので順に行う。改訂分のMVPは、T028を終えた概要で左上の見出しと初期表示の集合情報を確認できること。

### 見出し配置の検証記録（2026-12-02〜2026-12-03）

- T028　Chromium と Firefox の幅375・高さ667 CSSピクセルで共有URLと同じローカル配信パスを開き、旅行日、9:00、武蔵小杉駅、確定状態が初期表示内に収まることを確認した。
- T029・T030　Chromium と Firefox の幅375・1280 CSSピクセルで、全4画面の主見出しと集合・車の手配のカード見出しが各領域の左上にあり、見出し以外の要素が同じ行にないことを確認した。幅1023・1024で概要の縦並び、幅320で全4画面・費用表・計算方法のダイアログに横スクロールや文字切れがないことを確認した。
- T029・T030　両ブラウザでキーボードによる画面選択、移動先見出しへのフォーカスとフォーカス枠、非表示画面のタブ順からの除外、閉じる操作と Escape の後の画面・位置、戻る・進む、行程トグル、費用区分と内訳、ダイアログを閉じた後の起点へのフォーカス復帰を確認した。JavaScript 無効時はルートからの自動遷移、4画面のリンク、公式リンクの遷移先URLを確認した（公式サイトへの通信はブラウザテストで代替応答を使用）。Chromium のタッチエミュレーションで画面間の全12通りの2操作での切り替えと、トグル・ダイアログの操作を確認した。
- T031　`./harness/verify.sh` の初回は11/13件通過、全体の終了コード1。一時的な設定ディレクトリを使用したため GitHub CLI が既存認証を参照できず、チェック7（変更ポリシー）と8（ブランチ保護）が各終了コード1。通常の設定ディレクトリで GitHub API に接続できる環境で再実行し、13/13件通過、全体の終了コード0。
