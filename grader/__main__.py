import argparse
import json
import os
from pathlib import Path

from grader.core import ROOT, curriculum, grade, report
from grader.dashboard import render


def main():
    parser = argparse.ArgumentParser(description='PostgreSQL演習を採点します。')
    parser.add_argument('exercise', nargs='?', help='問題ID。省略すると全問採点します。')
    parser.add_argument('--strict', action='store_true', help='未着手も失敗として終了します。')
    parser.add_argument('--output', type=Path, default=ROOT / 'site')
    args = parser.parse_args()
    exercises = curriculum()
    if args.exercise:
        exercises = [item for item in exercises if item['id'] == args.exercise]
        if not exercises:
            parser.error(f'問題 {args.exercise} はありません。')
    results = []
    for exercise in exercises:
        path = ROOT / 'exercises' / exercise['id'] / 'answer.sql'
        if path.exists():
            result = grade(exercise, path.read_text())
        else:
            result = {**exercise, 'status': 'failed', 'message': 'answer.sqlがありません。'}
        results.append(result)
        print(f"{result['id']} {result['status']:7} {result['title']} — {result['message']}")
        if result['status'] == 'failed' and 'expected' in result:
            print(json.dumps({'expected': result['expected'], 'actual': result['actual']}, ensure_ascii=False, indent=2))
    data = report(results)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'results.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    (args.output / 'index.html').write_text(render(data))
    summary = ['# PostgreSQL Dojo', '', '| 問題 | 結果 |', '| --- | --- |']
    summary.extend(f"| {r['id']} {r['title']} | {r['status']} |" for r in results)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as stream:
            stream.write('\n'.join(summary) + '\n')
    failed = any(r['status'] == 'failed' or (args.strict and r['status'] == 'pending') for r in results)
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
