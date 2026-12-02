# 起動・検証手順

以下は実装後に実行する。ローカルの前提はPython 3.11以上。公開確認には対象リポジトリへの権限と、Pagesの公開元にGitHub Actionsを指定する設定が必要。

## ローカル

```sh
python3 -m unittest discover -s tests
python3 scripts/build_overview.py
python3 -m http.server 8000 --directory dist
```

`http://localhost:8000/overview.html` を開く。狭い画面幅で必須項目を読めることを事前確認する。生成先のファイル一覧とHTMLを調べ、[公開契約](contracts/overview.md)の範囲を満たすことを確認する。

## スマートフォンでの受け入れ確認

必要に応じて実施する。LINE案内へのURL反映はT010の固定URL確認を条件とする。

1. 参加者が使うOSごとにスマートフォンを用意する。iOSではSafari、AndroidではChromeを使う。
2. 参加者役がブラウザのアドレス欄からPagesの `overview.html` を初めて開く。開く操作から計測し、ログインを求められずに、集合時刻の8:15と集合場所のJR川崎駅中央東口改札外を30秒以内に見つけられることを確認する。
3. 行程、費用、車の手配状況を確認し、道路と駐車場の公式リンクを開く。OS、ブラウザ、所要時間、確認結果を記録する。LINEから開く動作の確認は任意とする。

対象の端末や公開URLを利用できない場合は、該当する受け入れ確認を未実施として理由を記録する。画面幅のエミュレーションを行った場合は事前確認として記録する。

## GitHub Pages

Pagesの公開元を GitHub Actions に設定し、`github-pages` 環境で既定ブランチの公開を許可する。正常な変更をPR経由で既定ブランチに反映し、Actionsの `validate` と `publish` が成功した実行から公開URLを開く。`overview.html` がHTTP 200を返し、初期旅程が表示されることを確認する（T010）。
