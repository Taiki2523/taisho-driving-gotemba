---
description: "御殿場ドライブのWebしおりの実装タスク"
---

# Tasks: 御殿場ドライブのWebしおり

**入力**　[仕様](spec.md)・[計画](plan.md)・[技術調査](research.md)・[データモデル](data-model.md)・[公開契約](contracts/overview.md)・[検証手順](quickstart.md)

## Format: `[ID] [P?] [Story] Description`

`[P]` は同じ段階で他の作業と並行可能。

## Path Conventions

作業対象のファイルパスはリポジトリルート基準。文書リンクはこのファイルの位置を基準とする。

## Phase 1: Setup

- [X] T001 `.gitignore` に生成先 `dist/` を追加し、生成物をGitの管理対象外にする。

## Phase 2: Foundational

- [X] T002 [P] `trip.json` に採用済みB案の公開用データを登録する。[データモデル](data-model.md)と `docs/schedule.md`、`docs/cost-comparison.md` を照合し、8:15集合、概算13,110円、手配中を初期値にする。
- [X] T003 [P] `scripts/build_overview.py` に入力解析と検証を実装する。[データモデル](data-model.md)に従い、`公開用旅行データ.title`、`公開用旅行データ.trip_date`、`公開用旅行データ.updated_at`、`公開用旅行データ.events`（必須ID、件数、時刻、順序、状態、集合場所）、`公開用旅行データ.cost.total_yen`、`公開用旅行データ.cost.participant_count`、`公開用旅行データ.cost.status`、`公開用旅行データ.vehicle_status`、`公開用旅行データ.official_links` を検証し、未知フィールドや不正値を公開処理前に拒否する。

## Phase 3: User Story 1 - 当日の行程を見る (Priority: P1)

**Goal**　スマートフォンで集合・行程・費用・車の状況と公式リンクを確認できる。

**Independent Test**　参加者が使うOSごとに、スマートフォンの標準ブラウザで公開URLを直接開き、集合時刻と場所を30秒以内に確認する（SC-001）。概算と手配中の表示、公式リンクも照合する。

- [X] T004 [P] [US1] `tests/test_overview.py` に初期旅程、1人約3,278円、車の手配中、HTMLの文字エスケープ、許可した出力ファイルだけが生成されることの回帰テストを追加する。
- [X] T005 [P] [US1] `templates/overview.html` にスマートフォン向けのしおりを作る。旅行日と集合を先に示し、行程、費用と各自負担、車の状況、公式リンク、最終更新日時を掲載する。
- [X] T006 [US1] `scripts/build_overview.py` で検証済み入力を表示用に整形し、文字と属性をエスケープして `dist/overview.html` と案内用 `dist/index.html` を生成する。T004・T005完了後に回帰テストを通す。
- [ ] T007 [US1] T006の生成物とT010で確認した固定URLを使い、`specs/001-publish-trip-overview/quickstart.md` のスマートフォン受け入れ手順を実行する。参加者が使うOSごとにSafari（iOS）またはChrome（Android）でURLを直接開き、初回閲覧で集合時刻と場所を30秒以内に見つけられることと、初期表示・公式リンクを確認する。OS・ブラウザ・所要時間・結果を記録する。環境を用意できない場合は未実施と理由を記録し、タスクは未完了とする。LINEから開く確認は任意。

## Phase 4: User Story 2 - 同じURLで変更を共有する (Priority: P1)

**Goal**　有効な変更だけを固定URLへ公開し、幹事が更新の成否を確認できる。

**Independent Test**　公開済みの試験用URLで車の状態を更新し、同じURLに値と更新日時が反映されることを確認する。無効な変更を別途試し、旧版が残ることを確認する。

