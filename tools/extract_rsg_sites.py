"""Fold the 2026-12-06 research pass over every RSG website into src/content.

python3 -I tools/extract_rsg_sites.py     (needs scrape/rsg-sites.json; macOS sips and curl)

Nothing is invented: each field is copied or normalised from the research record.
`websiteLink` is the only address the UI may link, and it is null for dead,
placeholder, compromised or unrelated-redirect sites.
"""
import json, os, re, subprocess, tempfile, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rec = {r['slug']: r for r in json.load(open(f'{ROOT}/scrape/rsg-sites.json'))}
C = f'{ROOT}/src/content'
LOGO_DIR = f'{ROOT}/public/images/rsgs'
os.makedirs(LOGO_DIR, exist_ok=True)

UNSAFE = {'dead', 'placeholder', 'compromised'}
UNRELATED_REDIRECT = {'denmark'}  # redirects to an unrelated online-casino affiliate page
FINAL = {  # legitimate redirects: link the final address
    'australia': 'https://www.combine.org.au/', 'belgium': 'https://rsg-belgium.org/', 'france': 'https://jebif.fr/',
    'iran': 'https://rsgiran.com/', 'colombia': 'https://rsgcolombia.github.io/',
    'nigeria': 'https://sites.google.com/view/rsg-nigeria-iscbsc', 'brazil': 'https://sites.google.com/view/rsg-brazil',
}
# Latest *past* activity where the research's headline date is an upcoming event.
LAST_OVERRIDE = {'australia': '2026-10-21', 'iran': '2026-10-24', 'france': '2026-06-29', 'chile': '2025'}
NO_DESC = {'denmark', 'costa-rica', 'morocco'}  # description would just describe spam or an empty profile


def norm_last(slug, s):
    if slug in LAST_OVERRIDE:
        return LAST_OVERRIDE[slug]
    if not s or s.startswith('n/a'):
        return None
    m = re.match(r'(\d{4}(?:-\d{2}(?:-\d{2})?)?)', s)
    return m.group(1) if m else None


tmp = tempfile.mkdtemp(prefix='rsglogos-')
summary = {'logos': [], 'events': 0}
for slug, r in rec.items():
    p = f'{C}/rsgs/{slug}.json'
    d = json.load(open(p))
    status = r['status']
    safe = status not in UNSAFE and slug not in UNRELATED_REDIRECT
    link = None
    if safe and d.get('website'):
        link = FINAL.get(slug, d['website'])
    if slug == 'turkey':
        link = d['website']
    social = {}
    for k, v in (r.get('social') or {}).items():
        if k == 'email' and '@' in v and not v.startswith('http'):
            social['email'] = 'mailto:' + v
        elif str(v).startswith('http'):
            social[k] = v
    logo = None
    url = r.get('logo')
    if safe and url and 'white' not in url.lower():
        f = f'{tmp}/{slug}.bin'
        subprocess.run(['curl', '-sL', '-m', '25', '-A', 'Mozilla/5.0', '-o', f, url], capture_output=True)
        mime = subprocess.run(['file', '--mime-type', '-b', f], capture_output=True, text=True).stdout.strip() if os.path.exists(f) else ''
        ext = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'png', 'image/webp': 'png'}.get(mime)
        if ext:
            out = f'{LOGO_DIR}/{slug}.{ext}'
            res = subprocess.run(['sips', '-Z', '160', '-s', 'format', 'png' if ext == 'png' else 'jpeg', f, '--out', out], capture_output=True)
            if res.returncode == 0 and os.path.exists(out):
                logo = f'/images/rsgs/{slug}.{ext}'
        summary['logos'].append((slug, mime, bool(logo)))
    d.update({
        'description': None if slug in NO_DESC else r.get('description'),
        'founded': r.get('founded'),
        'hosts': r.get('hosts') or [],
        'social': social,
        'lastActivity': norm_last(slug, r.get('lastActivityDate')),
        'siteStatus': {'skipped': 'live'}.get(status, status),
        'sources': [u for u in (r.get('sources') or []) if u.startswith('http')] if safe else [],
        'logo': logo,
        'websiteLink': link,
        'siteChecked': r.get('fetchDate') if status not in ('skipped', 'no-website') else None,
    })
    if slug == 'turkey':  # own site: latest event on its calendar
        d['description'] = None
        d['lastActivity'] = '2026-10-11'
    json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')

    # Events: only with a stated date; skip news/post dates, inferred years and anything from an unsafe site.
    if not safe or slug == 'turkey':
        continue
    for i, e in enumerate(r['events']):
        ds, title = e['date'] or '', re.sub(r'\s+', ' ', e['title']).strip()
        if re.search(r'news date|post date|report title|not shown|TBD|likely|inferred|month only; posts', ds, re.I):
            continue
        if '9SAJIB' in title:  # year inferred by the researcher, not shown on the page
            continue
        if re.search(r'officially recognised|Late-Breaking|Compte-rendu|\(report\)|wrap-up', title, re.I):
            continue
        m = re.match(r'(\d{4}-\d{2}-\d{2})(?:/(\d{4}-\d{2}-\d{2}))?', ds)
        month = re.match(r'(\d{4}-\d{2})(?:\D|$)', ds)
        if m:
            start, end, prec = m.group(1), m.group(2), 'day'
        elif month:
            start, end, prec = month.group(1), None, 'month'
        else:
            continue
        title = re.sub(r'\s*\((?:listed|registrations|year|news|report|post|date|announced)[^)]*\)', '', title).strip()
        out = {
            'title': title, 'rsg': slug, 'type': 'other', 'start': start, 'end': end, 'precision': prec,
            'when': ds.split(' (')[0] if prec == 'day' else start,
            'location': None if 'not stated' in (e.get('location') or '') else (e.get('location') or None), 'description': None,
            'links': [{'label': 'Event page', 'url': e['url']}] if e.get('url', '').startswith('http') else [],
            'source': f"From the group's website, checked 6 Dec 2026",
        }
        json.dump(out, open(f'{C}/rsg-events/{slug}-{i + 1:02d}.json', 'w'), ensure_ascii=False, indent=2)
        open(f'{C}/rsg-events/{slug}-{i + 1:02d}.json', 'a').write('\n')
        summary['events'] += 1
shutil.rmtree(tmp)
print(summary)
