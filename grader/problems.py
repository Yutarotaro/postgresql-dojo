import json

from grader.core import ROOT


def examples(exercise):
    tables = json.loads((ROOT / 'fixtures/preview.json').read_text())
    expected = json.loads((ROOT / 'exercises' / exercise['id'] / 'expected.json').read_text())['base']
    inputs = [{'name': name, **tables[name]} for name in exercise['input_tables']]
    if exercise['mode'] == 'query':
        outputs = [{'name': 'result', **expected}]
    else:
        outputs = [{'name': name, 'columns': tables[name]['columns'], 'rows': expected[name]} for name in exercise['output_tables']]
    return inputs, outputs


def cell(value):
    if value is None:
        return 'NULL'
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def text_table(table):
    headers = [name + (' [' + table['types'][i] + ']' if 'types' in table else '') for i, name in enumerate(table['columns'])]
    rows = [headers, *[[cell(value) for value in row] for row in table['rows']]]
    widths = [max(len(row[index]) for row in rows) for index in range(len(rows[0]))]
    lines = [' | '.join(value.ljust(width) for value, width in zip(row, widths, strict=True)) for row in rows]
    lines.insert(1, '-+-'.join('-' * width for width in widths))
    return table['name'] + '\n' + '\n'.join(lines)
