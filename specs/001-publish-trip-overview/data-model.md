# データモデル

`trip.json` はしおりの編集元。記載は公開用の値に限る。

| フィールド | 型・検証 | 初期値 |
|---|---|---|
| `title` | 空でない文字列 | 御殿場アウトレット ドライブ |
| `trip_date` | 実在する日付 `YYYY-MM-DD` | 2026-12-12 |
| `updated_at` | ISO 8601日時、オフセット `+09:00` | 初回データの確認時に入力 |
| `events` | 下表の必須イベントを各1件。日本時間 `HH:MM`、掲載順に厳密昇順 | 下表 |
| `cost` | `total_yen` は非負整数、`participant_count` は正の整数、`status` は `estimated` または `confirmed` | 13,110円／4人／概算。表示額は四捨五入で約3,278円 |
| `vehicle_status` | `pending` または `confirmed` | `pending`（手配中） |
| `official_links` | 道路・駐車場へのHTTPSリンク各1件。所定の公式ホストのみ | [NEXCO](https://tomei.c-nexco.co.jp/tr1-2026/)・[施設アクセス](https://www.premiumoutlets.co.jp/gotemba/access/) |

| イベントID | 時刻 | 状態・表示 |
|---|---|---|
| `meetup` | 08:15 | 確定。場所は必須で、JR川崎駅中央東口改札外 |
| `arrive` | 10:40 | 予定。御殿場プレミアム・アウトレット到着 |
| `regroup` | 15:20 | 予定。車に集合 |
| `depart` | 15:30 | 予定。現地出発 |
| `return_vehicle` | 18:15 | 返却目標 |
| `dismiss` | 18:30 | 予定。川崎駅解散 |

イベントの状態は `confirmed` または `planned`。車は手配確認後に `pending` から `confirmed` へ更新し、手配が取り消された場合は戻せる。車両の個別情報や自由記述欄は設けず、未知フィールドを拒否する。ソース変更時は幹事が旅程の関連文書と合うか確認する。
