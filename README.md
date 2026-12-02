## 開発環境

Codex で `$ai-template-setup` を呼ぶと再設定できます。検証は `./harness/verify.sh` で実行します。

## 2026年12月12日 御殿場ドライブ計画

- [要件定義書](要件定義書.md)
- [旅行計画書](docs/trip-plan.md)
- [プラン別費用比較表](docs/cost-comparison.md)
- [当日のタイムスケジュール](docs/schedule.md)
- [リスク・代替案一覧](docs/risk-and-alternatives.md)
- [LINE共有用の旅行案内](docs/line-guide.md)

Markdownで管理する文書プロジェクトです。B案と8:15集合が確定し、車両情報は主催者からの連絡待ちです。ハーネス導入元は ai-template の `2e4c591f15721823d84028f32787c3fb21425b12`、Spec Kit は v1.4.3 です。

## Webしおりの更新

1. 公開用の [trip.json](trip.json) を編集します。掲載内容を変更したときは `updated_at` も日本時間のISO 8601形式（例 `2026-12-02T08:30:00+09:00`）で更新します。同一データを再公開するときは元の日時を維持します。
2. `./harness/verify.sh` で検証し、`python3 -m http.server 8000 --directory dist` で [ローカルのしおり](http://localhost:8000/overview.html) を確認します。
3. PRの検証成功を確認して既定ブランチへ反映します。公開元を GitHub Actions に設定すると、Actions の「Trip overview」で公開結果を確認できます。成功した実行の `github-pages` のURLから `overview.html` を開きます。
4. 公開に失敗した場合は、Actionsの失敗箇所と最後に成功したコミットを確認し、公開中の内容と照合します。必要に応じて正常版をPRで復元し、再公開します。

[公開中のWebしおり](https://taiki2523.github.io/taisho-driving-gotemba/overview.html) で初期旅程を確認済みです。検証と復旧の詳細は [起動・検証手順](specs/001-publish-trip-overview/quickstart.md) を参照してください。
