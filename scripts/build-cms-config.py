"""Generate public/admin/config.yml for Sveltia CMS from one compact spec.

python3 scripts/build-cms-config.py     then   node scripts/check-cms-config.mjs

Keep the field names equal to the Zod schema keys in src/content.config.ts; the check script fails when they drift.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = json.dumps


def f(name, widget='string', label=None, req=False, **kw):
    d = {'name': name, 'label': label or name, 'widget': widget, 'required': req}
    d.update(kw)
    return d


def yaml(v, ind=0):
    pad = '  ' * ind
    out = []
    if isinstance(v, dict):
        for k, x in v.items():
            if isinstance(x, (dict, list)) and x:
                out.append(f'{pad}{k}:')
                out.append(yaml(x, ind + 1))
            else:
                out.append(f'{pad}{k}: {Q(x) if not isinstance(x, (dict, list)) else ("[]" if isinstance(x, list) else "{}")}')
    elif isinstance(v, list):
        for x in v:
            if isinstance(x, dict):
                items = list(x.items())
                first = True
                for k, y in items:
                    prefix = f'{pad}- ' if first else f'{pad}  '
                    first = False
                    if isinstance(y, (dict, list)) and y:
                        out.append(f'{prefix}{k}:')
                        out.append(yaml(y, ind + 2 if False else ind + 2))
                    else:
                        out.append(f'{prefix}{k}: {Q(y)}')
            else:
                out.append(f'{pad}- {Q(x)}')
    return '\n'.join(out)


REGIONS = ['Africa', 'Asia-Pacific', 'Europe', 'Latin America', 'Middle East', 'North America']
SOCIAL = ['twitter', 'facebook', 'facebook_group', 'instagram', 'linkedin', 'youtube', 'github', 'slack', 'discord', 'telegram', 'whatsapp', 'whatsapp_channel', 'luma', 'linktree', 'kakaotalk', 'email', 'bluesky', 'twitch']
DAY = dict(widget='datetime', date_format='YYYY-MM-DD', time_format=False, format='YYYY-MM-DD', picker_utc=True)

def day(name, label=None, req=False):
    d = {'name': name, 'label': label or name, 'required': req}
    d.update(DAY)
    return d

collections = [
 {'name': 'rsgs', 'label': 'Regional Student Groups', 'label_singular': 'Regional Student Group', 'folder': 'src/content/rsgs', 'extension': 'json', 'format': 'json',
  'create': True, 'identifier_field': 'name', 'summary': '{{name}} ({{latestRecognised}})', 'media_folder': '/public/images/rsgs', 'public_folder': '/images/rsgs',
  'fields': [
    f('name', label='Name (RSG-Country)', req=True), f('country', hint='Leave empty for multi-country groups.'),
    f('region', 'select', req=True, options=REGIONS), f('website', hint='The address on the old directory. The site only links websiteLink below.'),
    f('contact', hint='Email address of the group.'), f('latestRecognised', 'number', label='Latest year of recognition', value_type='int', min=2000, max=2100),
    f('firstRecognised', 'number', label='First year of recognition (optional)', value_type='int', min=2000, max=2100),
    f('description', 'text'), f('founded', 'number', value_type='int'), f('hosts', 'list', label='Hosts and partners', field={'name': 'host', 'label': 'Host', 'widget': 'string'}),
    f('social', 'object', label='Social links', collapsed=True, fields=[f(k, hint='Full address (https://...) or mailto:...') for k in SOCIAL]),
    f('lastActivity', hint='YYYY, YYYY-MM or YYYY-MM-DD: latest dated activity on the group site.'),
    f('siteStatus', 'select', label='Website status', options=['live', 'redirects', 'dead', 'placeholder', 'compromised', 'no-website']),
    f('siteChecked', hint='YYYY-MM-DD the site was last checked.'),
    f('websiteLink', hint='The ONLY address the site links. Leave empty if the site is dead, a placeholder, compromised or redirects to an unrelated site.'),
    f('sources', 'list', field={'name': 'source', 'label': 'Source address', 'widget': 'string'}),
    f('logo', 'image', multiple=False), f('logoSource'), f('logoOnDark', 'boolean', label='Logo is white on transparent (show on navy)', default=False),
  ]},
 {'name': 'events', 'label': 'Symposia', 'label_singular': 'Symposium', 'folder': 'src/content/events', 'extension': 'md', 'format': 'frontmatter', 'create': True,
  'slug': '{{series}}-{{year}}', 'summary': '{{title}}', 'media_folder': '/public/images', 'public_folder': '/images',
  'fields': [
    f('title', req=True, hint='For example "SCS 2027".'), f('series', 'select', req=True, options=['SCS', 'ESCS', 'ASCS', 'AfSCS', 'LA-SCS']),
    f('year', 'number', req=True, value_type='int'), f('edition', hint='For example "23rd". Leave empty if not stated.'),
    day('date', 'Date (only if announced)'), f('dateNote', label='Date note', hint='Free text when only a month or a relation is known.'),
    f('venue'), f('place'), f('format'), f('hero', 'image', label='Banner image'), f('website'), f('contact'),
    f('deadlines', 'list', label='Key dates and deadlines', fields=[f('label', req=True), day('date', 'Date', req=True), f('type', 'select', options=['deadline', 'date'], default='deadline')]),
    f('people', 'list', label='Speakers and committees', fields=[f('group', req=True, hint='For example Keynote speakers, Panel, Organising committee'), f('name', req=True), f('detail'), f('talk')]),
    f('resources', 'list', label='Links and documents', fields=[f('label', req=True), f('url', req=True)]),
    f('social', 'list', label='Social accounts', fields=[f('label', req=True), f('url', req=True)]),
    f('conferenceDates', 'object', label='Conference this symposium accompanies', collapsed=True, fields=[f('name'), day('start', 'Start'), day('end', 'End')]),
    f('gallery', 'list', label='Photos', fields=[f('src', 'image', req=True), f('alt', req=True), f('caption', req=True), f('width', 'number', value_type='int'), f('height', 'number', value_type='int')]),
    f('sourcePost', label='Source address', req=True, hint='The page this text came from, or the event website.'),
    f('body', 'markdown', req=False),
  ]},
 {'name': 'rsg-events', 'label': 'RSG events', 'label_singular': 'RSG event', 'folder': 'src/content/rsg-events', 'extension': 'json', 'format': 'json', 'create': True,
  'identifier_field': 'title', 'summary': '{{title}} ({{start}})',
  'fields': [
    f('title', req=True), f('rsg', 'relation', label='Group', req=True, collection='rsgs', search_fields=['name'], value_field='{{slug}}', display_fields=['name']),
    f('type', 'select', options=['symposium', 'workshop', 'hackathon', 'meetup', 'webinar', 'other'], default='other'),
    f('start', req=True, hint='YYYY-MM-DD (or YYYY-MM when only the month is known).'), f('end', hint='YYYY-MM-DD, for multi-day events.'),
    f('precision', 'select', options=['day', 'month'], default='day'), f('when', req=True, label='Date as shown'), f('location'), f('description', 'text'),
    f('links', 'list', fields=[f('label', req=True), f('url', req=True)]), f('image', 'image', label='Photo'), f('imageAlt', label='Photo description'), f('imageWidth', 'number', value_type='int'), f('imageHeight', 'number', value_type='int'), f('imageSource', hint='Where the photo came from.'), f('source', hint='Where the facts came from.'),
  ]},
 {'name': 'people', 'label': 'People', 'label_singular': 'Person', 'folder': 'src/content/people', 'extension': 'json', 'format': 'json', 'create': True,
  'identifier_field': 'name', 'media_folder': '/public/images', 'public_folder': '/images',
  'fields': [f('name', req=True), f('affiliation'), f('photo', 'image'), f('executiveTitle', label='Executive Team title'), f('executiveOrder', 'number', value_type='int', hint='Display order on the Organisation page.'), f('bio', 'markdown'), f('pastTitle', label='Title in an earlier executive team')]},
 {'name': 'committees', 'label': 'Committees', 'label_singular': 'Committee', 'folder': 'src/content/committees', 'extension': 'json', 'format': 'json', 'create': True,
  'identifier_field': 'name',
  'fields': [
    f('name', req=True), f('order', 'number', req=True, value_type='int'), f('description', 'text'), f('contact'),
    f('chair', 'relation', label='Chair', collection='people', search_fields=['name'], value_field='{{slug}}', display_fields=['name']),
    f('chairOpen', 'boolean', label='Chair seat is open', default=False), f('openSlots', 'number', value_type='int', hint='Empty = not known.'),
    f('members', 'list', fields=[f('person', 'relation', req=True, collection='people', search_fields=['name'], value_field='{{slug}}', display_fields=['name']), f('role', req=True)]),
    f('note', 'text'), f('call', 'text', label='Call for new members'),
  ]},
 {'name': 'podcast', 'label': 'Podcast', 'label_singular': 'Episode', 'folder': 'src/content/podcast', 'extension': 'json', 'format': 'json', 'create': True,
  'identifier_field': 'title', 'summary': 'Episode {{episode}}: {{title}}',
  'fields': [
    f('episode', 'number', req=True, value_type='int'), f('sourceCode', hint='Season code as printed, e.g. S3.02.'), f('title'), f('spotify', req=True, label='Spotify address'),
    f('video'), f('date', hint='Only the real release date.'), f('summary', 'text', req=True), f('image', 'image', label='Episode artwork'), f('imageAlt'), f('sourcePost', label='Source address', req=True),
  ]},
 {'name': 'newsletters', 'label': 'Newsletters', 'label_singular': 'Newsletter', 'folder': 'src/content/newsletters', 'extension': 'json', 'format': 'json', 'create': True,
  'identifier_field': 'title', 'media_folder': '/public/images', 'public_folder': '/images',
  'fields': [f('title', req=True), f('month', req=True, hint='YYYY-MM'), f('link', hint='Address of the full newsletter.'), f('cover', 'image'), f('body', 'markdown'), f('sourcePost', label='Source address', req=True)]},
 {'name': 'opportunities', 'label': 'Opportunities', 'label_singular': 'Opportunity', 'folder': 'src/content/opportunities', 'extension': 'json', 'format': 'json', 'create': True,
  'identifier_field': 'title',
  'fields': [
    f('type', 'select', req=True, options=['position', 'internship', 'fellowship', 'call']), f('title', req=True), f('host', req=True), f('region', req=True, default='Global'),
    f('description', 'text', req=True), day('deadline', 'Deadline'), f('callIndex', 'number', label='Funding call number (0, 1, 2)', value_type='int', hint='Only for RSG funding calls: the deadline then comes from Facts.'),
    f('link', hint='Page address or /internal/path/'), f('linkLabel', default='Details'),
  ]},
 {'name': 'conferences', 'label': 'Conferences', 'label_singular': 'Conference', 'folder': 'src/content/conferences', 'extension': 'json', 'format': 'json', 'create': True, 'identifier_field': 'name',
  'fields': [
    f('name', req=True), day('start', 'Start', req=True), day('end', 'End', req=True), f('place'), f('url', req=True), f('student', 'text', label='Student programme or Student Council Symposium'),
    f('deadlines', 'list', fields=[f('label', req=True), day('date', 'Date', req=True), f('url')]), f('note', 'text'), f('source'),
  ]},
 {'name': 'talks', 'label': 'Talks (video channels)', 'label_singular': 'Channel', 'folder': 'src/content/talks', 'extension': 'json', 'format': 'json', 'create': True, 'identifier_field': 'channel',
  'fields': [
    f('channel', req=True), f('url', req=True, label='Channel address'), f('rsg', 'relation', label='RSG (empty for the Student Council)', collection='rsgs', search_fields=['name'], value_field='{{slug}}', display_fields=['name']),
    f('order', 'number', value_type='int'), f('videos', 'list', fields=[f('id', req=True, label='YouTube video id'), f('title', req=True), day('date', 'Upload date')]),
  ]},
 {'name': 'testimonials', 'label': 'Quotes from the team', 'label_singular': 'Quote', 'folder': 'src/content/testimonials', 'extension': 'json', 'format': 'json', 'create': True, 'identifier_field': 'person',
  'fields': [
    f('quote', 'text', req=True), f('person', 'relation', req=True, collection='people', search_fields=['name'], value_field='{{slug}}', display_fields=['name']), f('role', req=True), f('order', 'number', value_type='int'),
  ]},
 {'name': 'tasks', 'label': 'Volunteer tasks', 'label_singular': 'Task', 'folder': 'src/content/tasks', 'extension': 'json', 'format': 'json', 'create': True, 'identifier_field': 'title',
  'fields': [
    f('committee', req=True), f('title', req=True), f('what', 'text', req=True), f('skills', req=True), f('effort', 'select', req=True, options=['One-off', 'Recurring', 'Ongoing']),
    f('gap', 'text', req=True, hint='The gap in the site data this task comes from.'), f('order', 'number', req=True, value_type='int'),
  ]},
 {'name': 'pages', 'label': 'Page texts', 'label_singular': 'Page', 'folder': 'src/content/pages', 'extension': 'md', 'format': 'frontmatter', 'create': False, 'identifier_field': 'title',
  'media_folder': '/public/images', 'public_folder': '/images',
  'fields': [
    f('title', req=True), f('summary', 'list', field={'name': 'sentence', 'label': 'Sentence', 'widget': 'text'}), f('figure', 'image'), f('applyForm'), f('stale', 'text'), f('sourcePage', req=True), f('body', 'markdown'),
  ]},
 {'name': 'facts', 'label': 'Facts (Executive Team)', 'files': [{
    'name': 'facts', 'label': 'Facts the Executive Team supplies', 'file': 'src/data/facts.json', 'format': 'json',
    'fields': [
      f('renewal', 'object', fields=[day('deadline', 'Renewal deadline'), f('formUrl', label='Renewal form'), f('templateUrl', label='Renewal template')]),
      f('funding', 'object', fields=[
        f('calls', 'list', label='Funding calls', fields=[f('label', req=True), day('opens', 'Opens'), day('closes', 'Closes (deadline)'), day('decision', 'Decision')]),
        f('reimbursementRules', 'markdown'), f('feeRules', 'markdown'), f('maxPerEvent'), f('applicationFormUrl', label='Application form'), f('fellowshipCallUrl', label='Fellowship call'),
      ]),
      f('support', 'object', fields=[
        f('tiers', 'list', fields=[f('label', req=True), f('name'), f('amount'), f('benefits', 'text')]), f('contact'), f('brochureUrl', label='Brochure')]),
      f('forms', 'object', label='Google Forms and links', fields=[f(k) for k in ['addEvent', 'digest', 'mentoring', 'slack', 'mentorOffer', 'submitOpportunity']]),
      f('resources', 'object', fields=[f(k) for k in ['logoPsd', 'logoSvg', 'slideTemplate', 'posterTemplate']]),
      f('governance', 'object', fields=[f('nominationsCall', 'text'), f('bylawsUrl'), f('meetingNotesUrl'), f('annualReportsUrl')]),
    ]}]},
]

cfg = {
 # base_url: the sign-in helper in cms-auth/ (a Cloudflare Worker). Change it when the site moves accounts.
 'backend': {'name': 'github', 'repo': 'RSG-Turkiye/iscbsc-prototype', 'branch': 'main', 'base_url': 'https://iscbsc-cms-auth.turkey-rsg.workers.dev'},
 'publish_mode': 'editorial_workflow',
 # Don't write empty optional fields ("facebook": "") into the data files.
 'output': {'omit_empty_optional_fields': True},
 'media_folder': 'public/images/uploads', 'public_folder': '/images/uploads',
 'site_url': 'https://iscbsc-prototype.pages.dev', 'locale': 'en',
 'collections': collections,
}
header = '''# Generated by scripts/build-cms-config.py. Edit that file, not this one.
# Sign-in: see README ("Editing panel"). For the demo use a GitHub personal access token;
# for real use add `base_url:` under `backend:` pointing at the Sveltia CMS Auth worker on the Student Council's own Cloudflare account.
'''
out = header + yaml(cfg) + '\n'
open(f'{ROOT}/public/admin/config.yml', 'w').write(out)
print('wrote', len(out), 'bytes')
