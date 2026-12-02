# Data Model

## Trip

`trip.json` の既存契約を使う。必須項目は `title`、`trip_date`（実在する日付、YYYY-MM-DD）、`updated_at`（ISO 8601、+09:00）、`events`、`cost`、`vehicle_status`、`official_links`。掲載変更時にだけ最終更新日時を更新する。

## Itinerary event

旅行には `meetup`、`arrive`、`regroup`、`depart`、`return_vehicle`、`dismiss` がこの順序で各1件ある。`time` は同日の日本時間の HH:MM で狭義単調増加とする。`status` は `confirmed` または `planned`。集合には空でない `location` が必要。

## Cost and vehicle

`total_yen` は非負整数、`participant_count` は正の整数。費用の状態は `estimated` または `confirmed`。1人分は小数点以下を四捨五入し、概算または割り切れない場合は「約」を付ける。電車・食事・買い物は各自負担と表示する。車の状態は `pending` または `confirmed`。

## Official links and publication

`road` と `parking` は既存の許可ホスト `tomei.c-nexco.co.jp` と `www.premiumoutlets.co.jp` への HTTPS URL。各オブジェクトの未知キーおよび JSON の重複キーを拒否し、公開前に参加者名・連絡先・予約番号・車両番号が HTML、埋め込みデータ、静的資産に含まれないことを確認する。検証エラーでビルドを終了し、公開済みの正常版を維持する。
