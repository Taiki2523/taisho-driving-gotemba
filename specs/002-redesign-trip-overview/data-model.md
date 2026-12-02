# Data Model

## Trip

`trip.json` をビルド時に検証する。必須項目は `title`、`trip_date`（実在する日付、YYYY-MM-DD）、`updated_at`（ISO 8601、+09:00）、`events`、`event_details`、`cost`、`vehicle_status`、`official_links`。掲載変更時にだけ最終更新日時を更新する。

## Itinerary event

旅行には `meetup`、`arrive`、`regroup`、`depart`、`return_vehicle`、`dismiss` がこの順序で各1件ある。`time` は同日の日本時間の HH:MM で狭義単調増加とする。`status` は `confirmed` または `planned`。集合には空でない `location` が必要。

詳細予定は次の入力契約に従う。

| フィールド | 制約 |
|---|---|
| `Trip.event_details[].id` | 下表の許可リストから選ぶ。同じIDは1件まで |
| `Trip.event_details[].time` | 時刻付きのIDで必須。HH:MMの日本時間。時刻なしのIDでは指定不可。主要予定および他の詳細予定と開始時刻を重複させない |
| `Trip.event_details[].end_time` | `lunch` に限り任意。同日の HH:MM で開始時刻より後。他のIDでは指定不可 |

09:00 武蔵小杉駅集合への変更に伴い、貸出開始と往路出発の時刻および対応する補足は入力から外す。採用案Bでは現地到着を11:25、武蔵小杉駅解散を18:45の予定とする。時刻付きの詳細は主要予定と開始時刻順に統合する。時刻なしの補足は下表の対応予定に付け、その予定が入力に含まれることを検証する。同じ予定に付く補足は表の順に表示する。ラベルは許可済みIDから組み立てる。

| 許可ID | 採用案Bの時刻 | 表示 | 現在の掲載 |
|---|---|---|---|
| `vehicle_checkout` | 時刻再調整中 | 貸出開始・車両点検 | 保留 |
| `depart_kawasaki` | 時刻再調整中 | 川崎から出発 | 保留 |
| `outbound_route` | 時刻なし | `depart_kawasaki` の直後に東名川崎IC、足柄スマートICを表示 | 保留 |
| `outbound_rest` | 時刻なし | `depart_kawasaki` の直後に必要に応じて海老名SAなどで休憩と表示 | 保留 |
| `lunch` | 12:00〜12:45 | 昼食の目安 | 掲載 |
| `travel_rest` | 時刻なし | `meetup` の直後に、移動中は必要に応じて休憩する旨を表示 | 掲載 |
| `return_check` | 14:30 | 返却先への到着見込みを確認し、18:15の目標を超える見込みなら現地出発を前倒し | 掲載 |
| `return_route` | 時刻なし | `depart` の直後に足柄スマートIC、東名川崎ICを表示 | 掲載 |

## Cost and vehicle

| フィールド | 制約・採用案B |
|---|---|
| `cost.items.time_yen` | 車の時間料金 5,500円 |
| `cost.items.distance_yen` | 距離料金 3,300円 |
| `cost.items.coverage_yen` | 安心補償 550円 |
| `cost.items.tolls_yen` | 往復高速代 3,760円 |
| `cost.items.fuel_parking_yen` | 燃料追加・駐車費 0円 |
| `cost.participant_count` | 運転手を含む参加人数。今回の採用案Bでは整数の4のみを受理する |
| `cost.driver_count` | 今回の免除人数は2。氏名や運転担当は持たない |
| `cost.status` | `estimated` または `confirmed` |
| `vehicle_status` | `pending` または `confirmed` |

費目はすべて非負の円整数。入力の `total_yen` は廃止し、費目の合計を使う。運転手の共通費用負担は0円。同乗者数は参加人数から免除人数を引き、合計を同乗者数で割る。表示額は既存の整数演算で四捨五入し、割り切れない場合は「約」を添える。概算・確定の区分を表に表示する。費目と人数の演算精度は既存の BigInt の扱いを引き継ぐ。電車・食事・買い物は各自負担と表示する。現行の入力・型・検証・テストは同じ変更で移行する。

## Official links and publication

`road` と `parking` は既存の許可ホスト `tomei.c-nexco.co.jp` と `www.premiumoutlets.co.jp` への HTTPS URL。各オブジェクトの未知キーおよび JSON の重複キーを拒否し、公開前に参加者名・連絡先・予約番号・車両番号が HTML、埋め込みデータ、静的資産に含まれないことを確認する。検証エラーでビルドを終了し、公開済みの正常版を維持する。
