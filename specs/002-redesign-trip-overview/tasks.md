---
description: "WebしおりのUI刷新を段階的に実装するタスク"
---

# Tasks: WebしおりのUI刷新

**Input**　[spec.md](spec.md)、[plan.md](plan.md)、[research.md](research.md)、[data-model.md](data-model.md)、[公開契約](contracts/public-overview.md)、[quickstart.md](quickstart.md)

**Tests**　既存テストを移行し、仕様の受け入れ確認を各ストーリーと公開前に実施する。

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 `package.json`、`package-lock.json`、`tsconfig.json`、`eslint.config.mjs` に Node.js 24、Next.js 16 系、対応する React、TypeScript strict、ESLint を設定し、lint・型チェック・ビルドのコマンドを定義する。
- [X] T002 [P] `next.config.ts` で静的出力、`trailingSlash: false`、Pages の `basePath: '/taisho-driving-gotemba'` を設定し、`.gitignore` に `.next/`、`out/`、`node_modules/`、生成される型定義・キャッシュを追加する。
- [X] T003 [P] `src/app/layout.tsx`、`src/app/globals.css` を作成し、日本語の文書言語と共通の配色・文字・余白を [DESIGN.md](../../DESIGN.md) に合わせる（FR-004）。

## Phase 2: Foundational (Blocking Prerequisites)

