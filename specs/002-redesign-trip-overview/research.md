# Research

## App Router のファイル配置

- **決定**　`src/app` を採用し、ルート固有の UI と CSS Modules を各ルートに置く。設定ファイルはルートに置き、共通スタイルは `globals.css`、データ読み込みと整形は `src/lib/trip.ts` に置く。
- **理由**　Next.js のルート規約を使い、公開パスと画面固有のファイルを見つけやすくする。既存の旅行文書や検証用ディレクトリとアプリのソースを区別できる。[Project Structure](https://nextjs.org/docs/app/getting-started/project-structure) [CSS](https://nextjs.org/docs/app/getting-started/css)
- **検討した案**　ルート直下の `app/`、全画面共用の `components/`。

## 静的出力と既存URL

- **決定**　`src/app/overview/page.tsx` を `output: 'export'`、`trailingSlash: false` で `out/overview.html` に出力する。ビルド時に `basePath: '/taisho-driving-gotemba'` を設定し、`_next/` を含む `out/` 全体を公開する。
- **理由**　共有済みのファイル名と Pages のプロジェクトパスをそのまま使える。既存の Actions の検証・公開分離も引き継げる。[Static Exports](https://nextjs.org/docs/app/guides/static-exports) [basePath](https://nextjs.org/docs/app/api-reference/config/next-config-js/basePath) [GitHub Pages の公開元](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- **検討した案**　末尾スラッシュ付きのディレクトリ出力、別ホストのサーバー配信。

## 静的HTMLでの画面切り替え

- **決定**　4画面の本文をビルド時に描画する。ドロワーのリンクと `#schedule`、`#cost`、`#travel-info` を再利用し、概要は `#overview` とする。CSS の `:target` と `:has()` で選択中の領域だけを表示し、フラグメントなしや未知のフラグメントでは概要を表示する。JavaScript はネイティブのダイアログをドロワーとして開閉し、選択後に見出しへフォーカスを移す。JavaScript 無効時は通常のリンクを表示する。
- **理由**　フラグメントは静的配信でも解決でき、共有済みのURL、直接リンク、ブラウザの戻る・進むが使える。JavaScript を無効にしても各画面の本文と公式リンクに到達できる。[Next.js Server and Client Components](https://nextjs.org/docs/app/getting-started/server-and-client-components) [Selectors Level 4](https://www.w3.org/TR/selectors-4/)
- **検討した案**　React の選択状態と JavaScript 無効時の代替表示、URL を分ける静的ページ。

## 見出しとカードの配置

- **決定**　各画面の主見出しとカードを同じ画面領域に含め、画面幅を問わず縦に配置する。ページ見出しは本文領域の左上、カードの小見出しはカード内の左上に表示し、操作や状態表示は見出しと別の行に置く。
- **理由**　全画面で見出しの階層と位置が揃う。既存のフラグメントによる画面切り替えと、主見出しへのフォーカスを継続できる。
- **検討した案**　デスクトップで旅行名と集合カードを並べる既存配置、カード内で小見出しとバッジを横に並べる既存配置。どちらも FR-007 の配置条件と一致しない。

## 補足の操作

- **決定**　距離料金の補足はラベル付きのネイティブ `dialog` をボタンから開き、閉じるボタンと Escape に対応する。行程ではラベル付きチェックボックスの状態で詳細行を表示する。
- **理由**　ダイアログを閉じた後は起点に戻れ、トグルでは主要予定を残したまま詳細を切り替えられる。必要な金額と負担範囲は費用画面だけで読める。[HTML Standard の dialog](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-dialog-element)
- **検討した案**　ホバーで表示するツールチップ、全行程の常時展開。

## 費用と詳細行程の入力

- **決定**　採用案Bの費目を固定キーで持ち、合計と同乗者1人あたり金額を計算する。主要予定の既存形式を維持し、時刻付き詳細と時刻を決めていない補足を区別する。
- **理由**　費目と合計の転記差を防ぎ、場所や休憩の補足に架空の時刻を入れずに済む。採用案Bの根拠は旅行資料で確認できる。[費用比較](../../docs/cost-comparison.md) [当日のタイムスケジュール](../../docs/schedule.md) [旅行計画書](../../docs/trip-plan.md)
- **検討した案**　合計と費目を両方編集する入力、主要予定と詳細予定を一つの配列で管理する入力。

## データ検証と開発ツール

- **決定**　既存 Python の `load_trip` と検証テストを再利用し、npm の `prebuild` で検証する。Next.js 16 系を Node.js 24 でビルドし、ローカルと CI でロックファイルを共有する。ESLint と型チェックはビルドと個別に実行する。
- **理由**　移行時の入力規則の差を抑え、検証・ビルド・公開の失敗箇所を判別できる。初期表示はローカルプレビューで検証する。[Next.js Installation](https://nextjs.org/docs/app/getting-started/installation)
- **検討した案**　同時に TypeScript のスキーマへ移行する案、既存 Python レンダラーを並行運用する案。
