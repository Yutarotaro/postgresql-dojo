# 12 条件ごとの件数

全顧客のcustomer_id、paid_count、other_countをcustomer_id昇順で返してください。other_countはpendingとcancelledの件数です。注文なしは両方0です。FILTER句を調べてみてください。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 12`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
