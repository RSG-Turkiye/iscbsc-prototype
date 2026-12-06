"""Build src/content/* from the 2026-12-06 scrape of iscbsc.org.

Run from the repo root:  python3 -I tools/extract.py
Needs scrape/ (not committed). Nothing here invents facts: anything the site
does not state is written as null.
"""
import glob, html, json, os, re, subprocess
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, 'scrape')
C = os.path.join(ROOT, 'src', 'content')
IMG = os.path.join(ROOT, 'public', 'images')
for d in ('rsgs', 'events', 'people', 'committees', 'podcast', 'newsletters', 'pages'):
    os.makedirs(os.path.join(C, d), exist_ok=True)
os.makedirs(IMG, exist_ok=True)


def dump(path, obj):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def write(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


pages = {p['slug']: p for p in json.load(open(f'{S}/pages-1.json'))}
posts = {p['slug']: p for p in json.load(open(f'{S}/posts-1.json'))}


def rendered(slug):
    return (posts.get(slug) or pages[slug])['content']['rendered']


# ---------- html -> markdown blocks ----------
class Blocks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.cur, self.tag, self.href = [], [], None, None
        self.skip = 0

    def handle_starttag(self, t, a):
        a = dict(a)
        if t in ('script', 'style', 'svg', 'noscript', 'table'):
            self.skip += 1
        if self.skip:
            return
        if t in ('p', 'h1', 'h2', 'h3', 'h4', 'li'):
            self.flush()
            self.tag = t
        elif t == 'br':
            self.cur.append(' ')
        elif t == 'a' and a.get('href', '').startswith('http'):
            self.href = a['href']
            self.cur.append('[')

    def handle_endtag(self, t):
        if t in ('script', 'style', 'svg', 'noscript', 'table'):
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if t == 'a' and self.href:
            self.cur.append(f']({self.href})')
            self.href = None
        elif t in ('p', 'h1', 'h2', 'h3', 'h4', 'li'):
            self.flush()

    def handle_data(self, d):
        if not self.skip:
            self.cur.append(d)

    def flush(self):
        txt = re.sub(r'\s+', ' ', ''.join(self.cur)).strip()
        txt = txt.replace('[ ', '[').replace(' ](', '](')
        if txt and self.tag:
            self.out.append((self.tag, txt))
        self.cur, self.tag = [], None


EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]')
INVIS = re.compile('[\u2060\u200b\u200c\u200d\ufeff]')


LINK_FIXES = [  # broken links on the old site, fixed or dropped (see README)
    (r'https://www\.iscb\.org/tramontano-fellowship-fund', 'https://www.iscb.org/membership-details/support-iscb/anna-tramontano-fellowship-fund'),
    (r'http://https://', 'https://'),
    (r':<https://bioinformatics\.ca/hub/(?:cbhc|about)/>', ' (page no longer online)'),
    (r':<https://www\.cabana\.online>', ' (website no longer online)'),
]


def clean(txt):
    txt = INVIS.sub('', txt)
    for a, b in LINK_FIXES:
        txt = re.sub(a, b, txt)
    txt = re.sub(r'\[(https?://[^\]\s]+)\]\(\1/?\)', r'<\1>', txt)
    return txt.strip()


def md_blocks(h, limit=4200, headings=True, minlen=3, skip=(), maxitems=999):
    p = Blocks()
    p.feed(h)
    p.flush()
    seen, items, size = set(), [], 0
    for tag, txt in p.out:
        txt = clean(txt)
        if EMOJI.search(txt) or txt in seen or len(txt) < minlen or any(txt.startswith(x) for x in skip):
            continue
        if tag.startswith('h') and not headings:
            continue
        if re.fullmatch(r'\[[^\]]*\]\([^)]*\)', txt) or ' | ' in txt:
            continue
        if tag.startswith('h') and len(txt) > 90:
            tag = 'p'
        if len(items) >= maxitems:
            break
        if tag in ('p', 'li') and len(txt) < minlen:
            continue
        seen.add(txt)
        kind = 'h' if tag.startswith('h') else ('li' if tag == 'li' else 'p')
        if size + len(txt) > limit and size > 800:
            break
        items.append((kind, txt))
        size += len(txt)
    out, prev = [], None
    for kind, txt in items:
        if kind == 'h':
            out += ['', '## ' + txt, '']
        elif kind == 'li':
            out += ([''] if prev != 'li' else []) + ['- ' + txt]
        else:
            out += ['', txt]
        prev = kind
    text = '\n'.join(out)
    return re.sub(r'\n{3,}', '\n\n', text).strip() + '\n'


