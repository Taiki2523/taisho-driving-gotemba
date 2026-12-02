# Implementation Plan: 御殿場ドライブのWebしおり

**作業ブランチ**　`docs/overview-browser-validation`
**作成日**　2026-12-02
**入力**　[機能仕様](spec.md)

## Summary

B案のWebしおりを固定URL `overview.html` で公開する。幹事が公開用旅行データを更新し、既定ブランチに取り込むと、GitHub Actionsが検証・生成・公開を行う。最初の公開にはリポジトリへのアクセスとPages設定が必要。

## Technical Context

| 項目 | 採用案 |
|---|---|
| 言語・依存 | Python 3.11以上の標準ライブラリ、HTMLとCSS。生成時だけPythonを使う |
| データ | UTF-8の `trip.json`。Webしおりの公開用データの編集元 |
| 配信 | GitHub Pagesのプロジェクトサイト。しおりは `dist/overview.html`、入口は `dist/index.html` |
| 検証 | Pythonの標準テスト、既存のハーネス、参加者が使うOSの標準ブラウザ（iOSはSafari、AndroidはChrome）、同一URLへの更新と失敗時の確認 |
| 規模 | 4人の日帰り旅行、1ページ。スマートフォンで30秒以内に集合情報を確認 |
| 制約 | 公開可能な情報のみ。道路・駐車場は公式リンクで案内。予約・決済は対象外 |

## Constitution Check

| 原則 | 設計前・設計後の確認 |
|---|---|
| 公式情報と根拠 | NEXCOと施設公式へのリンクを掲載。時刻の確度を表示 |
| 検証 | 差分、入力、生成結果、公開URLを段階別に確認。端末を用意できない場合は対象ブラウザの受け入れ確認を未実施として記録 |
| 参加者の承認 | 既定ブランチ反映を公開の起点にする。車は幹事が手配し、状況更新のみを扱う |
| 比較条件 | B案の共通費用と各自負担を保持。比較表は既存文書で管理 |
| 時間の余裕 | 現地集合・出発と返却目標を保持。未確認の予約枠は掲載しない |

設計上の例外なし。既存ハーネスのリモート検査と要件合意記録の実行結果は文書設計の確認と区別する。

## Project Structure

### Documentation (this feature)

- [機能仕様](spec.md)
- [実装タスク](tasks.md)
- [技術調査](research.md)
- [データモデル](data-model.md)
- [公開契約](contracts/overview.md)
- [起動・検証手順](quickstart.md)

### Source Code (repository root)

| パス | 役割 |
|---|---|
| `trip.json` | 幹事が更新する公開用データ |
| `scripts/build_overview.py` | 入力検証、時刻・費用の表示整形、HTML生成 |
| `templates/overview.html` | 同梱CSSを含むモバイル向けテンプレート |
| `dist/overview.html`・`dist/index.html` | しおりと、しおりへのリンクだけを持つ入口。Git管理から除外し、Pagesに配布 |
| `tests/test_overview.py` | 入力エラー、初期値、HTMLエスケープ・配布対象の回帰検証 |
| `.github/workflows/overview-pages.yml` | PR検証と既定ブランチの公開 |
| `harness/checks` | 生成・検証の実行入口を既存ハーネスへ追加 |

## 実施順序

1. 公開用データと入力検証を実装し、[データモデル](data-model.md)に照合する。
2. しおりを生成し、[公開契約](contracts/overview.md)に沿って表示と公開対象をローカルで確認する。
3. PRは検証のみ実行する。既定ブランチは検証成功後に `dist/` を受け渡して公開する。公開ジョブを直列にし、実行前に対象コミットが既定ブランチの先頭か確認して古い実行をスキップする。
4. Pagesの初回公開と固定URLを確認後、[検証手順](quickstart.md#スマートフォンでの受け入れ確認)に従い、参加者が使うOSごとにSC-001を実施する。LINEから開く動作の確認は任意とする。並行して、[試験用リポジトリ](quickstart.md#公開と復旧の試験)で更新、入力エラー、公開失敗と復旧を確認する。
