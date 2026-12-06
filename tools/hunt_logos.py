"""Find a logo for every RSG whose website is safe to visit, and store it small.

python3 -I tools/hunt_logos.py     (network; needs Pillow)

Candidates per site, best first: the logo found by the research pass, <img> tags
whose src/alt/class/id mention "logo" (header first), apple-touch-icon, og:image,
link rel=icon of at least 64 px. Never used: compromised or unrelated sites,
search-engine images, guesses. SVG is sanitised; white-on-transparent logos are
flagged `logoOnDark` so the UI puts them on a navy tile.
"""
import io, json, os, re, shutil, sys, urllib.request, urllib.parse
from html.parser import HTMLParser
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RS = f'{ROOT}/src/content/rsgs'
OUT = f'{ROOT}/public/images/rsgs'
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36', 'Accept': '*/*'}
research = {r['slug']: r for r in json.load(open(f'{ROOT}/scrape/rsg-sites.json'))}
UNSAFE = {'dead', 'placeholder', 'compromised'}


def get(url, limit=3_000_000):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(limit), r.geturl(), r.headers.get('content-type', '')


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.c, self.in_header = [], 0
    def handle_starttag(self, t, a):
        a = {k: (v or '') for k, v in a}
        if t in ('header', 'nav'):
            self.in_header += 1
        if t == 'img':
            src = a.get('src') or a.get('data-src') or ''
            blob = ' '.join([src, a.get('alt', ''), a.get('class', ''), a.get('id', '')]).lower()
            if src and 'logo' in blob and 'iscb' not in a.get('alt', '').lower().split('student')[0][:0]:
                self.c.append((0 if self.in_header else 1, src))
        if t == 'link':
            rel = a.get('rel', '').lower()
            if 'apple-touch-icon' in rel:
                self.c.append((2, a.get('href', '')))
            elif 'icon' in rel:
                sz = re.match(r'(\d+)', a.get('sizes', ''))
                if (sz and int(sz.group(1)) >= 64) or a.get('href', '').endswith('.svg'):
                    self.c.append((4, a.get('href', '')))
        if t == 'meta' and a.get('property') == 'og:image':
            self.c.append((3, a.get('content', '')))
    def handle_endtag(self, t):
        if t in ('header', 'nav'):
            self.in_header = max(0, self.in_header - 1)


def sanitize_svg(b):
    s = b.decode('utf-8', 'ignore')
    s = re.sub(r'<script.*?</script>|<foreignObject.*?</foreignObject>|<!--.*?-->', '', s, flags=re.S | re.I)
    s = re.sub(r'\son\w+\s*=\s*("[^"]*"|\'[^\']*\')', '', s, flags=re.I)
    s = re.sub(r'(xlink:)?href\s*=\s*"(?!#)[^"]*"', '', s, flags=re.I)
    return s


def svg_info(s):
    m = re.search(r'viewBox\s*=\s*"([\d.\s,-]+)"', s)
    w = h = 0
    if m:
        p = [float(x) for x in re.split(r'[\s,]+', m.group(1).strip())]
        w, h = p[2], p[3]
    fills = re.findall(r'(?:fill|stop-color)\s*[:=]\s*["\']?(#[0-9a-fA-F]{3,6}|white|black|none|currentColor)', s)
    colored = [f.lower() for f in fills if f.lower() not in ('none',)]
    white = colored and all(f in ('#fff', '#ffffff', 'white') for f in colored)
    return w, h, bool(white)


def raster(b):
    im = Image.open(io.BytesIO(b))
    im.load()
    im = im.convert('RGBA')
    w, h = im.size
    px = [p for p in im.getdata() if p[3] > 128]
    lum = (sum(0.299 * r + 0.587 * g + 0.114 * bl for r, g, bl, a in px) / len(px) / 255) if px else 0.5
    opaque_share = len(px) / (w * h)
    return im, w, h, lum, opaque_share


# Looked at by hand and rejected: the generic Student Council / ISCB logos, a photo, a stock DNA icon,
# the WordPress.com logo and a pride-themed variant. They are not the group's own mark.
REJECT = ('iscb_student_logo', 'iscb_logo', 'dsc-0144', 'cropped-biotechnology', 'wpcom-gray', 'logo-lgtbq', 'wordpress.com', 'wp.com', 'sfbi_logo', 'dsc-0')


def evaluate(url):
    if any(x in url.lower() for x in REJECT):
        return None
    b, final, ctype = get(url)
    if b[:5].lower() == b'<?xml' or b'<svg' in b[:2000].lower():
        s = sanitize_svg(b)
        w, h, white = svg_info(s)
        if w and (w / h > 3 or h / w > 3):
            return None
        if len(s) > 200_000:
            return None
        return {'kind': 'svg', 'data': s, 'onDark': white}
    im, w, h, lum, share = raster(b)
    if max(w, h) < 64 or w / h > 3 or h / w > 3:
        return None
    # a solid white or near-white opaque banner is not a logo tile; transparent + white = onDark
    onDark = lum > 0.88 and share < 0.9
    return {'kind': 'raster', 'im': im, 'onDark': onDark}


def save(slug, ev):
    for old in os.listdir(OUT):
        if old.rsplit('.', 1)[0] == slug:
            os.remove(f'{OUT}/{old}')
    if ev['kind'] == 'svg':
        open(f'{OUT}/{slug}.svg', 'w').write(ev['data'])
        return f'/images/rsgs/{slug}.svg'
    im = ev['im']
    im.thumbnail((160, 160))
    has_alpha = im.getchannel('A').getextrema()[0] < 250
    if has_alpha:
        im.save(f'{OUT}/{slug}.png', optimize=True)
        return f'/images/rsgs/{slug}.png'
    im.convert('RGB').save(f'{OUT}/{slug}.jpg', quality=82, optimize=True)
    return f'/images/rsgs/{slug}.jpg'


os.makedirs(OUT, exist_ok=True)
log = {}
for f in sorted(os.listdir(RS)):
    slug = f[:-5]
    d = json.load(open(f'{RS}/{f}'))
    res = research.get(slug, {})
    chosen = None
    if slug == 'turkey':
        src = '/Users/bogrum/workspace/my_projects/rsg-website-stuff/website/public/logo/rsgturkey_logo_144.png'
        im, w, h, lum, share = raster(open(src, 'rb').read())
        chosen = ({'kind': 'raster', 'im': im, 'onDark': False}, 'https://rsg-turkiye.iscbsc.org/ (own logo file)')
    elif d.get('websiteLink') and (res.get('status') not in UNSAFE):
        cands = []
        if res.get('logo'):
            cands.append((0, res['logo']))
        try:
            html, base, _ = get(d['websiteLink'])
            p = P(); p.feed(html.decode('utf-8', 'ignore'))
            for pri, href in sorted(p.c):
                if href and not href.startswith('data:'):
                    cands.append((pri, urllib.parse.urljoin(base, href)))
        except Exception as e:
            log[slug] = f'site fetch failed: {e}'
        seen = set()
        for pri, u in cands:
            if u in seen:
                continue
            seen.add(u)
            try:
                ev = evaluate(u)
            except Exception:
                continue
            if ev:
                chosen = (ev, u)
                break
    if chosen:
        ev, u = chosen
        d['logo'] = save(slug, ev)
        d['logoSource'] = u
        d['logoOnDark'] = ev['onDark']
        log[slug] = f"{d['logo']} on-dark={ev['onDark']} <- {u[:90]}"
    else:
        for old in os.listdir(OUT):
            if old.rsplit('.', 1)[0] == slug:
                os.remove(f'{OUT}/{old}')
        d['logo'], d['logoSource'], d['logoOnDark'] = None, None, False
        log.setdefault(slug, 'no logo found')
    json.dump(d, open(f'{RS}/{f}', 'w'), ensure_ascii=False, indent=2)
    open(f'{RS}/{f}', 'a').write('\n')
for k, v in log.items():
    print(k, '|', v)
print('with logo:', sum(1 for f in os.listdir(RS) if json.load(open(f'{RS}/{f}'))['logo']), 'of', len(os.listdir(RS)))
