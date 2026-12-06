"""Round 9: bring the event pages up to what the old pages stated, add 2027 and conferences.

python3 -I tools/enrich_events.py     (reads scrape/; rewrites event files, creates conferences)
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = f'{ROOT}/src/content/'
src = open(f'{ROOT}/tools/extract.py').read()
ns = {'re': re, 'json': json}
exec('from html.parser import HTMLParser\n' + src[src.index('EMOJI = re.compile'):src.index('# ---------- images')].replace('LINK_FIXES', 'LINK_FIXES'), ns) if False else None
# helper section: LINK_FIXES, EMOJI, clean, Blocks, md_blocks
start = src.index('class Blocks')
end = src.index('# ---------- images')
exec('from html.parser import HTMLParser\n' + src[start:end], ns)
posts = {p['slug']: p for p in json.load(open(f'{ROOT}/scrape/posts-1.json'))}
POST = {'scs-2023': 'scs', 'scs-2024': 'scs2024', 'scs-2025': 'scs2025', 'scs-2026': 'scs2026', 'escs-2024': 'escs2024', 'escs-2026': 'escs2026',
        'ascs-2024': 'ascs2024', 'ascs-2025': 'ascs2025', 'ascs-2026': 'ascs2026', 'afscs-2025': 'afscs2025', 'la-scs-2024': 'la-scs2024',
        'la-scs-2026': 'la-scs2026', 'la-scs-2023': 'lascs2023'}
NOISE = {'Return to Top', 'Important Dates', 'Important*', 'Sponsors', 'Program details may change', 'Socials:', 'About', 'Contact Us', 'Quick links'}


def read(slug):
    t = open(f'{C}events/{slug}.md').read()
    fm_txt, body = t.split('\n---\n', 1)
    fm = {}
    for line in fm_txt.split('\n')[1:]:
        m = re.match(r'^(\w+): (.*)$', line)
        if m:
            fm[m.group(1)] = json.loads(m.group(2))
    return fm, body.lstrip('\n')


def write(slug, fm, body):
    lines = ['---'] + [f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in fm.items()] + ['---', '', body.strip() + '\n']
    open(f'{C}events/{slug}.md', 'w').write('\n'.join(lines))


CUT = re.compile(r'^#+\s*(keynote|panel|organi[sz]ing|programme committee|program committee)', re.I)


def new_body(post, limit=15000, cut=True):
    html = posts[post]['content']['rendered']
    text = ns['md_blocks'](html, limit, headings=True, minlen=3, skip=('We’re looking for experts', 'Join us in advancing', 'Would you like to promote'))
    out = []
    for blk in text.split('\n\n'):
        t = blk.strip()
        if re.sub(r'^#+\s*', '', t) in NOISE or not t:
            continue
        if cut and CUT.match(t):
            break
        out.append(t)
    # drop headings with nothing under them (tables and widgets are not carried over)
    res = []
    for i, t in enumerate(out):
        if t.startswith('#') and (i + 1 == len(out) or out[i + 1].startswith('#')):
            continue
        res.append(t)
    return '\n\n'.join(res)


D = lambda *a: [{'label': l, 'date': d, 'type': t} for l, d, t in a]
DEADLINES = {
    'scs-2026': D(('Abstract submission', '2026-04-09', 'deadline'), ('Abstract acceptance notification', '2026-05-05', 'date'), ('Late-breaking poster', '2026-05-07', 'deadline'), ('Registration', '2026-06-05', 'deadline')),
    'escs-2026': D(('Abstract submission', '2026-06-21', 'deadline'), ('Late-breaking poster', '2026-07-12', 'deadline'), ('Registration', '2026-08-14', 'deadline')),
    'escs-2024': D(('Abstract submission (extended)', '2024-08-30', 'deadline')),
    'ascs-2026': D(('Call for abstracts opens', '2026-07-08', 'date'), ('Abstract submission', '2026-08-30', 'deadline'), ('Late poster submissions open', '2026-08-31', 'date'), ('Late poster submission', '2026-09-17', 'deadline'), ('Abstract acceptance notification', '2026-09-23', 'date'), ('Online registration', '2026-11-16', 'deadline')),
    'la-scs-2026': D(('Abstract submission', '2026-08-26', 'deadline')),
    'ascs-2025': D(('Extended abstract submission', '2025-10-11', 'deadline'), ('Late-breaking poster', '2025-10-15', 'deadline')),
    'afscs-2025': D(('Abstract submission', '2025-03-14', 'deadline')),
    'ascs-2024': D(('Abstract submission', '2024-08-05', 'deadline'), ('Late-breaking poster', '2024-08-22', 'deadline'), ('Workshop day', '2024-10-16', 'date'), ('Registration', '2024-10-16', 'deadline')),
}
G = 'https://drive.google.com/file/d/'
RES = {
    'scs-2024': [('Registration (ISMB 2024)', 'https://www.iscb.org/ismb2024/register'), ('SCS 2024 on iscb.org', 'https://www.iscb.org/scs2024/home')],
    'scs-2025': [('Programme booklet (Zenodo)', 'https://doi.org/10.5281/zenodo.16164729'), ('Registration (ISMB/ECCB 2025)', 'https://www.iscb.org/ismbeccb2025/register'), ('SCS 2025 on iscb.org', 'https://www.iscb.org/scs2025/home'), ('Sponsors (PDF)', 'https://iscbsc.org/wp-content/uploads/2025/04/SCS2025-Sponsors.pdf')],
    'scs-2026': [('Submit an abstract (EasyChair)', 'https://easychair.org/conferences/?conf=ismb2026'), ('Registration (ISMB 2026)', 'https://www.iscb.org/ismb2026/register'), ('Reviewer sign-up form', 'https://docs.google.com/forms/d/e/1FAIpQLSeWtmsFXDLoTzLlVQm8TRSf6Ge5D0bT7vXkZRyUif0fstp8CQ/viewform'), ('Sponsorship brochure', G + '1tgWB2oAn6I_TBkxpbmn6NKKUJRTUns08/view'), ('SCS 2026 on iscb.org', 'https://www.iscb.org/scs2026')],
    'escs-2024': [('Register (ESCS 2024)', 'https://www.iscb.org/cms_addon/registration_conference/escs2024'), ('Submit an abstract (form)', 'https://forms.gle/krbggRdVQ6byg2cw7'), ('Programme (PDF)', 'https://iscbsc.org/wp-content/uploads/2024/07/ESCS_2024_Program.pdf'), ('ECCB 2024', 'https://eccb2024.fi/')],
    'escs-2026': [('Call for abstracts (EasyChair)', 'https://easychair.org/cfp/ECCB2026'), ('Submit an abstract', 'https://easychair.org/conferences/?conf=eccb2026'), ('Registration process (ECCB 2026)', 'https://eccb2026.org/registration-process'), ('ECCB 2026', 'https://eccb2026.org/')],
    'ascs-2024': [('Submit an abstract (EasyChair)', 'https://easychair.org/my/conference?conf=apbjc2024'), ('Registration (APBJC 2024)', 'https://www.apbjc.asia/registration.html'), ('Sponsorship brochure (PDF)', 'https://iscbsc.org/wp-content/uploads/2024/08/ASCS2024_Sponsorship_brochure.pdf'), ('Venue: Hotel Collective', 'https://hotelcollective.jp/en/'), ('APBJC 2024', 'https://www.apbjc.asia/')],
    'ascs-2025': [('Programme booklet (Zenodo)', 'https://zenodo.org/records/17846921'), ('Submit an abstract (EasyChair)', 'https://easychair.org/my/conference?conf=giwxxxiviscbasiaviii0'), ('Register for GIW ISCB-Asia and ASCS', 'https://www.iscb.org/asia2025/register'), ('Register for ASCS only', 'https://www.iscb.org/cms_addon/registration_conference/ascs2025'), ('Sponsorship brochure', G + '1X75os9pIzzDQ9FMP1adb_69zPPi37fW9/view'), ('GIW ISCB-Asia 2025', 'https://www.iscb.org/asia2025/home')],
    'ascs-2026': [('Submit an abstract', 'https://www.iscb.org/application'), ('Register', 'https://transition.iscb.org/cms_addon/registration_conference/ascs2026'), ('Visa information', 'https://giw2026.ksbi.or.kr/visa-information'), ('Venue map: Yonsei University', 'https://maps.app.goo.gl/ajNDqHaZzxoiJeEo8'), ('Venue map: The Grand Ball Room', 'https://maps.app.goo.gl/aqVMD2GDkmUieowi6'), ('Sponsorship brochure', G + '1FTtW-UcThdufvMl9MwywGC8hEHb-1EqN/view'), ('BIOINFO/GIW ISCB-Asia 2026', 'https://giw2026.ksbi.or.kr/')],
    'afscs-2025': [('Submit an abstract (EasyChair)', 'https://easychair.org/conferences/?conf=iscbafrica2025'), ('Abstract submission tutorial', G + '1HP3ZcUuqbzJlGnrS4WWsaosFMfvrB5_D/view'), ('Registration (ISCB Africa 2025)', 'https://www.iscb.org/africa2025/register'), ('Programme', G + '1M26iPqa1Mk5n4aDMKGmVUir5OBgjQSNi/view'), ('Venue: Lagoon Beach Hotel', 'https://www.lagoonbeachhotel.co.za/')],
    'la-scs-2024': [('Register (LA-SCS 2024)', 'https://www.iscb.org/cms_addon/registration_conference/latam2024'), ('Sponsorship brochure (PDF)', 'https://iscbsc.org/wp-content/uploads/2024/09/Sponsorship_brochure.pdf')],
    'la-scs-2026': [('Submit an abstract', 'https://www.iscb.org/latam2026/call-for-submissions/oral-poster-presentations'), ('Register in person', 'https://www.iscb.org/latam2026/register'), ('Register online', 'https://transition.iscb.org/cms_addon/registration_conference/lascs2026')],
}
SOC = {
    'scs-2024': [('Instagram @scs2024_', 'https://www.instagram.com/scs2024_/'), ('X @iscb_scs', 'https://x.com/iscb_scs')],
    'scs-2025': [('Instagram @iscb_scs', 'https://www.instagram.com/iscb_scs'), ('X @iscb_scs', 'https://x.com/iscb_scs'), ('Bluesky @iscb-scs', 'https://bsky.app/profile/iscb-scs.bsky.social'), ('LinkedIn SCS', 'https://www.linkedin.com/company/iscb-scs/')],
    'scs-2026': [('Instagram @iscb_scs', 'https://www.instagram.com/iscb_scs'), ('X @iscb_scs', 'https://x.com/iscb_scs'), ('Bluesky @iscb-scs', 'https://bsky.app/profile/iscb-scs.bsky.social'), ('LinkedIn SCS', 'https://www.linkedin.com/company/iscb-scs/')],
    'escs-2026': [('X @iscb_escs', 'https://x.com/iscb_escs'), ('LinkedIn ESCS', 'https://www.linkedin.com/company/iscb-escs/')],
    'ascs-2024': [('Instagram @iscb_ascs_', 'https://www.instagram.com/iscb_ascs_/'), ('X @iscb_ascs', 'https://x.com/iscb_ascs'), ('LinkedIn ASCS', 'https://www.linkedin.com/company/iscb-ascs/')],
    'ascs-2025': [('Instagram @iscb_ascs_', 'https://www.instagram.com/iscb_ascs_/'), ('X @iscb_ascs', 'https://x.com/iscb_ascs'), ('LinkedIn ASCS', 'https://www.linkedin.com/company/iscb-ascs/')],
    'ascs-2026': [('Instagram @iscb_ascs_', 'https://www.instagram.com/iscb_ascs_/'), ('X @iscb_ascs', 'https://x.com/iscb_ascs'), ('LinkedIn ASCS', 'https://www.linkedin.com/company/iscb-ascs/')],
    'afscs-2025': [('X @iscb_afscs', 'https://x.com/iscb_afscs'), ('LinkedIn AfSCS', 'https://www.linkedin.com/company/iscb-afscs/'), ('Instagram @iscb_afscs', 'https://www.instagram.com/iscb_afscs/')],
    'la-scs-2024': [('X @IscbLascs', 'https://x.com/IscbLascs'), ('Facebook lascs2024', 'https://www.facebook.com/lascs2024'), ('Instagram lascs2024', 'https://www.instagram.com/lascs2024/'), ('LinkedIn LA-SCS', 'https://www.linkedin.com/company/lascs/')],
    'la-scs-2026': [('X @IscbLascs', 'https://x.com/IscbLascs'), ('Instagram lascs2026', 'https://www.instagram.com/lascs2026/'), ('LinkedIn LA-SCS', 'https://www.linkedin.com/in/la-scs-iscb-sc-b6aaa531a')],
    'la-scs-2023': [('X @IscbLascs', 'https://twitter.com/IscbLascs')],
}
L = lambda xs: [{'label': a, 'url': b} for a, b in xs]

for slug, post in POST.items():
    fm, old = read(slug)
    body = new_body(post, cut=slug not in ('ascs-2025', 'afscs-2025'))
    if slug == 'scs-2023':
        body += "\n\nThe symposium's own website (scs2023.iscbsc.org) is no longer online."
    fm['deadlines'] = DEADLINES.get(slug, [])
    fm['resources'] = L(RES.get(slug, []))
    fm['social'] = L(SOC.get(slug, []))
    fm.setdefault('conferenceDates', None)
    if slug == 'la-scs-2023':
        fm.update({'date': '2023-11-10', 'dateNote': None, 'format': 'Virtual'})
        body = ('The 5th Latin American Student Council Symposium (LA-SCS) was held virtually on 10 November 2023, organised by co-chairs Rafael Puche and Cleidy Osorio. '
                'Questions went to lascs@iscbsc.org. Details were published on the symposium website, lascs2023.iscbsc.org.')
        fm['contact'] = 'lascs@iscbsc.org'
        fm['sourcePost'] = 'https://lascs2023.iscbsc.org/'
    if slug == 'scs-2024':
        fm.update({'date': '2024-07-12', 'place': 'Montréal, Canada', 'contact': 'iscb.scs@gmail.com'})
        body = ('The 20th-century tradition continues: ' if False else '') + body
        body = ('The Student Council Symposium 2024 took place on 12 July 2024 in Montréal, Canada, before ISMB 2024. Organising chairs: Ana Castillo and Miguel Fernandez.\n\n' + body)
    if slug == 'scs-2026':
        fm['contact'] = 'scs@iscbsc.org'  # printed on the symposium banner and contact section
    if slug == 'escs-2024':
        body = body + '\n\nThe January 2024 newsletter gave 16 September as a preliminary date; the event page gave 17 September 2024.'
    write(slug, fm, body)

# New events -------------------------------------------------------------
base = {'title': '', 'series': '', 'year': 0, 'edition': None, 'date': None, 'dateNote': None, 'venue': None, 'place': None, 'format': None, 'hero': None,
        'website': None, 'contact': None, 'deadlines': [], 'resources': [], 'social': [], 'conferenceDates': None, 'gallery': [], 'sourcePost': ''}
def new_event(slug, **kw):
    fm = dict(base); fm.update(kw); write(slug, fm, kw.pop('_body', '') if False else NEWBODY[slug])
NEWBODY = {
 'ascs-2023': 'The 2nd Asian Student Council Symposium was held virtually on 25 November 2023. Its own website, ascs2023.iscbsc.org, is still online.',
 'scs-2027': 'The ISMB/ECCB 2027 conference page lists the Student Council Symposium among its in-person offerings. No separate date, call or programme has been published yet; the dates shown are those of the conference.',
 'afscs-2027': 'The ISCB Africa ASBCB Conference 2027 page lists the Student Council Symposium among its in-person offerings. No separate date, call or programme has been published yet; the dates shown are those of the conference.',
}
new_event('ascs-2023', title='ASCS 2023', series='ASCS', year=2023, edition='2nd', date='2023-11-25', format='Virtual', website='https://ascs2023.iscbsc.org/', sourcePost='https://ascs2023.iscbsc.org/')
new_event('scs-2027', title='SCS 2027', series='SCS', year=2027, place='Copenhagen, Denmark', website='https://www.iscb.org/ismbeccb2027',
          conferenceDates={'name': 'ISMB/ECCB 2027', 'start': '2027-07-18', 'end': '2027-07-22'}, sourcePost='https://www.iscb.org/ismbeccb2027',
          resources=L([('ISMB/ECCB 2027 conference page', 'https://www.iscb.org/ismbeccb2027')]))
new_event('afscs-2027', title='AfSCS 2027', series='AfSCS', year=2027, place='Hammamet, Tunisia', website='https://www.iscb.org/africa2027/home',
          conferenceDates={'name': 'ISCB Africa ASBCB Conference 2027', 'start': '2027-05-04', 'end': '2027-05-07'}, sourcePost='https://www.iscb.org/africa2027/home',
          resources=L([('ISCB Africa ASBCB 2027 conference page', 'https://www.iscb.org/africa2027/home')]))

# Conferences ------------------------------------------------------------
gap = json.load(open(f'{ROOT}/scrape/gap-sources.json'))['2_events_2027']['conferences']
SLUG = ['psb-2027', 'iscb-uk-2027', 'iscb-africa-2027', 'recomb-2027', 'glbio-2027', 'ismb-eccb-2027', 'apbjc-2027']
CLEAN = {'PSB 2027': 'PSB 2027', 'ISCB-UK 2027: Biology in the Age of AI': 'ISCB-UK 2027: Biology in the Age of AI',
         'RECOMB 2027 (not ISCB-run; listed on iscb.org)': 'RECOMB 2027', 'GLBIO 2027 (Great Lakes Bioinformatics)': 'GLBIO 2027 (Great Lakes Bioinformatics)',
         'ISMB/ECCB 2027 (35th ISMB, 26th ECCB)': 'ISMB/ECCB 2027 (35th ISMB, 26th ECCB)', 'APBJC 2027 (Asia & Pacific Bioinformatics Joint Conference)': 'APBJC 2027 (Asia & Pacific Bioinformatics Joint Conference)'}
for slug, c in zip(SLUG, gap):
    s, e = c['dates'].split('/')
    student = None
    deadlines = []
    if slug == 'iscb-uk-2027':
        student = 'The programme includes a student-led symposium, on the morning of 20 April 2027, led by the UK Regional Student Group. Student symposium abstracts are submitted through EasyChair.'
        deadlines = [{'label': 'Student symposium abstract submission', 'date': '2027-02-16', 'url': 'https://easychair.org/cfp/iscbuk2027'}]
    if slug in ('ismb-eccb-2027', 'iscb-africa-2027'):
        student = 'The conference page lists the Student Council Symposium among its in-person offerings.'
    out = {'name': CLEAN.get(c['name'], c['name']), 'start': s, 'end': e, 'place': c['place'], 'url': c['url'], 'student': student, 'deadlines': deadlines,
           'note': {'psb-2027': None, 'glbio-2027': 'Conference page: 24 to 27 May (the iscb.org table prints the end date with a typo).', 'recomb-2027': 'Not run by ISCB; listed on iscb.org.',
                    'apbjc-2027': 'Paper deadline 3 May 2027; notification 7 June 2027.'}.get(slug),
           'source': c.get('also') or c['url']}
    json.dump(out, open(f'{C}conferences/{slug}.json', 'w'), ensure_ascii=False, indent=2); open(f'{C}conferences/{slug}.json', 'a').write('\n')
print('ok')
