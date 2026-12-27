"""Embed only design tables in a single offline HTML document."""
from pathlib import Path
import csv
import json
import sys

root = Path(__file__).resolve().parent


def build():
    def read(name):
        with (root/'tables'/f'{name}.csv').open() as f:
            return list(csv.DictReader(f))
    data = {k:read(k) for k in ['costs','affordable','tradeoffs','review_hours']}
    data['mc'] = [{k:r[k] for k in ['n','scenario','joint','exclude','se','mean_width']}
                  for r in read('mc') if r['scenario'] in ('low','central','high','null')]
    data['law'] = json.loads((root/'analysis/design.json').read_text())['scenarios']
    text = (root/'report.in').read_text()
    return text.replace('@@TABLES@@',json.dumps(data,separators=(',',':')))


if __name__ == '__main__':
    output=root/'report.html'
    if '--check' in sys.argv:
        assert output.read_text()==build()
    else:
        output.write_text(build())
