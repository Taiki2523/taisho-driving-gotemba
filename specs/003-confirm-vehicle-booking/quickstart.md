# 予約確定の反映を検証する

前提は Node.js 24、Python 3.11以上、プロジェクトの依存関係。未導入の場合はリポジトリルートで `npm ci` を実行する。

1. リポジトリルートで `./harness/verify.sh` を実行する。旅行データ検証、型検査、静的出力検査の合格を確認する。
2. `python3 -m unittest discover -s tests -p 'test_trip_validation.py'` で、予約必須項目が欠落した入力と、返却目標が予約期限を超える入力を一時データで拒否することを確認する。予約情報のない従来の手配中データも検証する。公開ワークフローで検証成功が成果物アップロードの前提であることを確認する。
3. `npm run build` の後、ローカルの HTTP サーバーで `out/` を `/taisho-driving-gotemba/` にマウントし、`http://localhost:8000/taisho-driving-gotemba/overview.html` を開く。例えば一時ディレクトリに `taisho-driving-gotemba` という名前で `out/` へのシンボリックリンクを作り、`python3 -m http.server 8000 --bind 127.0.0.1 --directory <一時ディレクトリ>` で配信できる。
4. [公開契約](contracts/public-booking.md)に沿って概要、行程、費用を確認する。行程は詳細表示のオン・オフで確認する。幅320 CSSピクセルで文字の切れや横スクロールがなく、共有URLを開いてから1分以内に予約枠と返却目標を確認できることを確かめる。
5. 公開用データ・静的出力・共有資料を確認し、掲載対象外の情報が含まれず、予約状態・場所・時刻・費用見込みに不一致がないことを確認する。
