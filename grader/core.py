import json
import os
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import psycopg
from pglast import parse_sql
from pglast.parser import ParseError

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'dojo.json').read_text())
DSN = os.environ.get('DATABASE_URL', 'postgresql://dojo:dojo@localhost:55432/dojo')
VERDICTS = {'--': ('pending', '未提出'), 'AC': ('passed', '正解'), 'WA': ('failed', '不正解'), 'RE': ('failed', 'SQLエラー'), 'TLE': ('failed', '時間切れ')}


class QueryError(ValueError):
    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


def outcome(code):
    return {'verdict': code, 'status': VERDICTS[code][0]}


TABLES = ('customers', 'products', 'orders', 'order_items', 'employees')


def normalize(value):
    if isinstance(value, Decimal):
        return format(value.normalize(), 'f')
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, (tuple, list)):
        return [normalize(item) for item in value]
    if isinstance(value, dict):
        return {key: normalize(item) for key, item in value.items()}
    return value


def curriculum():
    return json.loads((ROOT / 'curriculum.json').read_text())


def parse_answer(source, mode):
    statements = parse_sql(source)
    if not statements:
        return False
    allowed = {'SelectStmt'} if mode == 'query' else {'InsertStmt', 'UpdateStmt', 'DeleteStmt'}
    if len(statements) != 1 or type(statements[0].stmt).__name__ not in allowed:
        raise ValueError('この問題に対応するSQLを1文だけ書いてください。トランザクション操作は採点側で行います。')
    return True


def snapshot(conn):
    return {
        table: normalize(conn.execute(f'SELECT * FROM {table} ORDER BY 1, 2').fetchall())
        for table in TABLES
    }


def evaluate(source, exercise, variant):
    schema = 'dojo_' + uuid4().hex
    with psycopg.connect(DSN, autocommit=True) as conn:
        with conn.transaction(force_rollback=True):
            conn.execute(f'CREATE SCHEMA {schema}')
            conn.execute(f'SET LOCAL search_path TO {schema}, pg_catalog')
            conn.execute("SET LOCAL TIME ZONE 'UTC'")
            conn.execute("SET LOCAL statement_timeout = '3s'")
            conn.execute("SET LOCAL lock_timeout = '1s'")
            conn.execute((ROOT / 'fixtures/schema.sql').read_text())
            conn.execute((ROOT / 'fixtures/base.sql').read_text())
            if variant == 'edge':
                conn.execute((ROOT / 'fixtures/edge.sql').read_text())
            if variant == 'missing':
                conn.execute('DELETE FROM order_items WHERE order_id IN (SELECT id FROM orders WHERE customer_id=1)')
                conn.execute('DELETE FROM orders WHERE customer_id=1')
                conn.execute('DELETE FROM customers WHERE id=1')
            try:
                if exercise['mode'] == 'query':
                    conn.execute('SET LOCAL transaction_read_only = on')
                cursor = conn.execute(source, prepare=True)
                if exercise['mode'] == 'query':
                    return {'columns': [col.name for col in cursor.description], 'rows': normalize(cursor.fetchmany(1001))}
                return snapshot(conn)
            except psycopg.Error as exc:
                raise QueryError(f'{exc.sqlstate}: {exc.diag.message_primary}', 'TLE' if exc.sqlstate == '57014' else 'RE') from exc


def grade(exercise, source):
    result = {**exercise, **outcome('--'), 'message': 'answer.sqlにSQLを書いてください。', 'cases': []}
    try:
        if not parse_answer(source, exercise['mode']):
            return result
        expected = json.loads((ROOT / 'exercises' / exercise['id'] / 'expected.json').read_text())
        result['cases'] = [{'name': name, 'verdict': '--'} for name in expected]
        for case in result['cases']:
            variant = case['name']
            wanted = expected[variant]
            try:
                actual = evaluate(source, exercise, variant)
            except QueryError as exc:
                case.update(verdict=exc.code, message=str(exc))
                result.update(outcome(exc.code), message=str(exc), case=variant)
                return result
            if actual != wanted:
                case['verdict'] = 'WA'
                result.update(outcome('WA'), message=f'{variant}データの結果が一致しません。列名・行順・NULL・重複・更新対象を確認してください。', case=variant, expected=wanted, actual=actual)
                return result
            case['verdict'] = 'AC'
        result.update(outcome('AC'), message='すべてのデータセットで合格しました。')
    except (ParseError, ValueError) as exc:
        result.update(outcome('RE'), message=str(exc))
    return result


def report(results):
    return {
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'branch': os.environ.get('GITHUB_HEAD_REF') or os.environ.get('GITHUB_REF_NAME', 'local'),
        'run_id': os.environ.get('GITHUB_RUN_ID', ''),
        'run_attempt': os.environ.get('GITHUB_RUN_ATTEMPT', ''),
        'commit': os.environ.get('GITHUB_SHA', 'local'),
        'repository': os.environ.get('GITHUB_REPOSITORY', CONFIG['repository']),
        'results': results,
    }
