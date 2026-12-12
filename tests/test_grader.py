import json
import subprocess
import sys
from pathlib import Path

import psycopg
import pytest

from grader import core
from grader.dashboard import render


@pytest.fixture
def exercise(tmp_path, monkeypatch):
    original_root = core.ROOT
    (tmp_path / 'fixtures').symlink_to(original_root / 'fixtures', target_is_directory=True)
    folder = tmp_path / 'exercises' / 'test'
    folder.mkdir(parents=True)
    (folder / 'expected.json').write_text(json.dumps({
        'base': {'columns': ['value'], 'rows': [[2], [2], [3]]},
        'edge': {'columns': ['value'], 'rows': [[2], [2], [3]]},
    }))
    monkeypatch.setattr(core, 'ROOT', tmp_path)
    return {'id': 'test', 'mode': 'query', 'title': 'test', 'chapter': 'test', 'task': 'test'}


def test_empty_is_pending(exercise):
    assert core.grade(exercise, '-- TODO\n/* blank */')['status'] == 'pending'


def test_correct_result_passes(exercise):
    assert core.grade(exercise, 'SELECT * FROM (VALUES (2),(2),(3)) t(value)')['status'] == 'passed'


@pytest.mark.parametrize('source', [
    'SELECT * FROM (VALUES (2),(3)) t(value)',
    'SELECT * FROM (VALUES (3),(2),(2)) t(value)',
    'SELECT * FROM (VALUES (2),(2),(3)) t(wrong_name)',
    'SELECT NULL AS value',
    'SELECT 99 AS value',
    'SELECT missing FROM customers',
    'SELEC 1',
    'SELECT 1; SELECT 2',
    'COMMIT',
    'DELETE FROM customers',
    "WITH removed AS (DELETE FROM order_items RETURNING *) SELECT 2 AS value FROM removed",
])
def test_wrong_results_and_unsafe_statements_fail(exercise, source):
    assert core.grade(exercise, source)['status'] == 'failed'


def test_timeout_is_reported(exercise):
    result = core.grade(exercise, 'SELECT pg_sleep(5)')
    assert result['verdict'] == 'TLE'
    assert result['cases'][0]['verdict'] == 'TLE'
    assert '57014' in result['message']


def test_mutation_is_isolated():
    exercise = {'mode': 'statement'}
    updated = core.evaluate("UPDATE customers SET name='changed' WHERE id=1", exercise, 'base')
    untouched = core.evaluate('UPDATE customers SET name=name WHERE id=1', exercise, 'base')
    assert updated['customers'][0][1] == 'changed'
    assert untouched['customers'][0][1] == 'Aoi'
    with psycopg.connect(core.DSN) as conn:
        assert conn.execute("SELECT count(*) FROM pg_namespace WHERE nspname LIKE 'dojo_%'").fetchone()[0] == 0


def test_update_rejects_unrelated_changes(tmp_path, monkeypatch):
    exercise = {'id': 'mutation', 'mode': 'statement', 'title': 'test', 'chapter': 'test', 'task': 'test'}
    wanted = core.evaluate("UPDATE customers SET city='Test' WHERE id=2", exercise, 'base')
    assert wanted['customers'][1][2] == 'Test'
    folder = tmp_path / 'exercises' / 'mutation'
    folder.mkdir(parents=True)
    (folder / 'expected.json').write_text(json.dumps({'base': wanted}))
    (tmp_path / 'fixtures').symlink_to(core.ROOT / 'fixtures', target_is_directory=True)
    monkeypatch.setattr(core, 'ROOT', tmp_path)
    assert core.grade(exercise, "UPDATE customers SET city='Test'")['status'] == 'failed'


def test_fixture_expectations_are_independently_anchored():
    def expected(number, variant='base'):
        return json.loads((core.ROOT / 'exercises' / number / 'expected.json').read_text())[variant]

    assert expected('06')['rows'] == [['home', 2, '2100'], ['media', 2, '1000'], ['stationery', 2, '350']]
    assert expected('10')['rows'] == [[101, '1200'], [102, '1200'], [104, '2400'], [106, '1650'], [107, '400']]
    assert expected('16')['rows'][-1] == [107, '6850']
    assert expected('15', 'edge')['rows'][2] == [3, 110]
    assert expected('17', 'edge')['rows'] == [['2024-01-01', 1], ['2024-01-02', 2], ['2024-01-03', 0], ['2024-01-04', 0], ['2024-01-05', 0]]
    assert expected('24', 'missing')['customers'][0] == [1, 'Aoi Updated', 'Fukuoka', '2024-06-01']