- [X] T008 [P] [US2] `tests/test_overview.py` に集合場所の欠落、時刻の不整合、予約番号などの未知フィールド、許可外のリンク先を拒否し、終了コードが非ゼロになる回帰ケースを追加する。
- [X] T009 [P] [US2] `.github/workflows/overview-pages.yml` にPRと既定ブランチの検証・生成、および既定ブランチ限定の公開を設定する。公開ジョブを検証成功に依存させ、`dist/` の2ファイルのみを配布する。公開を直列化し、実行前に対象コミットが既定ブランチの最新か確認する。
- [X] T010 [US2] `specs/001-publish-trip-overview/quickstart.md` に沿って、対象リポジトリのSettings → Pagesで公開元を確認し、権限を得た環境で初回公開と固定URLを確認する。
- [ ] T011 [US2] `specs/001-publish-trip-overview/quickstart.md` の「公開と復旧の試験」に従い、試験用リポジトリを用意する。正常更新、同一データの再公開時の日時維持、無効な更新時の旧版保持、公開対象を確認する。公開環境のブランチ制限で失敗を模擬し、制限復元後の正常版の再公開まで検証して結果を記録する。

## Phase 5: Polish & Cross-Cutting Concerns

- [X] T012 [P] `harness/checks` に生成と回帰テストの入口を追加し、`./harness/verify.sh` の結果と実行できなかった項目を記録する。
- [X] T013 [P] `README.md` に公開用データの更新手順、公開結果の確認場所と確定URLを記載する。掲載内容を変更したときに `updated_at` も更新することと、同一データの再公開では日時を維持することを明記する。URLが未開通の場合は公開状態を明記する。
- [ ] T014 `docs/line-guide.md` に疎通確認済みの固定URLを追加し、集合場所・時刻をしおりと照合する。

## Dependencies & Execution Order

| 段階 | 着手条件 | 並行作業 |
|---|---|---|
| 準備・共通基盤 | T001から着手 | T002の初期データとT003の検証 |
| US1 | T002・T003完了 | T004のテストとT005のテンプレート。その後T006。T007はT010で確認した固定URLが必要 |
| US2 | T003の検証仕様が確定。公開試験はT006の生成物が必要 | T008の失敗テストとT009のワークフロー。その後T010 → T011 |
| 仕上げ | T006・T008完了でT012、T013は開通前から記載可能。T014はT007・T010・T011完了後 | T012のハーネス整備とT013の運用手順 |

## Implementation Strategy

### MVP First (User Story 1 Only)

T006まででローカルしおりを完成させる。T010で固定URLを確認できたらT007でUS1の受け入れ確認を行う。

### Incremental Delivery

共有可能な初回リリースはT007とT011の完了を条件とする。T010の後、参加者向けのブラウザ確認（T007）と試験環境での公開検証（T011）は並行して実施できる。両方の結果を確認してからT014でURLをLINE案内に反映する。リポジトリ権限が未確認でも、生成とローカル検証およびワークフロー作成までは進められる。

## 実装・検証記録

- ローカルで回帰テスト5件、生成、HTTPでの入口・しおりの表示と入力JSONの非配信を確認した。更新データの反映、同一データの再生成時の日時維持、無効な入力時の直前生成物維持は回帰テストで確認済み。
- `./harness/verify.sh ci` は6件合格。GitHub APIに接続できる環境で `./harness/verify.sh` は11件すべて合格（終了コード0）。接続制限下の実行では `changes` と `protection` がGitHub APIに接続できず、各終了コード1。
- 2026-12-02にiPhone 13相当のChromiumエミュレーションで、8:15とJR川崎駅中央東口改札外が初期画面に収まり、横スクロールがないことを確認した。初期の行程・費用・車の状態・公式リンク2件と、入力JSONがHTTP 404になることも確認した。T007は対象ブラウザの検証環境がないため未実施。Chromiumエミュレーションは画面幅の事前確認として記録する。
- T010はPagesの公開元がGitHub Actionsであることと、固定URLがHTTP 200で初期旅程を返すことを確認した。既定ブランチ `main` の実行 [46858449097](https://github.com/Taiki2523/taisho-driving-gotemba/actions/runs/46858449097) は再実行後に `validate` と `publish` が成功し、固定URLのHTTP 200を再確認した。
- T011は公開試験環境が未確認。T014はT007・T010・T011完了後に実施する。
