# 公開契約 — overview.html

この文書は初回公開時の契約。現在のルートと共有URLの挙動は [Webしおりの現行公開契約](../../002-redesign-trip-overview/contracts/public-overview.md) を参照。

- 公開先はPagesが示すプロジェクトサイトの `overview.html`。想定URLは `https://taiki2523.github.io/taisho-driving-gotemba/overview.html`。確定URLは初回公開で確認する。
- スマートフォンで開くと、先頭に旅行日と集合。その下に行程、概算費用と各自負担、車の状態、公式リンク、最終更新日時を表示する。縦スクロールで読める構成とする。
- 参加者が使うOSの標準ブラウザ（iOSはSafari、AndroidはChrome）から、URLを直接開いてログインなしで閲覧できる。集合情報の確認方法は[検証手順](../quickstart.md#スマートフォンでの受け入れ確認)を参照する。
- 生成時に公開用フィールドのみを読み、タイトル・場所・リンクをエスケープする。成果物への投入は `dist/overview.html` と、相対リンクでしおりに案内する `dist/index.html` のみ。入力データ、設定、ログ、予約情報を配布ディレクトリに含めない。
- 無効な入力に対して生成コマンドは非ゼロを返す。既定ブランチで検証に失敗した場合、公開ジョブへ進まない。幹事は実行結果で成否を確認できる。
