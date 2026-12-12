# 20 再帰で組織をたどる

employeesのid、name、depthをid昇順で返してください。manager_idがNULLの社員のdepthは0、その部下は1です。再帰CTEで任意の深さに対応してください。

## 解き方

1. [テーブル定義](../../docs/schema.md)を確認します。
2. `answer.sql`にSQLを1文書きます。
3. `uv run python -m grader 20`で採点します。

各問題は独立しています。データは毎回初期状態に戻ります。