def test_dashboard_escapes_content_and_counts_states():
    base = {**core.curriculum()[0], 'title': '<script>alert(1)</script>', 'chapter': 'test', 'task': '<b>task</b>', 'message': '<img src=x>'}
    data = core.report([{**base, **core.outcome(code), 'cases': []} for code in ('--', 'AC', 'WA')])
    html = render(data)
    assert '<script>alert(1)</script>' not in html
    assert '&lt;script&gt;' in html
    assert 'value="1"' in html
    assert '33<small' in html
    assert all(label in html for label in ('未提出', 'AC', 'WA'))


def test_cli_unknown_id_fails_without_report(tmp_path):
    result = subprocess.run([sys.executable, '-m', 'grader', 'missing', '--output', str(tmp_path)], capture_output=True, text=True)
    assert result.returncode == 2
    assert not (tmp_path / 'index.html').exists()


def test_cli_strict_writes_report_before_failing(tmp_path, monkeypatch):
    from grader import __main__ as cli

    exercise = core.curriculum()[0]
    folder = tmp_path / 'exercises' / '01'
    folder.mkdir(parents=True)
    (folder / 'answer.sql').write_text('-- blank')
    monkeypatch.setattr(cli, 'ROOT', tmp_path)
    monkeypatch.setattr(cli, 'curriculum', lambda: [exercise])
    monkeypatch.setattr(sys, 'argv', ['grader', '--strict'])
    assert cli.main() == 1
    assert (tmp_path / 'site' / 'index.html').exists()
    data = json.loads((tmp_path / 'site' / 'results.json').read_text())
    assert data['results'][0]['status'] == 'pending'
    monkeypatch.setattr(sys, 'argv', ['grader', '1'])
    assert cli.main() == 0
    (folder / 'answer.sql').write_text('SELEC 1')
    assert cli.main() == 1
    data = json.loads((tmp_path / 'site' / 'results.json').read_text())
    assert data['results'][0]['status'] == 'failed'


def test_verdicts_and_case_progress(exercise):
    correct = core.grade(exercise, 'SELECT * FROM (VALUES (2),(2),(3)) t(value)')
    assert correct['verdict'] == 'AC'
    assert [case['verdict'] for case in correct['cases']] == ['AC', 'AC']
    wrong = core.grade(exercise, 'SELECT 1 AS value')
    assert wrong['verdict'] == 'WA'
    assert [case['verdict'] for case in wrong['cases']] == ['WA', '--']
    assert core.grade(exercise, 'SELEC 1')['verdict'] == 'RE'
    assert core.grade(exercise, 'SELECT nope FROM customers')['verdict'] == 'RE'
    assert core.grade(exercise, '-- blank')['verdict'] == '--'


def test_dashboard_shows_failure_detail_and_submission_identity():
    item = {**core.curriculum()[0], **core.outcome('WA'), 'message': '<unsafe>', 'cases': [{'name': 'base', 'verdict': 'WA'}], 'expected': {'rows': [[2]]}, 'actual': {'rows': [[1]]}}
    data = core.report([item])
    data.update(branch='practice', run_id='123', run_attempt='2', commit='abcdefg')
    html = render(data)
    assert '期待値' in html and '実際の結果' in html
    assert 'WA · 不正解' in html
    assert 'ケース 0/1 AC' in html
    assert 'practice · commit abcdefg' in html
    assert '&lt;unsafe&gt;' in html
    assert '"run_id": "123"' in html


def test_input_examples_match_real_database():
    from grader.problems import examples

    preview = json.loads((core.ROOT / 'fixtures/preview.json').read_text())
    actual = core.evaluate('UPDATE customers SET name=name', {'mode': 'statement'}, 'base')
    assert {name: table['rows'] for name, table in preview.items()} == actual
    for exercise in core.curriculum():
        inputs, outputs = examples(exercise)
        assert inputs and outputs
        for table in inputs + outputs:
            assert all(len(row) == len(table['columns']) for row in table['rows'])


def test_interactive_problem_selection_shows_input_and_output():
    result = subprocess.run([sys.executable, '-m', 'grader.interactive'], input='1\nb\nq\n', capture_output=True, text=True)
    assert result.returncode == 0
    assert '入力:' in result.stdout and '出力例:' in result.stdout
    assert 'customers' in result.stdout and 'Aoi' in result.stdout
    assert 'exercises/01/answer.sql' in result.stdout
    assert 'e 編集 / t 採点 / s 提出' in result.stdout
