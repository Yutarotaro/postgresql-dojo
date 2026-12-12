import json
from pathlib import Path

import pytest

from scripts import setup


def test_fork_setup(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv('GIT_CONFIG_GLOBAL', '/dev/null')
    monkeypatch.setenv('GIT_CONFIG_NOSYSTEM', '1')
    monkeypatch.setenv('GIT_ALLOW_PROTOCOL', 'file')
    monkeypatch.setenv('GIT_AUTHOR_NAME', 'Learner')
    monkeypatch.setenv('GIT_COMMITTER_NAME', 'Learner')
    monkeypatch.setenv('GIT_AUTHOR_EMAIL', 'learner@example.org')
    monkeypatch.setenv('GIT_COMMITTER_EMAIL', 'learner@example.org')
    run = setup.run
    run('git', 'init', '-b', 'main', 'source')
    source = tmp_path / 'source'
    (source / 'README.md').write_text('Dojo')
    (source / 'curriculum.json').write_text('[{"id":"01"}]')
    answer = Path('exercises/01/answer.sql')
    (source / answer).parent.mkdir(parents=True)
    (source / answer).write_text('SELECT 1')
    run('git', '-C', 'source', 'add', '.')
    run('git', '-C', 'source', 'commit', '-m', 'initial')
    sha = run('git', '-C', 'source', 'rev-parse', 'HEAD')
    repo = 'learner/postgresql-dojo'
    remote = tmp_path / 'fork.git'
    monkeypatch.setenv('GIT_CONFIG_COUNT', '1')
    monkeypatch.setenv('GIT_CONFIG_KEY_0', f'url.{remote}.insteadOf')
    monkeypatch.setenv('GIT_CONFIG_VALUE_0', f'https://github.com/{repo}.git')
    user = {'login': 'learner', 'id': 123}
    pages = 'https://learner.github.io/postgresql-dojo/'
    branch = {'name': 'main', 'commit': {'sha': sha}}
    writes = []

    def api(path, method='GET', **body):
        if method != 'GET':
            writes.append((method, path, body))
        if path == 'user':
            return user
        if path == f'repos/{setup.SOURCE}/forks':
            run('git', 'clone', '--bare', str(source), str(remote))
            return {'full_name': repo}
        if path == f'repos/{setup.SOURCE}/branches/main':
            return branch
        assert path.startswith(f'repos/{repo}')
        if path == f'repos/{repo}':
            if remote.exists():
                return {'owner': user, 'parent': {'full_name': setup.SOURCE}}
        elif path.endswith('/branches/main'):
            return branch
        elif path.endswith('/practice.yml'):
            return {'state': 'disabled_fork'}
        elif path.endswith('/branches'):
            return [{'name': name, 'commit': {'sha': sha}} for name in
                    run('git', '-C', str(remote), 'branch', '--format=%(refname:short)').splitlines()]
        elif path.endswith('/pages') and method == 'POST':
            return {'html_url': pages, **body}

    monkeypatch.setattr(setup, 'api', api)
    monkeypatch.setattr(setup.time, 'sleep', lambda seconds: None)
    setup.setup()
    assert run('git', 'branch', '--show-current') == 'practice/01'
    assert run('git', 'rev-parse', '--abbrev-ref', '@{u}') == 'origin/practice/01'
    assert run('git', 'rev-parse', 'origin/main') == run('git', 'rev-parse', 'HEAD')
    assert answer.read_text().startswith('--')
    assert (source / answer).read_text() == 'SELECT 1'
    assert json.loads(Path('dojo.json').read_text()) == {'repository': repo, 'pages': pages}
    assert ('PUT', f'repos/{repo}/actions/permissions', {'enabled': True}) in writes
    assert ('PUT', f'repos/{repo}/actions/workflows/practice.yml/enable', {}) in writes
    assert ('POST', f'repos/{repo}/pages', {'build_type': 'workflow'}) in writes
    writes.clear()
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit, match='既にあります'):
        setup.setup()
    monkeypatch.chdir(source)
    with pytest.raises(SystemExit, match='初期状態'):
        setup.setup()
    assert not writes
