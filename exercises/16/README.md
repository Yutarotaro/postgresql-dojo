# 16 売上の累積

paid注文のorder_idとrunning_totalをordered_at昇順、id昇順で返してください。running_totalはその注文までの明細売上の累計です。同時刻の注文も1件ずつ加算します。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 16`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
