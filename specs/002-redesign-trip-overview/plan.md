# Implementation Plan: WebしおりのUI刷新

**Branch**　`fix/overview-root-redirect` | **Date** 2026-12-02 | **Spec** [spec.md](spec.md)

**Input**　`specs/002-redesign-trip-overview/spec.md`

## Summary

既存の静的出力を使い、ドロワーで概要・当日の行程・費用・交通・駐車場の本文を切り替える。概要には集合情報を置く。費用画面は費目別の表と運転手・同乗者の負担額を表示し、距離料金の計算方法をポップアップで開けるようにする。行程画面はトグルで経由地・休憩などの補足を追加する。全4画面の主見出しとカードの小見出しは、それぞれの領域の左上に置き、見出しだけで1行を使う。

## Technical Context

- **Language/Version**　TypeScript（strict）、Node.js 24、Python 3.11。
- **Primary Dependencies**　既存ロックファイルの Next.js 16 系、React、npm、ESLint。
- **Storage**　公開用入力はルートの `trip.json`。費目・予定の根拠と合意は旅行文書に記録する。
- **Testing**　Python の既存検証テスト、ESLint、TypeScript、静的ビルド、配信パスでのブラウザ検証。詳細は [quickstart.md](quickstart.md)。
- **Target Platform**　GitHub Pages のプロジェクトサイト。参加者が使う iOS Safari・Android Chrome とデスクトップブラウザ。
- **Project Type**　リポジトリルートに置く単一の静的 Web アプリ。
- **Performance Goals**　ローカルプレビューの初期画面で集合場所と時刻を読める。
- **Constraints**　既存の共有 URL、公開データの検証、最新の既定ブランチのコミットのみ公開する条件、正常版の復旧手順を守る。
- **Scale/Scope**　しおり1ページの4画面と共有URLへ自動遷移するルート。外部インターフェースは公開ページと公式情報リンク。

## Constitution Check

設計前・設計後とも適合。

- I・IV　確認日と公式根拠のある採用案Bの見積もりを利用し、共通費用の内訳と個人負担を表示する。旅行資料には比較時の拘束時間も残す。
- II　Spec Kit で仕様・設計を管理し、ハーネスおよびブラウザで検証する。タスク生成後は実装前に分析する。
- III　2026-12-02の負担ルールの合意を旅行資料に反映する。運転者の割り当て、予約、支払いは既存の承認手順に従う。
- V　行程トグルのどちらの状態でも現地出発と返却目標を表示する。旅行資料の出発判断時刻と予約枠は維持する。
- 公開は PR と既存の公開ゲートを経由する。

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
│   │           ├── section-navigation.tsx
│   │           └── cost-calculation-dialog.tsx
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

**Structure Decision**　`src/app/overview/page.tsx` と `src/lib/trip.ts` で検証済みデータを静的描画する。既存のドロワーのリンクとフラグメントを画面切り替えに再利用し、CSS Modules で表示対象を制御する。既存 Client Component は選択後の閉じ方とフォーカスを担当する。費用のダイアログと行程のチェックボックスに必要な操作を画面単位に閉じ込める。

## Migration and Validation

1. `trip.json`、Python の入力検証、TypeScript の読み込み・整形を一緒に更新する。費目と運転手数から負担額を求め、詳細予定は採用案Bの文書と照合する。現行公開データの移行形は [data-model.md](data-model.md) に記載する。
2. [要件定義書](../../要件定義書.md) に2026-12-02の負担ルールを記録し、[費用比較](../../docs/cost-comparison.md)、[旅行計画書](../../docs/trip-plan.md)、[LINE案内](../../docs/line-guide.md) の採用案の説明を突き合わせる。案比較を当初の4人割りで残す場合は、決定時の比較条件と現在の負担額を明示する。初回公開の仕様は当時の記録として扱う。
3. ルートの静的HTMLに即時の meta refresh と手動リンクを出力する。静的出力の構成、`/taisho-driving-gotemba/overview.html`、公式リンク、公開ゲートを使用する。[公開契約](contracts/public-overview.md) の表示条件を実装する。
4. 入力検証と静的出力テストを更新し、無効な費目・人数・詳細予定を拒否すること、正しい費目と負担額を出力することを確認する。排他的な表示、ポップアップ、トグル、幅320 CSSピクセル、タッチとキーボード操作は [quickstart.md](quickstart.md) に沿ってブラウザで確認する。

## 見出し配置の実装方針

- `src/app/overview/page.tsx` で、概要の旅行名と各画面名を、表示中の本文における主見出し（`h1`）として独立させる。概要の旅行日とメニューボタンは別の行に置く。既存のフラグメントID、`aria-labelledby`、フォーカスの着地点は主見出しに引き継ぎ、追加の画面切り替え処理は設けない。
- 集合・車の手配の小見出しは `h2` としてカード内の左上に置き、状態バッジは見出しの下に表示する。行程・費用・交通の主見出しは各本文領域の左上に置き、トグルなどの操作部品は別の行に配置する。費用のラジオグループの凡例や内訳の開閉ラベルは操作に必要な要素として保持する。
- `src/app/overview/overview.module.css` で概要のデスクトップ向け横並びを解除し、全幅で見出し用の行を確保する。現在は `:has(> h2:target)` が画面切り替えを判定しているため、主見出しの階層変更と同時にセレクターを更新し、見出しとカードを含む画面全体を表示・非表示にする。
- 旅行データのスキーマや公開条件には追加変更がない。見出しの階層、配置、フォーカスと既存操作を [quickstart.md](quickstart.md) に沿って確認する。

## レビュー対応

詳細行程の既存の時刻付きIDと補足IDの仕組みを使い、返却見込み確認と休憩案内を追加する。費用の区分はネイティブのラジオボタンを使い、キーボードフォーカス時にラベル全体の外周へフォーカス枠を出す。
