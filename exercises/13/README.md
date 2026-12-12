# 13 顧客ごとの累計購入額

paidの購入額が2000以上のcustomer_idとtotalをcustomer_id昇順で返してください。明細のquantity * unit_priceを合計します。CTEを使って集計と絞り込みを分けてみてください。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 13`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
