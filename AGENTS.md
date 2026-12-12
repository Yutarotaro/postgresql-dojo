# このリポジトリでの作業

ユーザーがSQLを一から書いて学ぶ演習です。

- 明示的に解答を求められない限り、`exercises/*/answer.sql`を埋めない。
- 問題や採点基盤を修正するときは、既存のユーザー解答を保持する。
- 問題定義は`curriculum.json`にまとめる。問題文、期待値、ダッシュボードの整合性を確認する。
- `expected.json`は公開のテストデータ。模範SQLは追加しない。
- Pythonは`uv`を使う。検証は`docker compose up -d --wait`後に`uv run pytest -q`を実行する。
- 未着手のスキップを合格として数えない。Pagesはmainの現在の解答の状態を表す。
