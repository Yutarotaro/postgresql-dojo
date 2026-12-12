# PostgreSQL Dojo

SQLを一から書き、GitHub Actionsのテストを通して学ぶ24問の演習です。解答ファイルはコメントだけの状態から始まります。

[学習ダッシュボード](https://yutarotaro.github.io/postgresql-dojo/) · [採点結果](https://github.com/Yutarotaro/postgresql-dojo/actions) · [テーブル定義](docs/schema.md)

## 1問目を解く

1. [問題01](exercises/01/README.md)を読みます。
2. [exercises/01/answer.sql](exercises/01/answer.sql)にSQLを1文書きます。
3. ブランチにコミットしてpushします。GitHub上のファイル編集でも解けます。
4. Actionsの`Practice`を開きます。失敗時は`Grade answers`に期待値と実際の結果が出ます。
5. 合格した変更をmainに取り込みます。Pagesの達成状況が更新されます。

他の問題を先に解いても構いません。問題同士は独立しています。

## 採点のルール

| 状態 | 判定 | 通常のActions |
| --- | --- | --- |
| 未着手 | 空白・コメントだけ | スキップ |
| 合格 | 全データセットの結果が一致 | 成功 |
| 要修正 | 構文エラー・結果不一致・時間切れ・ファイル欠落 | 失敗 |

Actionsが緑でも全問合格とは限りません。達成率は合格した問題だけを数えます。

全問合格を確認する場合はActionsの`Run workflow`で`strict`を有効にします。ローカルでは`uv run python -m grader --strict`を実行します。このモードでは未着手も終了コード1になります。

- SELECT問題は列名・列順・行順・値・重複数を比較します。numericは末尾の0を除いた文字列、dateやtimestampはISO形式の文字列に正規化します。
- 通常データと追加データで採点します。追加データには同額・同時刻・NULL・0円が含まれます。
- 更新問題は、全テーブルの変更後の行を比較します。問題24は既存行がないケースも採点します。
- SQLは1文です。`BEGIN`、`COMMIT`、psqlのメタコマンドは書きません。
- 各ケースは専用スキーマとトランザクションで実行し、終了時にロールバックします。
- クエリは3秒でタイムアウトします。SELECTの取得上限は1001行です。
- 問題文に書いた構文は学習の手がかりです。結果が正しければ別の書き方も合格します。
- `expected.json`は公開の期待値です。SQLの模範解答は同梱していません。

## ローカルで解く

Dockerと[uv](https://docs.astral.sh/uv/)を用意します。

```sh
git clone git@github.com:Yutarotaro/postgresql-dojo.git
cd postgresql-dojo
docker compose up -d --wait
uv sync --frozen --dev
uv run python -m grader 01
```

全問を採点し、ダッシュボードを開きます。

```sh
uv run python -m grader
uv run python -m http.server 8000 --directory site
```

ブラウザで`http://localhost:8000`を開きます。単問採点ではレポートもその1問だけになります。全体を表示するには問題番号なしで再実行します。

採点基盤のテストを実行します。

```sh
uv run pytest -q
```

DBは`localhost:55432`、ユーザー・パスワード・DB名はすべて`dojo`です。`DATABASE_URL`で接続先を変更できます。採点専用の使い捨てDBを使ってください。このツールは自分のSQLを練習するためのもので、第三者のSQLを安全に実行するサンドボックスではありません。

終了後は`docker compose stop`でDBを停止できます。

## 学習の順番

| 問題 | 内容 |
| --- | --- |
| 01–05 | SELECT、WHERE、ORDER BY、NULL、DISTINCT |
| 06–07 | GROUP BY、HAVING |
| 08–12 | JOIN、LEFT JOIN、NOT EXISTS、条件付き集計 |
| 13–16 | CTE、順位、最新行、累積集計 |
| 17–20 | generate_series、JSONB、配列、再帰CTE |
| 21–24 | INSERT、UPDATE、DELETE、UPSERT |

この教材はSQLの読み書きが対象です。インデックス設計、EXPLAIN、ロック、トランザクション分離、運用管理は含みません。

## Pagesの更新

mainへのpushで採点し、結果をGitHub Pagesに公開します。不正解があっても、レポートが生成できれば更新します。PRと他のブランチでは採点のみ行い、`practice-report` artifactにHTMLとJSONを保存します。

Pagesは現在のmainの状態を表示します。解答を空に戻すと未着手に戻ります。過去の合格履歴はActionsの実行履歴で確認できます。公開範囲はリポジトリとダッシュボードの両方が公開です。

[GitHub公式のカスタムワークフロー](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)に沿って、Pagesの公開元をGitHub Actionsに設定します。
