# 23 不要な明細を削除

cancelled注文のorder_itemsだけを削除してください。ordersと他の明細は残します。単一のDELETE文を書いてください。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 23`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
