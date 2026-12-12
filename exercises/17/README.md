# 17 日付の欠損を埋める

UTCの2024-01-01から2024-01-05までのdayとorder_countをday昇順で返してください。dayはdate型、paidのみ数え、注文のない日も0で出してください。generate_seriesを調べてみてください。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 17`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
