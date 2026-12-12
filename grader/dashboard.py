from collections import Counter
from html import escape
from string import Template
from urllib.parse import quote

from grader.core import ROOT

LABELS = {'pending': '未着手', 'passed': '合格', 'failed': '要修正'}


def render(data):
    results = data['results']
    counts = Counter(item['status'] for item in results)
    total = len(results)
    percentage = round(counts['passed'] * 100 / total) if total else 0
    repository = 'https://github.com/' + quote(data['repository'], safe='/')
    ref = quote(data['commit'] if data['commit'] != 'local' else 'main', safe='')
    sections = []
    for chapter in dict.fromkeys(item['chapter'] for item in results):
        exercises = [item for item in results if item['chapter'] == chapter]
        passed = sum(item['status'] == 'passed' for item in exercises)
        cards = []
        for item in exercises:
            url = f"{repository}/tree/{ref}/exercises/{item['id']}"
            cards.append(f'''<article class="exercise" data-status="{item['status']}">
<div class="exercise-top"><span class="number">{item['id']}</span><span class="badge {item['status']}">{LABELS[item['status']]}</span></div>
<h3><a href="{escape(url)}">{escape(item['title'])}<span aria-hidden="true"> ↗</span></a></h3>
<p>{escape(item['task'])}</p>
<details><summary>採点結果</summary><p>{escape(item['message'])}</p></details>
</article>''')
        sections.append(f'''<section class="chapter"><div class="chapter-heading"><h2>{escape(chapter)}</h2><span>{passed} / {len(exercises)} 合格</span></div><div class="grid">{''.join(cards)}</div></section>''')
    next_item = next((item for item in results if item['status'] != 'passed'), None)
    if next_item:
        next_link = f'{repository}/tree/{ref}/exercises/{next_item["id"]}'
        next_action = f'<a class="next" href="{escape(next_link)}">次の問題　{next_item["id"]} {escape(next_item["title"])} <span aria-hidden="true">→</span></a>'
    else:
        next_action = '<p class="next">全問合格しました。</p>'
    return Template((ROOT / 'grader/template.html').read_text()).substitute(
        repository=escape(repository), percentage=percentage, passed=counts['passed'], total=total,
        pending=counts['pending'], failed=counts['failed'], sections=''.join(sections),
        next_action=next_action, updated=escape(data['generated_at']), commit=escape(data['commit'][:7]),
    )
