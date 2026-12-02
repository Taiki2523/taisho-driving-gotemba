# Research

## App Router のファイル配置

- **決定**　`src/app` を採用し、ルート固有の UI と CSS Modules を各ルートに置く。設定ファイルはルートに置き、共通スタイルは `globals.css`、データ読み込みと整形は `src/lib/trip.ts` に置く。
- **理由**　Next.js のルート規約を使い、公開パスと画面固有のファイルを見つけやすくする。既存の旅行文書や検証用ディレクトリとアプリのソースを区別できる。[Project Structure](https://nextjs.org/docs/app/getting-started/project-structure) [CSS](https://nextjs.org/docs/app/getting-started/css)
- **検討した案**　ルート直下の `app/`、全画面共用の `components/`。

## 静的出力と既存URL

- **決定**　`src/app/overview/page.tsx` を `output: 'export'`、`trailingSlash: false` で `out/overview.html` に出力する。ビルド時に `basePath: '/taisho-driving-gotemba'` を設定し、`_next/` を含む `out/` 全体を公開する。
- **理由**　共有済みのファイル名と Pages のプロジェクトパスをそのまま使える。既存の Actions の検証・公開分離も引き継げる。[Static Exports](https://nextjs.org/docs/app/guides/static-exports) [basePath](https://nextjs.org/docs/app/api-reference/config/next-config-js/basePath) [GitHub Pages の公開元](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- **検討した案**　末尾スラッシュ付きのディレクトリ出力、別ホストのサーバー配信。

## 操作と描画の境界

- **決定**　ページと行程を Server Component としてビルド時に描画する。プルダウンは `details` とセクションへのアンカーを使い、選択後の開閉とフォーカス管理を小さな Client Component で補う。
- **理由**　初期 HTML だけで旅行情報と公式リンクが読める。ブラウザのイベント処理を案内操作に閉じ込められる。[Server and Client Components](https://nextjs.org/docs/app/getting-started/server-and-client-components)
- **検討した案**　ネイティブの開閉とアンカーだけで構成する案、ページ全体を Client Component にする案。

## データ検証と開発ツール

- **決定**　既存 Python の `load_trip` と検証テストを再利用し、npm の `prebuild` で検証する。Next.js 16 系を Node.js 24 でビルドし、ローカルと CI でロックファイルを共有する。ESLint と型チェックはビルドと個別に実行する。
- **理由**　移行時の入力規則の差を抑え、検証・ビルド・公開の失敗箇所を判別できる。対応ブラウザの下限は実機受け入れ時に参加者端末と照合する。[Next.js Installation](https://nextjs.org/docs/app/getting-started/installation)
- **検討した案**　同時に TypeScript のスキーマへ移行する案、既存 Python レンダラーを並行運用する案。