- [X] T004 `scripts/build_overview.py` から公開データ検証を `scripts/validate_trip.py` に抽出し、旧ビルドと `package.json` の `prebuild` で共用する。検証対象は data-model.md の [`Trip.title`、`Trip.trip_date`、`Trip.updated_at`、`Trip.events`、`Trip.cost`、`Trip.vehicle_status`、`Trip.official_links`](data-model.md#trip)、[`ItineraryEvent.id`、`ItineraryEvent.time`、`ItineraryEvent.status`、`ItineraryEvent.location`](data-model.md#itinerary-event)、[`Cost.total_yen`、`Cost.participant_count`、`Cost.status`](data-model.md#cost-and-vehicle)、[`OfficialLinks.road`、`OfficialLinks.parking`](data-model.md#official-links-and-publication)。既存の重複キー・未知キー拒否を維持する（FR-003、FR-006）。
- [X] T005 [P] `src/lib/trip.ts` でルートの `trip.json` をビルド時に読み込み、型、行程ラベル、日付・時刻・金額・状態の表示整形を用意する。費用計算と個人負担表示は data-model.md の [`Cost.total_yen`、`Cost.participant_count`、`Cost.status`](data-model.md#cost-and-vehicle) に従う（FR-003）。
- [X] T006 `tests/test_overview.py` の入力検証ケースを `tests/test_trip_validation.py` に移し、抽出した検証器で確認する。公開ファイルの検証は切り替えまで旧ビルドのテストに残す（T004 に依存、FR-006）。

## Phase 3: User Story 1 - 集合情報をすぐに確認する (Priority: P1) 🎯 MVP

**Goal**　共有URLの初期表示で旅行日、集合時刻、集合場所、確定状態を読める。

**Independent Test**　標準ブラウザで静的出力の `overview.html` を直接開き、操作なしで集合情報が見えることと、費用の概算・車の手配中が文字で分かることを確認する。

- [X] T007 [P] [US1] `src/app/page.tsx` に、既存のサイト入口から `overview.html` へ移動できるリンクを置く。Pages のプレフィックスを反映する（FR-001）。
- [X] T008 [P] [US1] `src/app/overview/page.tsx` を Server Component として作成し、集合情報、時刻順の旅程、費用と負担範囲、車の手配状況、公式リンク、最終更新日時を静的に描画する（FR-001、FR-003）。
- [ ] T009 [US1] `src/app/overview/overview.module.css` で初期画面の集合情報を読みやすく配置し、[quickstart.md](quickstart.md) に沿って `npm ci` と `npm run build` を実行し、生成された `out/overview.html` への直接アクセスと各OSの30秒確認を実施する（FR-001、SC-001、T008 に依存）。

## Phase 4: User Story 2 - プルダウンで知りたい項目に移動する (Priority: P2)

**Goal**　通常のスクロールに加え、プルダウンから3つの案内項目に移動できる。

**Independent Test**　各項目をタッチで2操作で開き、対応する見出しと内容を確認する。選択せず閉じたときの表示位置も確認する。

- [X] T010 [P] [US2] `src/app/overview/_components/section-navigation.tsx` に、開閉できるプルダウンと `#schedule`、`#cost`、`#travel-info` へのリンクを実装し、選択時にプルダウンを閉じて移動先見出しにフォーカスを移す（FR-002、FR-005）。
- [X] T011 [P] [US2] `src/app/overview/page.tsx` に3つの移動先の見出しと ID を付け、キーボードフォーカスを受け取れるようにする（FR-002、T008 に依存）。
- [X] T012 [US2] `src/app/overview/page.tsx` にプルダウンを接続し、[quickstart.md](quickstart.md) に沿って各項目への移動、選択せず閉じる操作、通常スクロール、公式リンクの利用を確認する（FR-002、FR-003、SC-002、T010・T011 に依存）。

## Phase 5: User Story 3 - 端末に合った方法で操作する (Priority: P3)

**Goal**　狭い画面でも読め、タッチとキーボードの両方で操作できる。

**Independent Test**　幅320で表示のはみ出しがなく、幅375と1280でデザイン指定と並びが一致し、キーボードで全項目と公式リンクを操作できることを確認する。

- [X] T013 [P] [US3] `src/app/overview/overview.module.css` にカード・ボタンの寸法、画面幅ごとの概要の並び、320 CSSピクセルで文字が切れない表示を実装する（FR-004、FR-007、T009 に依存）。
- [X] T014 [P] [US3] `src/app/globals.css` でプルダウンの操作部品と公式リンクのフォーカス表示を整える（FR-005）。
- [X] T015 [US3] [quickstart.md](quickstart.md) の画面幅320・375・767・768・1023・1024・1280での表示と境界の並び、全項目へのキーボード移動、フォーカス位置とリンクの起動を確認する（SC-002、SC-003、SC-005、T012〜T014 に依存）。

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T016 [P] `tests/test_overview_export.py` に旧公開ファイル検証を移行し、`out/` の入口・しおり・資産参照・公開対象外情報を [公開契約](contracts/public-overview.md) と照合する（FR-001、FR-006、SC-004）。
- [X] T017 [P] `README.md` の更新・プレビュー・復旧手順を Next.js と Pages の配信パスに合わせる（FR-006）。
- [X] T018 `harness/checks` と `.github/workflows/overview-pages.yml` を切り替える。CI は Node.js 24 と `npm ci` を使い、検証・lint・型チェック・静的ビルド・出力検証を経た `out/` のみを公開する。既定ブランチ・最新コミット・同時実行のゲートを維持する（FR-006、T015・T016 に依存）。
- [X] T019 `scripts/build_overview.py`、`templates/overview.html`、`tests/test_overview.py` を公開切り替えと同じ変更で廃止し、旧ビルドへの参照を確認する。既存ブランチで編集された旅程表示や公開条件は切り替え前に照合する（T018 に依存）。
- [ ] T020 `./harness/verify.sh` と [quickstart.md](quickstart.md) を実行し、正常更新、同一内容再公開時の日時維持、公開物の点検を行う。不正入力の検証用 PR では Actions で検証失敗と公開のスキップを確認し、マージせず試験前後の共有URLの内容と更新日時を照合する。有効な変更の公開結果は PR 反映後に記録する（FR-006、SC-004、T017〜T019 に依存）。

## Dependencies & Execution Order

1. 初期設定 → データ検証と表示整形 → US1 → US2 → US3 の受け入れ → 公開切り替え → 全体検証。
2. US1 の並行例は T007 と T008。両方が完了すると入口としおりをつないで検証できる。
3. US2 の並行例は T010 と T011。契約で定めた移動先 ID を共有し、T012 で接続する。
4. US3 の並行例は T013 と T014。T013 は集合画面の配置完了後に開始し、T015 は US2 接続後に実施する。
5. T016 と T017 は別ファイルで進められる。`package.json` を変更する T004 は T001 の完了後に実施する。

## Implementation Strategy

MVP は初期設定・データ基盤・US1 までとし、ローカルで集合情報を確認する。その後、項目移動、レスポンシブ表示とキーボード操作を追加し、全ストーリーを検証してから PR 経由で公開を切り替える。

## 検証記録（2026-12-02）

- T009 のローカル検証では、Node.js 24 で `npm ci` と静的ビルドが成功した。Linux 上の Chromium と Firefox で、共有 URL と同じパスがリダイレクトなしで HTTP 200 を返し、幅375の初期画面に旅行日、集合時刻、場所、確定状態が表示された。参加者が使う各 OS の標準ブラウザと参加者役による30秒確認が残っている。Linux 上の WebKit は共有ライブラリ不足で起動できなかった。
- T012・T015 は Chromium と Firefox で、指定の7画面幅、配色とカード寸法、キーボード操作、移動先フォーカス、選択せず閉じた場合のスクロール位置、JavaScript 無効時の本文と公式リンクを確認した。タッチは Chromium のモバイルエミュレーションで確認した。
- T020 のローカル検証では、有効な内容変更を同じパスに出力でき、同一データの再ビルドで表示日時が維持された。集合場所欠落・時刻逆転・未知キーの3件は各終了コード1で停止し、直前の `out/overview.html` の SHA-256 が一致した。公開 URL は現在の公開版で HTTP 200 と更新日時（2026年12月02日 02:57 JST）を確認した。新しい成果物の Pages 公開と、不正入力を含む検証用 PR の Actions 実行は未確認。
