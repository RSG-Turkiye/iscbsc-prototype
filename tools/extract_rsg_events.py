"""Seed src/content/rsg-events from RSG-Turkiye's own public site data (english fields only).

python3 -I tools/extract_rsg_events.py
"""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = '/Users/bogrum/workspace/my_projects/rsg-website-stuff/website/src/content/events'
OUT = os.path.join(ROOT, 'src', 'content', 'rsg-events')
os.makedirs(OUT, exist_ok=True)
n = 0
for f in sorted(glob.glob(SRC + '/*.json')):
    d = json.load(open(f))
    out = {
        'title': d['title']['en'], 'rsg': 'turkey', 'type': d['type'],
        'start': d['start'][:10], 'end': (d.get('end') or '')[:10] or None,
        'when': d['when']['en'], 'location': d['location']['en'], 'description': d['description']['en'],
        'links': [{'label': l['label']['en'], 'url': l['url']} for l in d.get('links', [])],
        'source': 'RSG-Türkiye website (rsg-turkiye.iscbsc.org)',
    }
    with open(os.path.join(OUT, d['id'] + '.json'), 'w', encoding='utf-8') as o:
        json.dump(out, o, ensure_ascii=False, indent=2); o.write('\n')
    n += 1
print('rsg-events', n)
