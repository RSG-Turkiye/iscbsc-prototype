"""Add the published bios of the executive team, the earlier executive team and the web-team call (round 9).

python3 -I tools/people_bios.py
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_people import text
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = f'{ROOT}/src/content/'
P = f'{ROOT}/public/images/'
M = f'{ROOT}/scrape/media/'


def bio(post):
    h = open(f'{ROOT}/scrape/html/{post}.html').read().split('Skip to content', 1)[-1]
    lines = [l for l in text(h) if not l.startswith('{IMG') and not re.match(r'^\[http', l)]
    # section order on the person pages: title, motivation paragraph(s), "Affiliations" + lines, "About" + paragraphs, "Post navigation"
    out = {'motivation': [], 'about': []}
    mode = None
    for l in lines:
        if l == 'Affiliations' or l == 'Affiliation':
            mode = 'aff'; continue
        if l == 'About':
            mode = 'about'; continue
        if l.startswith('Post navigation') or l.startswith('Copyright'):
            break
        if mode is None and len(l) > 120:
            out['motivation'].append(l)
        elif mode == 'about' and len(l) > 40:
            out['about'].append(l)
    return out


MAP = {'pradeep': 'pradeep-eranti', 'ana': 'ana-castillo-orozco', 'wim': 'wim-cuypers', 'gabriel-j-olguin-orellana': 'gabriel-olguin-orellana'}
for post, pid in MAP.items():
    b = bio(post)
    md = ''
    if b['motivation']:
        md += '**Why I joined the Student Council**\n\n' + '\n\n'.join(b['motivation']) + '\n\n'
    if b['about']:
        md += '**About**\n\n' + '\n\n'.join(b['about'])
    p = f'{C}people/{pid}.json'
    d = json.load(open(p)); d['bio'] = md.strip() or None; d.setdefault('pastTitle', None)
    json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')
    print(pid, len(md))

PAST = [('r-gonzalo-parra', 'R. Gonzalo Parra', 'gonza', 'Vice chair', 'Barcelona Supercomputing Center, Barcelona, Spain', '2023_04_gonza.png'),
        ('wisdom-akurugu', 'Wisdom Akurugu', 'wisdom', 'Diversity & inclusion chair', 'University of Cape Town, South Africa', '2023_04_wisdom-1.png'),
        ('yesid-cuesta-astroz', 'Yesid Cuesta-Astroz', 'ana-copy', 'Treasurer', 'Colombian Institute of Tropical Medicine in Medellín, Colombia', '2023_04_yesid.png')]
for pid, name, post, title, aff, photo in PAST:
    b = bio(post)
    md = ''
    if b['motivation']:
        md += '**Why I joined the Student Council**\n\n' + '\n\n'.join(b['motivation']) + '\n\n'
    if b['about']:
        md += '**About**\n\n' + '\n\n'.join(b['about'])
    im = Image.open(M + photo).convert('RGBA'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3]); bg.thumbnail((400, 400))
    bg.save(P + f'people-{pid}.jpg', quality=82, optimize=True)
    json.dump({'name': name, 'affiliation': aff, 'photo': f'/images/people-{pid}.jpg', 'executiveTitle': None, 'executiveOrder': None, 'bio': md.strip() or None, 'pastTitle': title},
              open(f'{C}people/{pid}.json', 'w'), ensure_ascii=False, indent=2)
    open(f'{C}people/{pid}.json', 'a').write('\n')

# Web team call, as published (the old text names WordPress; it is kept as published and labelled by the page)
p = f'{C}committees/web.json'
d = json.load(open(p))
d['call'] = ('We are looking for new members to participate in developing the next generation of the main Student Council website (iscbsc.org). '
             'If you have experience with web development, or you are interested in learning, and want to help the Student Council and RSGs maintain their websites and email servers, please join us!')
d['openSlots'] = None
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')
for c in os.listdir(f'{C}committees'):
    pp = f'{C}committees/{c}'
    dd = json.load(open(pp)); dd.setdefault('call', None)
    json.dump(dd, open(pp, 'w'), ensure_ascii=False, indent=2); open(pp, 'a').write('\n')

# Testimonials from the old home page
os.makedirs(f'{C}testimonials', exist_ok=True)
T = [('wim-cuypers', 'wim-cuypers', 'Secretary, Web team', 0,
      'Working with the ISCB Student Council has been a truly rewarding experience for me. As part of the web team, I’ve had the privilege to interact with a fantastic community of individuals who share a common passion for advancing the fields of Bioinformatics and Computational Biology. Being part of the ISCBSC feels like being part of a global family, where everyone is supportive and committed to building a stronger community.'),
     ('pradeep-eranti', 'pradeep-eranti', 'Chair', 1, 'Working with Wim has been an awesome experience!!')]
for slug, person, role, order, quote in T:
    json.dump({'quote': quote, 'person': person, 'role': role, 'order': order}, open(f'{C}testimonials/{slug}.json', 'w'), ensure_ascii=False, indent=2)
    open(f'{C}testimonials/{slug}.json', 'a').write('\n')
