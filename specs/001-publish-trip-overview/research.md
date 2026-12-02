# 技術調査

## 静的HTML生成

- **決定**　公開データをJSONで管理し、Python標準ライブラリで検証して単一HTMLを生成する。表示テキストとリンク属性はエスケープし、公開リンクは所定のHTTPSホストに制限する。
- **理由**　1ページのため依存追加が少なく、閲覧時の外部データ取得なしで集合情報を表示できる。
- **比較案**　HTML直接編集は検証と値の再利用が弱い。ブラウザがJSONを取得する方式は取得失敗やキャッシュの組み合わせを別途扱う必要がある。

## GitHub Pages

- **決定**　Actionsを公開元とし、生成物専用の成果物を公開する。PRはビルドまで。公開ジョブは検証に依存させ、`github-pages` 環境で実行する。ビルドは `contents: read`、公開ジョブに `pages: write` と `id-token: write` を付ける。
- **理由**　無効な変更は公開ジョブに進まず、直前の版が残る。公開操作そのものが失敗した場合の表示は実環境で確認し、必要なら正常コミットを再反映する。
- **比較案**　ブランチのルートや `docs/` を直接公開する場合は公開物の範囲とチェックの強制を別途設計する必要がある。
- **根拠**　[カスタムワークフロー](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)・[入口ファイル](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)・[公開元の設定と公開範囲](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## 更新日時と公式情報

- **決定**　`updated_at` は幹事が内容を確認・更新した日時を日本時間で記録する。同じデータの再公開では値を変えない。道路・駐車場は公式リンクへ案内する。
- **比較案**　ビルド時刻のみ表示すると再実行でも内容が新しく見える。公式情報の自動取得は誤表示や運用負担が増える。

## スマートフォンの受け入れ確認

- **決定**　参加者が使うOSごとに、Safari（iOS）またはChrome（Android）でしおりのURLを直接開く。LINEから開く動作の確認は任意とする。
- **理由**　標準ブラウザで集合情報を見つけられるかを測定できる。環境を用意できない場合は、該当ブラウザの結果を未実施として記録する。
- **比較案**　LINEからの実機確認を必須にすると、LINEの検証環境が必要になる。Chromiumの端末エミュレーションは画面幅の事前確認に使えるが、Safariでの動作や参加者役の所要時間は確認できない。
