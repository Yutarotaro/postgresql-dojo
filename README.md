# PostgreSQL Dojo

SQLを一から書き、GitHub Actionsのテストを通して学ぶ24問の演習です。解答ファイルはコメントだけの状態から始まります。

[学習ダッシュボード](https://yutarotaro.github.io/postgresql-dojo/) · [採点結果](https://github.com/Yutarotaro/postgresql-dojo/actions) · [テーブル定義](docs/schema.md)

## 自分のアカウントで始める

Git、[GitHub CLI](https://cli.github.com/)、[uv](https://docs.astral.sh/uv/) を用意します。ローカル採点には Docker Compose が必要です。Git のユーザー名とメールアドレスを設定してから、保存先の親ディレクトリで実行してください。

```sh
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git --hostname github.com
curl -fsSL https://raw.githubusercontent.com/Yutarotaro/postgresql-dojo/main/scripts/setup.py -o setup-dojo.py && uv run --no-project --python 3.12 setup-dojo.py
```

ログイン済みで Git の認証も設定済みなら、最後の1行だけ実行します。スクリプトは個人アカウントに公開 Fork を作り、Actions と Pages を有効にします。全24問の解答を空欄に戻し、自分の公開先を設定して、Fork の `main` と `practice/01` にまとめて push します。配布元のコミット履歴は残ります。提出した SQL と採点結果は公開されます。

```sh
cd postgresql-dojo
./dojo
```

初回の採点が終わると、スクリプトが表示した URL で進捗を確認できます。同名のフォルダや学習中の Fork がある場合は初期化を中止します。既にセットアップした Fork を別の端末で使う場合は、次のように取得してください。

```sh
git clone --branch practice/01 https://github.com/自分のユーザー名/postgresql-dojo.git
```

## 解いてpushする

`practice/01` に提出すると Actions が採点し、Pages を更新します。変更した解答がすべて AC なら自動で main に取り込みます。

毎回は`./dojo`だけで始められます。

```sh
./dojo
```

1. 問題番号を選びます。問題文と入力テーブル・出力例が表示されます。
2. `e`でエディタを開き、SQLを書いて保存します。
3. `t`でローカル採点します。DB起動と依存関係の準備も自動です。
4. `s`で提出します。差分を確認して`y`を入力すると、選んだ問題の解答をコミットして`practice/01`へpushします。
5. メニューは採点ジョブ完了時に判定を表示し、続けてPages公開と自動マージ結果を待ちます。Ctrl+Cで待機だけ中断できます。`w`で後から再確認できます。

エディタは`DOJO_EDITOR`、`VISUAL`、`EDITOR`の順に参照します。未設定なら`vi`を使います。`i`で入力し、`Esc`、`:wq`、Enterで保存してメニューに戻ります。VS Codeを使う場合は`DOJO_EDITOR='code --wait' ./dojo`で指定できます。

不正解のまま提出しても構いません。WA・RE・TLEならmainへマージせず、Pagesに不合格の理由を表示します。修正して再び`s`で提出してください。

通常のGit操作で提出することもできます。

```sh
./dojo test 1
git add exercises/01/answer.sql
git commit -m "feat: 問題01に解答"
git push origin practice/01
```

Pagesは最新のActions実行を90秒ごとに確認します。「最新状況を確認」で手動確認もできます。提出処理中は`WJ`と表示し、下の結果が前回のものだと明示します。新しい結果が公開されると自動で読み直します。GitHub APIの通信失敗・利用制限時は最新状態を断定せず、表示中のコミットと実行ログを案内します。

他の問題を先に解いても構いません。問題同士は独立しています。1回のpushで全問題を再採点し、現在の解答の状態を表示します。過去のACを永続保存する方式ではありません。

## 採点のルール

| 判定 | 意味 | 通常のActions |
| --- | --- | --- |
| -- | 未提出。空白・コメントのみ | スキップ |
| AC | 全ケースで正解 | 成功 |
| WA | 期待値と不一致 | 失敗 |
| RE | SQL構文・実行エラー、ファイル欠落 | 失敗 |
| TLE | 実行時間制限を超過 | 失敗 |
| WJ | 採点・公開処理中。提出全体の状態 | 実行中 |

各問題の「詳細を見る」にケース別の結果を表示します。WAでは期待値と実際の結果、REとTLEではエラーメッセージを確認できます。最初の失敗でその問題の採点を止め、残りのケースは`--`として表示します。

Actionsが緑でも全問合格とは限りません。達成率は合格した問題だけを数えます。

全問合格を確認する場合はActionsの`Run workflow`でブランチに`practice/01`を選び、`strict`を有効にします。ローカルでは`uv run python -m grader --strict`を実行します。このモードでは未着手も終了コード1になります。

- SELECT問題は列名・列順・行順・値・重複数を比較します。numericは末尾の0を除いた文字列、dateやtimestampはISO形式の文字列に正規化します。
- 通常データと追加データで採点します。追加データには同額・同時刻・NULL・0円が含まれます。
- 更新問題は、全テーブルの変更後の行を比較します。問題24は既存行がないケースも採点します。
- SQLは1文です。`BEGIN`、`COMMIT`、psqlのメタコマンドは書きません。
- 各ケースは専用スキーマとトランザクションで実行し、終了時にロールバックします。
- クエリは3秒でタイムアウトします。SELECTの取得上限は1001行です。
- 問題文に書いた構文は学習の手がかりです。結果が正しければ別の書き方も合格します。
- `expected.json`は公開の期待値です。SQLの模範解答は同梱していません。

## ローカルで解く

```sh
./dojo test 1         # 1問だけ採点。01でも指定可能
./dojo test           # 全問を採点
./dojo test --strict  # 未提出も失敗にする
./dojo preview       # http://localhost:8000 で結果を表示
```

`./dojo test`は毎回DBの起動状態を確認します。採点結果は`site/`に保存します。`preview`は最後に採点した結果を表示します。単問採点の後はその1問だけの表示です。全体を見るには`./dojo test`を実行します。

採点基盤を変更した場合は次も実行します。

```sh
uv run pytest -q
node --test tests/*.test.cjs
```

DBは`localhost:55432`、ユーザー・パスワード・DB名はすべて`dojo`です。`DATABASE_URL`を設定すると、そのDBを使い、Dockerの起動は省略します。採点専用の使い捨てDBを使ってください。このツールは自分のSQLを練習するためのもので、第三者のSQLを安全に実行するサンドボックスではありません。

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

## 自動マージの条件

Actionsが成功し、mainとの差分が`exercises/番号/answer.sql`だけで、変更した問題がすべてACの場合に取り込みます。未提出に戻す変更、教材・採点基盤・期待値・workflowの変更は自動マージしません。

mainの先端を、採点済みのコミットへfast-forwardで進めます。force pushや新しいマージコミットは作りません。新しい提出が届いている場合は古い提出を取り込みません。mainとpractice/01が分岐している場合も止め、Pagesに取り込みが必要なことを表示します。

## Pagesの更新

`practice/01`へのpushで採点結果をGitHub Pagesに公開します。不正解があっても、レポートが生成できれば更新します。PRと他のブランチでは採点のみ行い、`practice-report` artifactにHTMLとJSONを保存します。

画面には問題文・入力テーブル・出力例・判定詳細・学習ブランチ・採点コミット・最新提出・自動マージの状態を表示します。問題はPages内で開くため、GitHubへ移動する必要はありません。過去の実行はActionsの履歴で確認できます。リポジトリとダッシュボードは公開です。

教材の更新を取り込む場合は、作業をコミットした後、`practice/01`で`git fetch origin`、`git merge origin/main`を実行します。自分の解答との競合があれば解消してからpushします。

- [Pagesの公式カスタムワークフロー](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [GitHub公式の実行状況API](https://docs.github.com/en/rest/actions/workflow-runs)
