# Implementation Plan: WebしおりのUI刷新

**Branch**　`docs/overview-browser-validation` | **Date** 2026-12-02 | **Spec** [spec.md](spec.md)

**Input**　`specs/002-redesign-trip-overview/spec.md`

## Summary

Next.js App Router でしおりを静的出力する。集合情報を最初に表示し、行程・費用・交通案内に移動するプルダウンを備える。既存の公開データと検証規則を使い、GitHub Pages の共有済み `overview.html` を維持する。

## Technical Context

- **Language/Version**　TypeScript（strict）、Node.js 24、Python 3.11。
- **Primary Dependencies**　Next.js 16 系と対応する React、npm、ESLint。実装時にサポートされるパッチ版を選び、ロックファイルをコミットする。
- **Storage**　ルートの `trip.json` を唯一の編集元とする。
- **Testing**　Python の既存検証テスト、ESLint、TypeScript、静的ビルド、配信パスでのブラウザ検証。詳細は [quickstart.md](quickstart.md)。
- **Target Platform**　GitHub Pages のプロジェクトサイト。参加者が使う iOS Safari・Android Chrome とデスクトップブラウザ。
- **Project Type**　リポジトリルートに置く単一の静的 Web アプリ。
- **Performance Goals**　初回表示で集合情報を読める。初回閲覧から30秒以内に集合場所と時刻を特定できる。
- **Constraints**　既存の共有 URL、公開データの検証、最新の既定ブランチのコミットのみ公開する条件、正常版の復旧手順を守る。
- **Scale/Scope**　しおり1画面と既存の入口ページ。外部インターフェースは公開ページと公式情報リンク。

## Constitution Check

設計前・設計後とも適合。機能仕様と計画を Spec Kit で管理し、要件検証を既存のハーネスで実行する。行程、共通費用・個人負担、車両返却時刻、公式情報リンク、確定・予定・概算の表示を引き継ぐ。旅行の合意事項や予約・支払いの扱いは既存運用に従う。実装前にはタスク生成と分析を行い、公開は PR と既存の公開ゲートを経由する。

## Project Structure

### Documentation (this feature)

```text
specs/002-redesign-trip-overview/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── public-overview.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
.
├── next.config.ts
├── package.json
├── package-lock.json
├── tsconfig.json
├── eslint.config.mjs
├── trip.json
├── src/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── globals.css
│   │   ├── page.tsx
│   │   └── overview/
│   │       ├── page.tsx
│   │       ├── overview.module.css
│   │       └── _components/
│   │           └── section-navigation.tsx
│   └── lib/
│       └── trip.ts
├── scripts/
│   └── validate_trip.py
├── tests/
│   ├── test_trip_validation.py
│   └── test_overview_export.py
├── harness/
│   └── checks
└── .github/workflows/
    └── overview-pages.yml
```

**Structure Decision**　設定とデータはルートに置く。`src/app/` はルーティングと共通レイアウトを担当し、`overview/` にしおり専用の UI と CSS Modules を置く。`globals.css` は DESIGN.md の色・余白・文字の共通値と基本スタイルを持つ。`src/lib/trip.ts` はビルド時に使う公開データの読み込み・表示整形を担当する。しおり本体は Server Component として静的生成し、選択後にプルダウンを閉じて移動先にフォーカスを移す操作だけを Client Component に置く。

## Migration and Validation

1. 既存 Python ビルダーから入力検証を抽出し、`prebuild` と Python テストで再利用する。公開対象データは検証後にビルド時に読み込み、配信先の静的ファイルとして入力 JSON をコピーしない。
2. `output: 'export'`、`trailingSlash: false` とし、ビルド時の `basePath: '/taisho-driving-gotemba'` で `out/overview.html` と `out/index.html` を生成する。入口ページには `overview.html` へのリンクを置く。
3. ハーネスを Node.js 検証と静的出力検証に接続する。GitHub Actions で `npm ci` を実行し、検証済みの `out/` のみを公開する。現行の既定ブランチ・最新コミット・同時実行の制約を引き継ぐ。
4. HTML・CSS・JS を実際の配信パスに合わせて配信し、直接アクセス、プルダウン、公開物、異常データ時の公開停止を確認する。切り替えと同じ変更で旧 Python レンダラーと旧テンプレートの参照を解消する。
