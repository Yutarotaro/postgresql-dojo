import json
import os
import shlex
import subprocess
import time
import tempfile
import webbrowser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from grader.core import ROOT, curriculum
from grader.problems import examples, text_table

PAGES = 'https://yutarotaro.github.io/postgresql-dojo/'
REPO = 'Yutarotaro/postgresql-dojo'


def command(args, capture=False):
    return subprocess.run(args, cwd=ROOT, text=True, capture_output=capture, check=True)


def show_problem(exercise):
    print(f"\n問題 {exercise['id']}  {exercise['title']}\n\n{exercise['task']}")
    print('\n入力: 各テーブルは以下の初期状態です。SQLを1文書いてください。時刻はUTCです。')
    inputs, outputs = examples(exercise)
    for table in inputs:
        print('\n' + text_table(table))
    print('\n出力例: ' + ('変更後のテーブル' if exercise['mode'] == 'statement' else 'この列名・列順・行順で返してください。'))
    for table in outputs:
        print('\n' + text_table(table))
    print('\n追加データでも採点します。例の値を直接返すのではなく、テーブルから結果を求めてください。')
    print(f"解答ファイル: exercises/{exercise['id']}/answer.sql")


def edit(exercise):
    configured = os.environ.get('DOJO_EDITOR') or os.environ.get('VISUAL') or os.environ.get('EDITOR')
    editor = shlex.split(configured) if configured else ['vi']
    command([*editor, str(ROOT / 'exercises' / exercise['id'] / 'answer.sql')])


def submit(exercise):
    branch = command(['git', 'branch', '--show-current'], capture=True).stdout.strip()
    if branch != 'practice/01':
        print('提出はpractice/01ブランチから行います。作業を保存して git switch practice/01 を実行してください。')
        return
    path = f"exercises/{exercise['id']}/answer.sql"
    staged = command(['git', 'diff', '--cached', '--name-only'], capture=True).stdout.splitlines()
    if any(name != path for name in staged):
        print('別のファイルがステージされています。先にその作業を整理してください。')
        return
    diff = command(['git', 'diff', 'HEAD', '--', path], capture=True).stdout
    if diff:
        print(diff)
        prompt = f'{path}をコミットし、origin/practice/01へ提出しますか？ [y/N] '
    else:
        prompt = 'この問題に未コミットの変更はありません。コミット済みのpractice/01をpushしますか？ [y/N] '
    if input(prompt).strip().lower() != 'y':
        print('提出を取り消しました。')
        return
    if diff:
        command(['git', 'add', '--', path])
        command(['git', 'commit', '--only', '-m', f"feat: 問題{exercise['id']}に解答", '--', path])
    sha = command(['git', 'rev-parse', 'HEAD'], capture=True).stdout.strip()
    command(['git', 'push', '--set-upstream', 'origin', 'practice/01'])
    print(f'提出 {sha[:7]}。採点を待っています。Ctrl+Cで待機だけ中断できます。', flush=True)
    try:
        wait_for_submission(sha, exercise['id'])
    except KeyboardInterrupt:
        print('待機を中断しました。提出は取り消されません。wで確認できます。')


def fetch_json(url):
    request = Request(url, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'postgresql-dojo'})
    with urlopen(request, timeout=15) as response:
        return json.load(response)


