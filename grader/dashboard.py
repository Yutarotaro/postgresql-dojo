import json
from collections import Counter
from html import escape
from string import Template

from grader.core import ROOT, VERDICTS
from grader.problems import cell, examples


def html_table(table):
    headings = ''.join('<th scope="col">' + escape(name) + ('<small>' + escape(table['types'][index]) + '</small>' if 'types' in table else '') + '</th>' for index, name in enumerate(table['columns']))
    rows = ''.join('<tr>' + ''.join('<td>' + escape(cell(value)) + '</td>' for value in row) + '</tr>' for row in table['rows'])
    return f'<div class="table-wrap"><table><caption>{escape(table["name"])}</caption><thead><tr>{headings}</tr></thead><tbody>{rows}</tbody></table></div>'


def result_detail(item):
    cases = ''.join(f"<li><span>{escape(case['name'])}</span><strong>{escape(case['verdict'])}</strong></li>" for case in item['cases'])
    detail = f'<p>{escape(item["message"])}</p>'
    if cases:
        detail += f'<ul class="cases">{cases}</ul>'
    if 'expected' in item:
        for key, title in [('expected', '期待値'), ('actual', '実際の結果')]:
            value = item[key]
            detail += '<h4>' + title + '</h4>'
            if 'columns' in value and 'rows' in value:
                detail += html_table({'name': title, **value})
            else:
                detail += '<pre>' + escape(json.dumps(value, ensure_ascii=False, indent=2)) + '</pre>'
    return detail


def render(data):
    results = data['results']
    counts = Counter(item['status'] for item in results)
    total = len(results)
    percentage = round(counts['passed'] * 100 / total) if total else 0
    repository = 'https://github.com/' + data['repository']
    sections = []
    dialogs = []
    for chapter in dict.fromkeys(item['chapter'] for item in results):
        exercises = [item for item in results if item['chapter'] == chapter]
        passed = sum(item['status'] == 'passed' for item in exercises)
        cards = []
        for item in exercises:
            code = item['verdict']
            label = VERDICTS[code][1]
            passed_cases = sum(case['verdict'] == 'AC' for case in item['cases'])
            summary = f"ケース {passed_cases}/{len(item['cases'])} AC" if item['cases'] else '未実行'
            badge = f'<span class="badge {item["status"]}">{code} · {label}</span>'
            cards.append(f'''<article class="exercise" data-status="{item['status']}" data-verdict="{code}">
<div class="exercise-top"><span class="number">{item['id']}</span>{badge}</div>
<h3><a href="#problem-{item['id']}">{escape(item['title'])}</a></h3>
<p class="excerpt">{escape(item['task'])}</p>
<div class="card-bottom"><span>{summary}</span><a href="#problem-{item['id']}">問題・結果を見る →</a></div>
</article>''')
            inputs, outputs = examples(item)
            input_html = ''.join(html_table(table) for table in inputs)
            output_html = ''.join(html_table(table) for table in outputs)
            output_rule = '変更後のテーブルが次の状態になります。他の行・テーブルは変更しません。' if item['mode'] == 'statement' else '指定の列名・列順・行順で結果を返してください。'
            dialogs.append(f'''<dialog id="problem-{item['id']}" aria-labelledby="title-{item['id']}">
<div class="dialog-head"><span class="eyebrow">PROBLEM {item['id']} / {escape(chapter)}</span><form method="dialog"><button aria-label="問題を閉じる">閉じる ×</button></form></div>
<div class="problem-title"><h2 id="title-{item['id']}">{escape(item['title'])}</h2>{badge}</div>
<nav class="problem-nav" aria-label="問題内の案内"><a href="#statement-{item['id']}">問題文</a><a href="#input-{item['id']}">入力例</a><a href="#output-{item['id']}">出力例</a><a href="#result-{item['id']}">判定詳細</a></nav>
<section id="statement-{item['id']}"><h3>問題文</h3><p class="task">{escape(item['task'])}</p>
<p class="rules">PostgreSQL 17 · SQLは1文 · 制限時間3秒 · UTC<br>各問題のデータは独立しています。サンプル以外のデータでも採点します。</p></section>
<section id="input-{item['id']}"><h3>入力例 1 <small>初期テーブル</small></h3><p>入力は標準入力ではなく、あらかじめ用意された次のテーブルです。NULLは値がないことを表します。</p>{input_html}</section>
<section id="output-{item['id']}"><h3>出力例 1 <small>この入力に対する正解</small></h3><p>{output_rule}</p>{output_html}</section>
<section class="judge-detail" id="result-{item['id']}"><h3>現在の判定 {badge}</h3>{result_detail(item)}</section>
<section class="solve"><h3>ターミナルで解く</h3><p><code>./dojo</code>を起動し、問題番号 <strong>{item['id']}</strong> を選びます。</p><pre>exercises/{item['id']}/answer.sql\n./dojo test {int(item['id'])}</pre><p>編集 → 採点 → 提出。ACした解答はmainへ自動マージされます。</p></section>
</dialog>''')
        sections.append(f'''<section class="chapter"><div class="chapter-heading"><h2>{escape(chapter)}</h2><span>{passed} / {len(exercises)} AC</span></div><div class="grid">{''.join(cards)}</div></section>''')
    next_item = next((item for item in results if item['status'] != 'passed'), None)
    next_action = f'<a class="next" href="#problem-{next_item["id"]}">次の問題 {next_item["id"]}　{escape(next_item["title"])} →</a>' if next_item else '<p class="next">全問ACしました。</p>'
    metadata = {key: data[key] for key in ('repository', 'branch', 'commit', 'run_id', 'run_attempt')}
    return Template((ROOT / 'grader/template.html').read_text()).substitute(
        repository=escape(repository), percentage=percentage, passed=counts['passed'], total=total,
        pending=counts['pending'], failed=counts['failed'], sections=''.join(sections), dialogs=''.join(dialogs),
        next_action=next_action, updated=escape(data['generated_at']), commit=escape(data['commit'][:7]),
        branch=escape(data['branch']), metadata=json.dumps(metadata).replace('<', '\\u003c'),
    )
