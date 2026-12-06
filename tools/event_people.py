"""Parse speakers, panellists and committees out of the rendered old event pages into event frontmatter (`people`).

python3 -I tools/event_people.py [--print]
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POST = {'scs-2024': 'scs2024', 'scs-2025': 'scs2025', 'scs-2026': 'scs2026', 'escs-2024': 'escs2024', 'escs-2026': 'escs2026',
        'ascs-2024': 'ascs2024', 'ascs-2026': 'ascs2026', 'la-scs-2024': 'la-scs2024', 'la-scs-2026': 'la-scs2026'}
HEAD = {r'keynote speakers?|keynotes?': 'Keynote speakers', r'panelists|panellists': 'Panel', r'organi[sz]ing committee|organi[sz]ing team': 'Organising committee',
        r'(programme|program|finance|design|sponsorship|publicity|communications?|logistics|web|volunteers?|outreach|steering) committee': '-'}


def text(h):
    h = re.sub(r'<(script|style|noscript|svg)[^>]*>.*?</\1>', '', h, flags=re.S)
    h = re.sub(r'</(p|div|h\d|li|tr|br)>|<br\s*/?>', '\n', h)
    h = re.sub(r'<a [^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'\2 [\1]', h, flags=re.S)
    h = re.sub(r'<img [^>]*src="([^"]*)"[^>]*>', r' {IMG \1} ', h)
    h = re.sub(r'<[^>]+>', '', h)
    return [l.strip() for l in html.unescape(h).split('\n') if l.strip()]


def heading(line):
    t = re.sub(r'\s*\[[^\]]*\]\s*$', '', line).strip().rstrip(':')
    for pat, label in HEAD.items():
        if re.fullmatch(pat, t, re.I):
            return label
    return None


JUNK = re.compile(r'\b(Profile|Google Scholar|X/Twitter|Research Gate|Linkedin|Facebook|Personal Website|View profile.*|For any questions.*)\b|\[\]', re.I)
STOP = re.compile(r'^(Programme|Program|Sponsors?|Registration|Contact|Important|Key dates|Abstract|Quick links|Post navigation|Copyright|Supporters|Previous|Next|Roundtable|Hands-on)', re.I)


def parse(lines):
    people, sec, theme, entry = [], None, None, None

    def close():
        nonlocal entry
        if entry and entry['lines']:
            name = re.sub(r'\s*\[http[^\]]*\]', '', entry['lines'][0]).strip()
            parts = [JUNK.sub('', re.sub(r'\s*\[http[^\]]*\]', '', l)).strip(' ·') for l in entry['lines'][1:]]
            detail = ' · '.join(p for p in parts if p)
            if entry['group'] != '-' and name and len(name) < 70 and not re.search(r'\d|Committee', name) and not name.startswith('[http'):
                people.append({'group': entry['group'], 'name': name, 'detail': detail or None})
        entry = None

    for ln in lines:
        h = heading(ln)
        if h:
            close(); sec, theme = h, None; continue
        if sec and STOP.match(ln) and not ln.startswith('{IMG'):
            close(); sec = None; continue
        if not sec:
            continue
        if ln.startswith('{IMG'):
            close(); entry = {'group': sec, 'lines': []}; continue
        if re.fullmatch(r'\[http[^\]]*\]', ln):
            continue
        if entry is None:
            if sec == 'Panel' and not theme:
                theme = ln
            continue
        entry['lines'].append(ln)
    close()
    return people


if __name__ == '__main__':
    for slug, post in POST.items():
        h = open(f'{ROOT}/scrape/html/{post}.html').read()
        main = h.split('Skip to content', 1)[-1]
        people = [p for p in parse(text(main)) if 'pixel.png' not in p['name']]
        if slug == 'escs-2026':  # the talk title comes first on this page
            for p in people:
                if p['group'] == 'Keynote speakers' and p['detail']:
                    d = p['detail'].split(' · ', 1); p['talk'] = p['name']; p['name'] = d[0]; p['detail'] = d[1] if len(d) > 1 else None
        for p in people:
            if p['group'] == 'Keynote speakers' and p['detail'] and 'Title' in p['detail']:
                p['detail'] = re.sub(r'Keynote Title:?\s*·?\s*', '', p['detail']).strip(' ·') or None
        # drop navigation menu entries picked up as names
        people = [p for p in people if p['name'] not in ('Home', 'About')]
        print('##', slug, len(people))
        if '--print' in sys.argv:
            for p in people:
                print('   ', p['group'], '|', p['name'], '|', (p['detail'] or '')[:80])
        else:
            pth = f'{ROOT}/src/content/events/{slug}.md'
            t = open(pth).read()
            fm_txt, body = t.split('\n---\n', 1)
            t = re.sub(r'^people: .*\n', '', fm_txt + '\n', flags=re.M).rstrip('\n')
            t += '\npeople: ' + json.dumps(people, ensure_ascii=False)
            open(pth, 'w').write(t + '\n---\n' + body)
