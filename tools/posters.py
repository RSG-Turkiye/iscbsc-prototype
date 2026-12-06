"""Attach RSG event posters and banners (from each group's own site, per scrape/gap-sources.json section 4)
to the matching RSG events. Posters only: RSG-Japan's photos show identifiable people and are not used.

python3 tools/posters.py      (network; Pillow)
"""
import io, json, os, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = f'{ROOT}/src/content/rsg-events/'
P = f'{ROOT}/public/images/rsg-events/'
# (rsg, start date) -> (image url, description)
POSTERS = [
    ('belgium', '2026-11-25', 'https://rsg-belgium.org/images/poster/2026-11-25-beerformatics-leuven-speakers.webp', 'Poster introducing the four speakers of Beerformatics on 25 November 2026 in Leuven'),
    ('india', '2026-03-16', 'https://rsg-india.iscbsc.org/wp-content/uploads/2026/03/hackfest_telangana.jpeg', 'Poster of the MedFusion Hackfest, 16 to 18 March 2026'),
    ('india', '2025-12-05', 'https://rsg-india.iscbsc.org/wp-content/uploads/2025/12/iitbhu1.jpeg', 'Poster: Transforming Healthcare with AI-Driven Drug Discovery, 5 to 9 December 2025'),
    ('iran', '2026-10-24', 'https://rsgiran.com/wp-content/uploads/2026/10/39-scaled.jpg', 'Poster of the 39th Journal Club, 24 October 2026'),
    ('iran', '2026-12-10', 'https://rsgiran.com/wp-content/uploads/2026/12/CBTB_CiteGeist.jpg', 'Image for the first CBTB session, CiteGeist, 10 December 2026'),
    ('argentina', '2025-10-09', 'https://rsg-argentina.netlify.app/talk/10sajib/featured_hue2377431d3738dfc6559fc0d25d6c181_615391_720x0_resize_q90_lanczos.jpg', '10th Argentine Symposium of Young Bioinformatics Researchers (10SAJIB)'),
    ('spain', '2026-11-11', 'https://www.rsg-spain.iscbsc.org/wp-content/uploads/2026/03/Banner-2026-Version-estrecha.png', 'Banner of the XI ISCB-SC RSG-Spain Student Symposium'),
]
for rsg, start, url, alt in POSTERS:
    hit = None
    for f in os.listdir(C):
        d = json.load(open(C + f))
        if d['rsg'] == rsg and d['start'] == start:
            hit = (f, d); break
    if not hit:
        print('no event for', rsg, start); continue
    f, d = hit
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
        im = Image.open(io.BytesIO(raw)).convert('RGB')
    except Exception as e:
        print('skip', rsg, e); continue
    if im.width > 900:
        im = im.resize((900, round(im.height * 900 / im.width)))
    out = f'{rsg}-{start}.jpg'
    im.save(P + out, quality=82, optimize=True)
    d.update({'image': '/images/rsg-events/' + out, 'imageAlt': alt, 'imageWidth': im.width, 'imageHeight': im.height, 'imageSource': url})
    json.dump(d, open(C + f, 'w'), ensure_ascii=False, indent=2); open(C + f, 'a').write('\n')
    print('ok', f, im.size)
