# 15 顧客ごとの最新注文

注文がある顧客のcustomer_idとorder_idをcustomer_id昇順で返してください。全statusが対象です。最新はordered_at降順、同時刻ならidが大きい注文です。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 15`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
