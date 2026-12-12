# テーブル定義

各問題は同じ小さな通販データを使います。時刻の基準はUTCです。日付の境界を扱うときもUTCで考えてください。

| テーブル | 列 |
| --- | --- |
| customers | id integer PK、name text NOT NULL、city text NULL可、joined_on date NOT NULL |
| products | id integer PK、name text、category text、price numeric(10,2)、tags text[]、attributes jsonb。すべてNOT NULL |
| orders | id integer PK、customer_id integer FK、ordered_at timestamptz、status text。すべてNOT NULL |
| order_items | order_id integer FK、product_id integer FK、quantity integer、unit_price numeric(10,2)。すべてNOT NULL。PKはorder_idとproduct_idの組 |
| employees | id integer PK、name text NOT NULL、manager_id integer NULL可。manager_idはemployees.idへのFK |

orders.statusは`paid`、`pending`、`cancelled`のいずれかです。売上を問う問題では`paid`だけを数えます。

注文金額は`order_items.quantity * order_items.unit_price`から求めます。`products.price`は現在の商品価格です。注文時点の価格とは異なる場合があります。

`products.tags`はタグの配列です。`attributes`はcolorやweightなどを持つJSONBです。キーがない場合やJSONのnullもあります。

[DDL](../fixtures/schema.sql)と[通常データ](../fixtures/base.sql)、[追加データ](../fixtures/edge.sql)は自由に読めます。各テストケースは初期化されます。前の問題で追加・更新・削除した行は、次の問題へ引き継がれません。

## psqlでデータを調べる

採点とは別のセッションで、publicスキーマにデータを入れて調べられます。リポジトリのルートで実行します。

```sh
docker compose exec -T db psql -U dojo -d dojo < fixtures/schema.sql
docker compose exec -T db psql -U dojo -d dojo < fixtures/base.sql
docker compose exec db psql -U dojo -d dojo
```

上の初期投入は一度だけ実行します。二度目はテーブルや主キーの重複エラーになります。ここで作ったpublicのテーブルは採点では参照しません。採点は専用の独立スキーマを使います。

## 参照資料

- [PostgreSQL 17のSQL入門](https://www.postgresql.org/docs/17/tutorial-sql.html)
- [SELECT](https://www.postgresql.org/docs/17/sql-select.html)
- [ウィンドウ関数](https://www.postgresql.org/docs/17/tutorial-window.html)
- [JSONの関数と演算子](https://www.postgresql.org/docs/17/functions-json.html)
- [INSERTとON CONFLICT](https://www.postgresql.org/docs/17/sql-insert.html)