def wait_for_submission(sha, exercise_id):
    deadline = time.monotonic() + 300
    run = None
    verdict_shown = False
    while time.monotonic() < deadline:
        try:
            data = fetch_json(f'https://api.github.com/repos/{REPO}/actions/workflows/practice.yml/runs?branch=practice%2F01&head_sha={sha}&per_page=5')
            run = next((item for item in data['workflow_runs'] if item['head_sha'] == sha and item['event'] != 'pull_request'), None)
            if run and not verdict_shown:
                jobs = fetch_json(f'https://api.github.com/repos/{REPO}/actions/runs/{run["id"]}/jobs')
                grade_job = next((job for job in jobs['jobs'] if job['name'] == 'grade'), None)
                if grade_job and grade_job['status'] == 'completed':
                    with tempfile.TemporaryDirectory() as directory:
                        download = subprocess.run(
                            ['gh', 'run', 'download', str(run['id']), '--name', 'practice-report', '--dir', directory],
                            cwd=ROOT, capture_output=True, text=True,
                        )
                        if download.returncode == 0:
                            report = json.loads((Path(directory) / 'results.json').read_text())
                            if report['commit'] == sha and report['run_id'] == str(run['id']):
                                result = next(item for item in report['results'] if item['id'] == exercise_id)
                                print(f"採点完了: {result['id']} {result['verdict']} · {result['message']}", flush=True)
                                verdict_shown = True
                    if grade_job['conclusion'] == 'failure' and not verdict_shown:
                        print('採点ジョブに失敗しました。Actionsのログを確認してください。')
                        return
            if run and run['status'] == 'completed':
                break
            if not run:
                print('WJ: Actionsの開始を待っています。', flush=True)
            elif verdict_shown:
                print('採点完了。自動マージ・公開の完了を待っています。', flush=True)
            else:
                print('WJ: 採点結果を待っています。', flush=True)
        except (HTTPError, URLError) as exc:
            print(f'状況取得に失敗しました: {exc}。再試行します。', flush=True)
        time.sleep(10)
    else:
        print('5分経っても完了を確認できませんでした。wで再確認してください。')
        return
    print(f"Actions: {run['conclusion']}")
    for _ in range(30):
        try:
            report = fetch_json(PAGES + 'results.json?run=' + str(run['id']))
            if report.get('run_id') == str(run['id']) and report.get('run_attempt') == str(run['run_attempt']):
                if not verdict_shown:
                    result = next(item for item in report['results'] if item['id'] == exercise_id)
                    print(f"{result['id']} {result['verdict']} · {result['message']}")
                break
        except (HTTPError, URLError):
            pass
        print('採点結果の公開を待っています。', flush=True)
        time.sleep(5)
    else:
        print('Pagesへの反映を確認できませんでした。wで再確認してください。')
        return
    for _ in range(12):
        try:
            merged = fetch_json(PAGES + 'merge.json?run=' + str(run['id']))
            if merged.get('commit') == sha:
                print(merged['message'])
                return
        except (HTTPError, URLError):
            pass
        time.sleep(5)
    print('マージ結果を確認できませんでした。wで再確認してください。')


def show_submission():
    data = fetch_json(f'https://api.github.com/repos/{REPO}/actions/workflows/practice.yml/runs?branch=practice%2F01&per_page=5')
    run = next((run for run in data['workflow_runs'] if run['event'] != 'pull_request'), None)
    if run is None:
        print('提出はまだありません。')
        return
    print(f"提出 {run['head_sha'][:7]}  {run['status']}  {run['conclusion'] or 'WJ'}")
    if run['status'] != 'completed':
        print('WJ: 提出処理中です。採点・自動マージ・公開の状況を確認しています。')
        return
    report = fetch_json(PAGES + 'results.json?run=' + str(run['id']))
    if report.get('run_id') != str(run['id']) or report.get('run_attempt') != str(run['run_attempt']):
        print('この提出の結果はまだ公開されていません。失敗・キャンセルの場合はPagesの案内を確認してください。')
        return
    for result in report['results']:
        print(f"{result['id']} {result['verdict']:4} {result['title']}")
    merged = fetch_json(PAGES + 'merge.json?run=' + str(run['id']))
    if merged.get('commit') == report['commit']:
        print(merged['message'])


def main():
    os.chdir(ROOT)
    exercises = curriculum()
    try:
        while True:
            print('\nPostgreSQL Dojo  問題を選んでください')
            for exercise in exercises:
                print(f"  {exercise['id']}  {exercise['title']}")
            choice = input('\n番号 / a 全問採点 / w 提出状況 / p Pages / q 終了 > ').strip().lower()
            try:
                if choice == 'q':
                    return 0
                if choice == 'a':
                    subprocess.run([str(ROOT / 'dojo'), 'test'], cwd=ROOT, check=False)
                    continue
                if choice == 'w':
                    show_submission()
                    continue
                if choice == 'p':
                    webbrowser.open(PAGES)
                    continue
                exercise = next((item for item in exercises if item['id'] == choice.zfill(2)), None)
                if exercise is None:
                    print('一覧の問題番号を入力してください。')
                    continue
                show_problem(exercise)
                while True:
                    action = input('\ne 編集 / t 採点 / s 提出 / w 提出状況 / p Pages / r 問題を再表示 / b 一覧 > ').strip().lower()
                    if action == 'b':
                        break
                    if action == 'e':
                        edit(exercise)
                    elif action == 't':
                        subprocess.run([str(ROOT / 'dojo'), 'test', exercise['id']], cwd=ROOT, check=False)
                    elif action == 's':
                        submit(exercise)
                    elif action == 'w':
                        show_submission()
                    elif action == 'p':
                        webbrowser.open(PAGES + '#problem-' + exercise['id'])
                    elif action == 'r':
                        show_problem(exercise)
                    else:
                        print('表示されたコマンドを選んでください。')
            except (subprocess.CalledProcessError, OSError, HTTPError, URLError) as exc:
                print(f'操作に失敗しました: {exc}')
                if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
                    print(exc.stderr)
    except (EOFError, KeyboardInterrupt):
        print('\n終了します。解答ファイルは保存された状態で残ります。')
        return 0


if __name__ == '__main__':
    raise SystemExit(main())
