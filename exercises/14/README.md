# 14 カテゴリ内ランキング

productsのid、category、price、price_rankをcategory昇順、price降順、id昇順で返してください。順位はカテゴリ内で価格が高い順、同額同順位、次の順位を飛ばさない方式です。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 14`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
