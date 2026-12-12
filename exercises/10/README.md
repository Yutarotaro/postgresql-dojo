# 10 明細から売上を計算

paidの各注文のorder_idとtotalをorder_id昇順で返してください。金額はquantity * unit_priceの合計です。products.priceではありません。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 10`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
