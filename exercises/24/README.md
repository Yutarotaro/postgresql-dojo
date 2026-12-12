# 24 競合時に更新する

customersのid=1をname=Aoi Updated、city=Fukuokaにしてください。joined_onは既存値を保ちます。id=1が存在しない場合はjoined_on=2024-06-01として追加します。単一のINSERT ... ON CONFLICT文を書いてください。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 24`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
