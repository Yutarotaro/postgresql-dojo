"""新しい個人用 Fork を作成し、初回の採点を開始する。"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

SOURCE = 'Yutarotaro/postgresql-dojo'
NAME = 'postgresql-dojo'


def run(*args):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE).stdout.strip()


def api(path, method='GET', **body):
    args = ['gh', 'api', '--hostname', 'github.com', '--method', method, path]
    if body:
        args.extend(['--input', '-'])
    result = subprocess.run(args, input=json.dumps(body), text=True, capture_output=True)
    if result.returncode:
        if method == 'GET' and 'HTTP 404' in result.stderr:
            return None
        sys.exit(f'{method} {path}: {result.stderr.strip()}')
    if result.stdout.strip():
        return json.loads(result.stdout)


def setup():
    if os.path.lexists(NAME):
        sys.exit(f'{NAME} が既にあります。別のディレクトリで実行してください。')
    run('git', 'var', 'GIT_AUTHOR_IDENT')
    run('git', 'var', 'GIT_COMMITTER_IDENT')
    user = api('user')
    repo = f"{user['login']}/{NAME}"
    if repo.lower() == SOURCE.lower():
        sys.exit('配布元のアカウントでは実行できません。')
    path = 'repos/' + repo
    fork = api(path)
    if not fork:
        print(f'{repo} を公開 Fork として作成します。', flush=True)
        created = api(f'repos/{SOURCE}/forks', 'POST', default_branch_only=True)
        if created['full_name'] != repo:
            sys.exit(f"既存の Fork を確認してください。{created['html_url']}")
        for _ in range(30):
            time.sleep(2)
            fork = api(path)
            if fork and api(path + '/branches/main'):
                break
        else:
            sys.exit('Fork の準備が終わっていません。少し待って再実行してください。')

    if fork.get('parent', {}).get('full_name') != SOURCE or fork['owner']['id'] != user['id']:
        sys.exit('同名のリポジトリが別にあります。初期化を中止しました。')
    sha = api(f'repos/{SOURCE}/branches/main')['commit']['sha']
    branches = api(path + '/branches')
    if len(branches) != 1 or branches[0]['name'] != 'main' or branches[0]['commit']['sha'] != sha:
        sys.exit('初期状態の Fork ではありません。既存のブランチと解答を保護するため停止しました。')

    api(path + '/actions/permissions', 'PUT', enabled=True)
    workflow = path + '/actions/workflows/practice.yml'
    for _ in range(15):
        info = api(workflow)
        if info:
            if info['state'] != 'active':
                api(workflow + '/enable', 'PUT')
            break
        time.sleep(2)
    else:
        sys.exit(f'https://github.com/{repo}/actions で Practice を有効にして再実行してください。')
    pages = api(path + '/pages')
    if not pages:
        pages = api(path + '/pages', 'POST', build_type='workflow')
    if pages['build_type'] != 'workflow':
        sys.exit('既存の Pages 設定を確認してください。公開元は GitHub Actions を選びます。')
    url = pages['html_url'].rstrip('/') + '/'

    run('git', 'clone', '--branch', 'main', f'https://github.com/{repo}.git', NAME)
    os.chdir(NAME)
    if run('git', 'rev-parse', 'HEAD') != sha or run('git', 'status', '--porcelain'):
        sys.exit('clone 中に変更がありました。初期化を中止しました。')
    run('git', 'switch', '-c', 'practice/01')
    for exercise in json.loads(Path('curriculum.json').read_text()):
        answer = Path('exercises') / exercise['id'] / 'answer.sql'
        answer.write_text('-- このファイルにSQLを一から書いてください。\n')
    config = {'repository': repo, 'pages': url}
    Path('dojo.json').write_text(json.dumps(config, indent=2) + '\n')
    readme = Path('README.md')
    readme.write_text(readme.read_text().replace('https://yutarotaro.github.io/postgresql-dojo/', url)
                      .replace(f'https://github.com/{SOURCE}/actions', f'https://github.com/{repo}/actions'))
    run('git', 'add', 'dojo.json', 'README.md', 'exercises/*/answer.sql')
    run('git', 'commit', '-m', 'chore: 個人用の演習と公開先を初期化')
    run('git', 'switch', 'main')
    run('git', 'merge', '--ff-only', 'practice/01')
    run('git', 'switch', 'practice/01')
    run('git', 'push', '--atomic', 'origin', 'HEAD:main', 'HEAD:practice/01')
    run('git', 'branch', '--set-upstream-to=origin/practice/01')
    print(f'初回の採点を開始しました。公開まで少し時間がかかります。\n{url}\n\ncd {NAME}\n./dojo')


if __name__ == '__main__':
    try:
        setup()
    except FileNotFoundError as exc:
        sys.exit(f'{exc.filename} が見つかりません。')
    except subprocess.CalledProcessError as exc:
        sys.exit(f'失敗したコマンド: {" ".join(exc.cmd)}')