# ---------- images ----------
used = {}


def img(src_name, out_name, maxpx, kind='jpg'):
    """Copy scrape/media/<src_name> into public/images/<out_name>, resized."""
    src = f'{S}/media/{src_name}'
    if not os.path.exists(src):
        return None
    dst = f'{IMG}/{out_name}'
    if kind == 'png':
        if not out_name.endswith('.png'):
            out_name += '.png'
        dst = f'{IMG}/{out_name}'
        subprocess.run(['sips', '-Z', str(maxpx), src, '--out', dst], capture_output=True, check=True)
    else:
        dst = os.path.splitext(dst)[0] + '.jpg'
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '78', '-Z', str(maxpx), src, '--out', dst],
                       capture_output=True, check=True)
    used[out_name] = dst
    return '/images/' + os.path.basename(dst)


# ---------- RSGs ----------
REGION = {
    'Bangladesh': ('Bangladesh', 'Asia-Pacific'), 'Belgium': ('Belgium', 'Europe'), 'Brazil': ('Brazil', 'Latin America'),
    'Chile': ('Chile', 'Latin America'), 'Ecuador': ('Ecuador', 'Latin America'), 'India': ('India', 'Asia-Pacific'),
    'Japan': ('Japan', 'Asia-Pacific'), 'Kazakhstan': ('Kazakhstan', 'Asia-Pacific'), 'Korea': ('Korea', 'Asia-Pacific'),
    'Nigeria': ('Nigeria', 'Africa'), 'Pakistan': ('Pakistan', 'Asia-Pacific'), 'Peru': ('Peru', 'Latin America'),
    'Spain': ('Spain', 'Europe'), 'Turkey': ('Turkey', 'Europe'), 'Argentina': ('Argentina', 'Latin America'),
    'Australia': ('Australia', 'Asia-Pacific'), 'Colombia': ('Colombia', 'Latin America'),
    'Costa Rica': ('Costa Rica', 'Latin America'), 'France': ('France', 'Europe'), 'Iran': ('Iran', 'Middle East'),
    'Italy': ('Italy', 'Europe'), 'Luxembourg': ('Luxembourg', 'Europe'), 'Mexico': ('Mexico', 'Latin America'),
    'Norway': ('Norway', 'Europe'), 'Oregon': ('United States', 'North America'),
    'Southeastern USA': ('United States', 'North America'), 'United Kingdom': ('United Kingdom', 'Europe'),
    'Uruguay': ('Uruguay', 'Latin America'), 'Iraq': ('Iraq', 'Middle East'), 'Netherlands': ('Netherlands', 'Europe'),
    'Venezuela': ('Venezuela', 'Latin America'), 'Finland': ('Finland', 'Europe'),
    'Northern Africa': (None, 'Africa'), 'Denmark': ('Denmark', 'Europe'), 'Morocco': ('Morocco', 'Africa'),
    'South Africa': ('South Africa', 'Africa'), 'Sweden': ('Sweden', 'Europe'), 'Germany': ('Germany', 'Europe'),
    'Switzerland': ('Switzerland', 'Europe'),
}
rs = rendered('rsgs')
tables = re.findall(r'<h\d[^>]*>\s*(RSGs recogni[sz]ed[^<]*)</h\d>(.*?)(?=<h\d|\Z)', rs, flags=re.S)
n_rsg = 0
for title, body in tables:
    m = re.search(r'(20\d\d)', title)
    year = int(m.group(1)) if m else None
    for row in re.findall(r'<tr>(.*?)</tr>', body, flags=re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', row, flags=re.S)
        if not tds or 'RSG name' in tds[0]:
            continue
        name_raw = html.unescape(re.sub(r'<[^>]+>', '', tds[0])).strip()
        label = re.sub(r'^RSG[- ]\s*', '', name_raw).strip()
        email = html.unescape(re.sub(r'<[^>]+>', '', tds[1])).strip().lower() if len(tds) > 1 else None
        hm = re.search(r'href="([^"]+)"', tds[2]) if len(tds) > 2 else None
        site = hm.group(1) if hm else None
        if label == 'Turkey':
            site = 'https://rsg-turkiye.iscbsc.org/'
        country, region = REGION[label]
        slug = re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-')
        dump(f'{C}/rsgs/{slug}.json', {
            'name': f'RSG-{label}', 'country': country, 'region': region,
            'website': site, 'contact': email or None, 'latestRecognised': year,
        })
        n_rsg += 1
print('rsgs', n_rsg)

# ---------- people & committees ----------
PH = {
    'pradeep-eranti': ('2023_04_pradeep.png', 'png'), 'ana-castillo-orozco': ('2023_04_ana.png', 'png'),
    'wim-cuypers': ('2023_04_wim.png', 'png'), 'sanjana-fatema-chowdhury': ('2025_01_sanjana.jpg', 'jpg'),
    'gabriel-olguin-orellana': ('2022_03_gabriel.png', 'png'), 'adrian-garcia-moreno': ('2024_07_Adrian-Garcia-Moreno.png', 'png'),
    'nikita-ray': ('2025_04_nikita.jpg', 'jpg'), 'cleidy-osorio': ('2023_04_Cleidy-Mirela-Osorio-Mogollon.jpg', 'jpg'),
    'blessy-antony': ('2024_04_BlessyAntony.jpg', 'jpg'), 'spencer-krieger': ('2022_07_spencer.jpg', 'jpg'),
    'carla-padilla-franzotti': ('2024_07_CarlaPadillaFranzotti.jpg', 'jpg'), 'shivum-telang': ('2026_07_headshotpicture.jpeg', 'jpg'),
}
P = [  # id, name, affiliation, executive title
    ('pradeep-eranti', 'Pradeep Eranti', 'Université Paris Cité, France', 'Chair'),
    ('ana-castillo-orozco', 'Ana Isabel Castillo Orozco', 'McGill University, Canada', 'Vice chair'),
    ('wim-cuypers', 'Wim Cuypers', 'University of Antwerp, Belgium', 'Secretary'),
    ('sanjana-fatema-chowdhury', 'Sanjana Fatema Chowdhury', 'Bangladesh Council of Scientific and Industrial Research, Bangladesh', 'Treasurer'),
    ('gabriel-olguin-orellana', 'Gabriel J. Olguín-Orellana', 'Center for Bioinformatics, Simulations and Modeling, Universidad de Talca, Chile', 'ISCB Board of Directors Representative'),
    ('adrian-garcia-moreno', 'Adrian Garcia-Moreno', 'Karolinska Institutet, Sweden', 'RSG Committee Chair'),
    ('nikita-ray', 'Nikita Ray', 'University of Delhi South Campus, India', None),
    ('cleidy-osorio', 'Cleidy Osorio', 'University of Sao Paulo', None),
    ('blessy-antony', 'Blessy Antony', 'Virginia Tech, USA', None),
    ('spencer-krieger', 'Spencer Krieger', 'Carnegie Mellon University, USA', None),
    ('carla-padilla-franzotti', 'Carla Padilla Franzotti', 'National University of Quilmes - CONICET, Argentina', None),
    ('mirko-treccani', 'Mirko Treccani', 'University of Parma, Italy', None),
    ('jose-abel-lovaco-flores', 'Jose Abel Lovaco Flores', 'Centro de Ciencias Matemáticas UNAM (CCM)', None),
    ('emmanuel-adamolekun', 'Emmanuel Adamolekun', 'University of Medical Sciences Teaching Hospital, Akure', None),
    ('shivum-telang', 'Shivum Telang', 'University of Pittsburgh', None),
]
for pid, name, aff, ex in P:
    photo = None
    if pid in PH:
        f, k = PH[pid]
        photo = img(f, f'people-{pid}', 400, k)
    dump(f'{C}/people/{pid}.json', {
        'name': name, 'affiliation': aff, 'photo': photo, 'executiveTitle': ex,
        'executiveOrder': [p[0] for p in P if p[3]].index(pid) if ex else None,
    })

COMM = [
    ('executive-team', 'Executive Team',
     'The ISCBSC is led by an Executive Team (ET) composed of a Chair, Vice Chair, Treasurer, Secretary, diversity & inclusion chair and ISCB Board of Directors Representative. The ET is elected by the Student Council membership body for two-years term. The key role of the ET is the sustainable development of the Student Council and its Regional Student Groups (RSGs), and the coordination of all activities.',
     'et@iscbsc.org', 'pradeep-eranti', False, None, [], 'No separate member list on the source site; the six office holders are shown from the executive-team section.'),
    ('rsg-committee', 'RSG Committee',
     'The Regional Student Group Committee was set up in 2008 by the Student Council to oversee and coordinate the activities of RSGs across the world. The committee serves as a channel for communication between the Student Council and the RSGs. RSG leaders interested in joining the RSG Committee, please contact rsg@iscbsc.org.',
     'rsg@iscbsc.org', 'adrian-garcia-moreno', False, 0, [
         ('carla-padilla-franzotti', 'Outreach, Graphic Design'), ('mirko-treccani', 'Member'),
         ('jose-abel-lovaco-flores', 'Community Development: Webinars'), ('emmanuel-adamolekun', 'Community Development: Slack'),
         ('shivum-telang', 'Web/Conference Development')], None),
    ('education-internship', 'Education & Internship Committee',
     'We are responsible for connecting students with PIs for Computational Biology internships through our fellowship program. Our committee is also in charge of the Bioinfo Bridges podcast!',
     'internships@iscbsc.org', 'pradeep-eranti', False, 2, [], None),
    ('membership-outreach', 'Membership and Outreach Committee',
     'The Membership and Outreach Committee of the Student Council is responsible for keeping the members of the ISCB and the Student Council up to date on our work. Beyond that, the committee plans and implements all activities related to membership recruitment, and the promotion of the Student Council outside the ISCB.',
     'outreach@iscbsc.org', 'ana-castillo-orozco', False, 0, [('nikita-ray', 'Co-Chair'), ('cleidy-osorio', 'Member')], None),
    ('web', 'Web Committee',
     'We are responsible for maintaining and improving the technological infrastructure of the Student Council, including websites, hosting, submission systems, and email servers.',
     None, 'blessy-antony', False, 0, [('spencer-krieger', 'Advisor'), ('wim-cuypers', 'Advisor')], None),
    ('diversity-inclusion', 'Diversity & Inclusion Committee',
     'We promote diversity and inclusion within our organization, ensuring everyone feels welcome and valued!',
     None, None, True, 2, [], None),
    ('finance', 'Finance Committee',
     'We ensure our funds are allocated wisely, track expenses, and seek new funding opportunities.',
     None, 'sanjana-fatema-chowdhury', False, 2, [], None),
    ('symposia', 'Symposia Committee', None, None, None, False, None, [], 'Named in the site menu only; the source page has no section for it.'),
    ('webinars', 'Webinars Initiative', None, None, None, False, None, [], 'Named in the site menu only; the source page has no section for it.'),
]
for i, (cid, name, desc, contact, chair, chair_open, slots, members, note) in enumerate(COMM):
    dump(f'{C}/committees/{cid}.json', {
        'name': name, 'order': i, 'description': desc, 'contact': contact, 'chair': chair, 'chairOpen': chair_open,
        'openSlots': slots, 'members': [{'person': p, 'role': r} for p, r in members], 'note': note,
    })

# ---------- events ----------
EV = [  # slug, post, series, year, edition, date, dateNote, venue, city_country, format, hero(file,kind), website, contact
    ('scs-2023', 'scs', 'SCS', 2023, None, '2023-07-23', None, None, 'Lyon, France', 'Hybrid',
     ('2023_04_saba-DRe_tIr5riw-unsplash-scaled.jpg', 'jpg'), None, None),  # scs2023.iscbsc.org returns HTTP 500 (README)
    ('scs-2024', 'scs2024', 'SCS', 2024, None, None, None, None, None, None, None, 'https://www.iscb.org/scs2024/home', 'iscb.scs@gmail.com'),
    ('scs-2025', 'scs2025', 'SCS', 2025, '21st', '2025-07-20', None, None, 'Liverpool, UK', None,
     ('2025_02_scs-2025-banner.png', 'jpg'), 'https://www.iscb.org/ismbeccb2025/home', None),
    ('scs-2026', 'scs2026', 'SCS', 2026, '22nd', '2026-07-12', None, None, 'Washington DC, USA', None,
     ('2026_02_web-banner.png', 'jpg'), 'https://www.iscb.org/ismb2026/home', None),
    ('escs-2024', 'escs2024', 'ESCS', 2024, '8th', '2024-09-17', None, None, 'Turku, Finland', None,
     ('2024_07_ESCS-2024.png', 'jpg'), 'https://eccb2024.fi/', 'escs@iscbsc.org'),
    ('escs-2026', 'escs2026', 'ESCS', 2026, '9th', '2026-09-03', None, None, 'Geneva, Switzerland', 'In person',
     ('2026_05_Linkedin_banner.png', 'jpg'), 'https://eccb2026.org/', 'escs@iscbsc.org'),
    ('ascs-2024', 'ascs2024', 'ASCS', 2024, '3rd', '2024-10-22', None, 'Hotel Collective', 'Okinawa, Japan', 'Hybrid',
     ('2024_05_Final-Banner.png', 'jpg'), 'https://www.apbjc.asia/', 'scs-asia@iscbsc.org'),
    ('ascs-2025', 'ascs2025', 'ASCS', 2025, '4th', '2025-12-10', None, 'Hong Kong University', 'Hong Kong', 'Hybrid',
     ('2025_08_website_banner.png', 'jpg'), 'https://www.iscb.org/asia2025/home', 'scs-asia@iscbsc.org'),
    ('ascs-2026', 'ascs2026', 'ASCS', 2026, '5th', '2026-11-17', None, 'Yonsei University, The Grand Ball Room', 'Seoul, South Korea', 'In person',
     ('2026_06_FinalBanner_Highres-scaled.png', 'jpg'), 'https://giw2026.ksbi.or.kr/', 'scs-asia@iscbsc.org'),
    ('afscs-2025', 'afscs2025', 'AfSCS', 2025, '4th', None, 'The day before the ISCB Africa ASBCB Conference', 'Lagoon Beach Hotel & Conference Center', 'Cape Town, South Africa', None,
     ('2025_02_banner-AfSCS2025-website.png', 'jpg'), None, 'scs-africa@iscbsc.org'),
    ('la-scs-2023', 'lascs2023', 'LA-SCS', 2023, '5th', None, 'September 2023', None, None, None,
     ('2023_04_2023_lascs.png', 'jpg'), 'https://lascs2023.iscbsc.org/', None),
    ('la-scs-2024', 'la-scs2024', 'LA-SCS', 2024, '6th', '2024-11-12', None, None, 'Medellin, Colombia', 'Hybrid',
     ('2024_07_lascs.png', 'jpg'), None, 'lascs@iscbsc.org'),
    ('la-scs-2026', 'la-scs2026', 'LA-SCS', 2026, '7th', '2026-11-09', None, None, 'Lima, Peru', 'Hybrid',
     ('2026_05_Copy-of-baner3-1.png', 'jpg'), 'https://www.iscb.org/latam2026/call-for-submissions/oral-poster-presentations', 'lascs@iscbsc.org'),
]
DEADLINES = {'scs-2026': [('Abstract submission', '2026-04-09'), ('Late-breaking poster', '2026-05-07'), ('Registration', '2026-06-05')], 'escs-2026': [('Abstract submission', '2026-06-21'), ('Late-breaking poster', '2026-07-12'), ('Registration', '2026-08-14')], 'ascs-2026': [('Abstract submission', '2026-08-30'), ('Late poster submission', '2026-09-17'), ('Online registration', '2026-11-16')], 'la-scs-2026': [('Abstract submission', '2026-08-26')], 'ascs-2025': [('Extended abstract submission', '2025-10-11'), ('Late-breaking poster', '2025-10-15'), ('Registration', '2025-12-10')], 'afscs-2025': [('Abstract submission', '2025-03-14')], 'ascs-2024': [('Abstract submission', '2024-08-05')]}  # stated in the event posts, with the year
SERIES = {'SCS': 'Student Council Symposium', 'ESCS': 'European Student Council Symposium', 'ASCS': 'Asian Student Council Symposium',
          'AfSCS': 'African Student Council Symposium', 'LA-SCS': 'Latin American Student Council Symposium'}
for slug, post, series, year, ed, date, dnote, venue, place, fmt, hero, web, contact in EV:
    heroimg = img(hero[0], f'event-{slug}', 1600, 'jpg') if hero else None
    body = md_blocks(rendered(post), 2600, headings=False, minlen=70, maxitems=3, skip=('We\u2019re looking for experts', 'All abstracts must be submitted', 'Join us in advancing', 'Would you like to promote'))
    fm = {
        'title': f'{series} {year}', 'series': series, 'year': year, 'edition': ed, 'date': date, 'dateNote': dnote,
        'venue': venue, 'place': place, 'format': fmt, 'hero': heroimg, 'website': web, 'contact': contact,
        'deadlines': [{'label': l, 'date': d} for l, d in DEADLINES.get(slug, [])],
        'sourcePost': posts[post]['link'],
    }
    if slug == 'scs-2023':
        body += "\nThe symposium's own website (scs2023.iscbsc.org) is no longer online.\n"
    lines = ['---'] + [f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in fm.items()] + ['---', '', body]
    write(f'{C}/events/{slug}.md', '\n'.join(lines))
print('events', len(EV))

# ---------- podcast ----------
spot = {}
for f in glob.glob(f'{S}/html/podcast-*.html'):
    n = int(re.search(r'podcast-(\d+)', f).group(1))
    spot[n] = re.search(r'open\.spotify\.com/embed/episode/([A-Za-z0-9]+)', open(f).read()).group(1)
yt8 = 'https://www.youtube.com/watch?v=DoJu1aZvU6c'
for n in range(1, 11):
    h = rendered(f'podcast-{n}')
    blocks = Blocks()
    blocks.feed(h)
    blocks.flush()
    first = blocks.out[0][1] if blocks.out else ''
    m = re.match(r'^(S\d+\.\d+):\s*(.+)$', first)
    code, title = (m.group(1), m.group(2)) if m else (None, None)
    body = md_blocks(h, 2500, skip=('Important Announcements', 'Stay Connected', first if m else '\0'))
    dump(f'{C}/podcast/{n:02d}.json', {
        'episode': n, 'sourceCode': code, 'title': title,
        'spotify': f'https://open.spotify.com/episode/{spot[n]}',
        'video': yt8 if n == 8 else None, 'date': None,
        'summary': body.strip(),
        'sourcePost': posts[f'podcast-{n}']['link'],
    })
print('podcast', 10)

# ---------- newsletters ----------
nl1 = md_blocks(rendered('newsletter-january-2024'), 6000)
dump(f'{C}/newsletters/2024-01.json', {
    'title': 'Newsletter January 2024', 'month': '2024-01', 'link': None,
    'cover': img('2023_04_january2024-1.png', 'newsletter-2024-01', 700, 'jpg'), 'body': nl1,
    'sourcePost': posts['newsletter-january-2024']['link']})
dump(f'{C}/newsletters/2025-08.json', {
    'title': 'Newsletter August 2025', 'month': '2025-08', 'link': 'https://zenodo.org/records/17246325',
    'cover': img('2025_08_ISCB-SC_Newsletter_2025August.png', 'newsletter-2025-08', 700, 'jpg'), 'body': None,
    'sourcePost': posts['newsletter-august-2025']['link']})

# ---------- site assets ----------
img('2021_07_ISCBSC_full-color_transparent.png', 'logo.png', 500, 'png')

# ---------- page texts ----------
def page_md(slug, fm, body):
    lines = ['---'] + [f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in fm.items()] + ['---', '', body.strip(), '']
    write(f'{C}/pages/{slug}.md', '\n'.join(lines))

about_blocks = Blocks()
about_blocks.feed(rendered('about'))
about_blocks.flush()
ab = [t for tag, t in about_blocks.out]
page_md('about', {
    'title': 'About the ISCB Student Council',
    'summary': [
        'The ISCB Student Council (ISCBSC) is a global organization dedicated to supporting students and early-career researchers in computational biology and bioinformatics.',
        'Operating under the umbrella of the International Society for Computational Biology (ISCB), the ISCBSC focuses on fostering collaboration, professional development, and community engagement.',
    ],
    'figure': img('2025_04_ISCBSC_Flowchart.png', 'about-structure', 1400, 'png'),
    'sourcePage': pages['about']['link'],
}, md_blocks(rendered('about'), 9000))
page_md('internships', {'title': 'Internship Program', 'sourcePage': pages['internships']['link']}, md_blocks(rendered('internships'), 9000, skip=('Loading',)))
page_md('get-involved', {'title': 'Join us', 'sourcePage': pages['get-involved']['link']}, md_blocks(rendered('get-involved'), 9000, skip=('Loading',)))
page_md('initiatives', {
    'title': 'Initiatives', 'sourcePage': pages['initiatives']['link'],
    'stale': 'Source page is only an update notice and a Google Scholar link; the initiative list lives in the post archive (events, podcast).',
}, md_blocks(rendered('initiatives'), 3000))
RSG_TEXT = """In 2006, the Student Council conceptualized \u2018Regional Student Groups (RSGs)\u2019 with the aim to promote interaction among students pursuing research in the field of Bioinformatics and Computational Biology. RSGs conduct regional events and meetings to promote the professional development of students. RSGs also aim to serve as a bridge between the local industry and academia by providing career opportunities for the students.

## RSG funding program

Thanks to an allocation of funds from the ISCB, the Student Council is providing funding support to selected proposals for events or initiatives from RSGs. There are 3 deadline-based calls throughout the year inviting proposals from RSGs to organise events at their local regions of operation. Before you decide to submit a proposal, please contact rsg@iscbsc.org.

## RSG Leader\u2019s Fellowship for developing nations

2 RSG Leaders from developing countries are awarded fellowship of max 1000 USD to attend ISMB, the major annual meeting of ISCB.

## Starting an RSG

Interested in starting an RSG in your region? We will be glad to help you set up one! Read the requirements and instructions in the application form."""
page_md('rsg-programmes', {
    'title': 'RSG programmes', 'sourcePage': pages['rsgs']['link'],
    'applyForm': 'https://docs.google.com/forms/d/e/1FAIpQLSf_JHv7cVUVfxUfJGtMVQ_R6GYSf0BBXPU_57Qu3nGLoFLAUQ/viewform?usp=dialog',
    'stale': 'Left out on purpose: "26 RSGs", "more than 1500 members", "11 proposals ... first call of 2016", the Spotlight RSGs paragraph ("Spotlight RSGs of the year 2015") and the Community Board link.',
}, RSG_TEXT)
# Group photos from the SC's own symposium pages (home page and section headers)
img('2025_04_IMG_20230723_175158-scaled.jpg', 'photo-scs-2023', 1400, 'jpg')
img('2025_08_ASCS2024_1-scaled.jpg', 'photo-ascs-2024', 1400, 'jpg')
img('2026_07_IMG_7621-scaled.jpg', 'photo-ascs-2025', 1400, 'jpg')
# Symposium logo tiles on the home page (240 px, flattened on white)
for slug_, f_ in [('scs-2026', '2026_02_SCSLogo26.png'), ('scs-2025', '2025_02_SCS2025-LOGO-FINAL.png'), ('ascs-2026', '2026_07_FinalLogo_Highres_whitebg-scaled.png'),
                  ('ascs-2025', '2025_08_logo.png'), ('escs-2024', '2024_07_ESCS-2024.png'), ('afscs-2025', '2025_02_logo_no_pattern.png')]:
    img(f_, f'symlogo-{slug_}', 240, 'jpg')
print('used images', len(used))
