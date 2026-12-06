"""Pick real photographs and artwork from the scrape and the RSG-Turkiye site, resize them, and
write their metadata (gallery, podcast artwork, RSG event photos) into src/content.

python3 tools/prepare_images.py      (network for the RSG-Turkiye photos; needs Pillow)

Captions are never invented: symposium photos are captioned with the event title and place the data
already states; RSG-Turkiye photos keep the alt text from that site; podcast artwork is captioned with its episode.
"""
import io, json, os, re, urllib.request, glob
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = f'{ROOT}/scrape/media/'
P = f'{ROOT}/public/images/'
C = f'{ROOT}/src/content/'
for d in ('gallery', 'podcast', 'rsg-events', 'pages'):
    os.makedirs(P + d, exist_ok=True)


def save(img, path, maxw, q=80):
    img = img.convert('RGB')
    if img.width > maxw:
        img = img.resize((maxw, round(img.height * maxw / img.width)), Image.LANCZOS)
    img.save(path, quality=q, optimize=True, progressive=True)
    return img.width, img.height


def from_media(name, out, maxw=1400):
    return save(Image.open(M + name), P + out, maxw)


# 1. Symposium photo galleries (photos whose year the file or the photo itself states)
GALLERY = {
    'scs-2023': ['2025_04_IMG_20230723_175158-scaled.jpg'],
    'ascs-2024': ['2025_08_ASCS2024_1-scaled.jpg', '2025_08_ASCS2024_2-scaled.jpg'],
    'ascs-2025': ['2026_07_IMG_7621-scaled.jpg', '2026_07_lastday-scaled.jpg'],
}
for slug, files in GALLERY.items():
    p = f'{C}events/{slug}.md'
    text = open(p).read()
    title = re.search(r'^title: "(.*)"', text, re.M).group(1)
    place = re.search(r'^place: (?:"(.*)"|null)', text, re.M).group(1)
    items = []
    for i, f in enumerate(files, 1):
        out = f'gallery/{slug}-{i}.jpg'
        w, h = from_media(f, out)
        cap = f'{title}{", " + place if place else ""}'
        items.append({'src': '/images/' + out, 'alt': f'Participants at {cap}', 'caption': cap, 'width': w, 'height': h})
    text = re.sub(r'^gallery: .*\n', '', text, flags=re.M)
    text = text.replace('\nsourcePost:', '\ngallery: ' + json.dumps(items, ensure_ascii=False) + '\nsourcePost:', 1)
    open(p, 'w').write(text)

# 2. Podcast artwork, one per episode (each is that episode's own cover)
ART = {1: '2024_04_AnaConesa.png', 2: '2025_05_ab67656300005f1fec1de88ddd1bebd92fdb92cb.jpeg', 3: '2026_08_BioinfoBridges-featured-image.png',
       4: '2026_08_photo_5217959169984502637_x.jpg', 5: '2026_08_images.jpg', 6: '2026_08_photo_5217959169984502629_x.jpg',
       7: '2026_08_photo_5217959169984502639_x.jpg', 8: '2026_09_images.jpg', 9: '2026_09_output_still_image_0c846d18-a16b-40fb-a594-93d0e308ada3.jpg',
       10: '2026_09_ChatGPT-Image-10-сент.-2026-г.-21_36_09.png'}
for n, f in ART.items():
    out = f'podcast/episode-{n:02d}.jpg'
    save(Image.open(M + f), P + out, 480)
    p = f'{C}podcast/{n:02d}.json'
    d = json.load(open(p))
    d['image'] = '/images/' + out
    d['imageAlt'] = f'Artwork of Bioinfo Bridges episode {n}'
    json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')
save(Image.open(M + ART[3]), P + 'podcast/cover.jpg', 480)

# 3. Pages
from_media('2025_04_Version-25-APRIL.png', 'pages/internship-call-2025.jpg', 900)
from_media('2025_04_IMG_20230723_175158-scaled.jpg', 'pages/photo-scs-2023.jpg', 1400)
for slug in ('ascs-2024', 'ascs-2025', 'scs-2023'):
    pass

# 4. RSG-Turkiye event photos, with the alt text from that site (our own public data)
SRC = '/Users/bogrum/workspace/my_projects/rsg-website-stuff/website/src/content/events/'
# photos of people and rooms; posters and title cards are left out
KEEP = ['hackathon-docking-2025', 'hackathon-nfcore-2025', 'hackathon-nfcore-2026', 'meetup-bursa-2025', 'meetup-istanbul-2025', 'meetup-izmir-2025',
        'workshop-hibit-2025', 'workshop-nextflow-symposium-2024', 'workshop-ankapy-2019']
for eid in KEEP:
    d = json.load(open(f'{SRC}{eid}.json'))
    im = d['image']
    url = 'https://rsg-turkiye.iscbsc.org' + im['full']
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
    except Exception as e:
        print('skip', eid, e); continue
    out = f'rsg-events/{eid}.jpg'
    w, h = save(Image.open(io.BytesIO(raw)), P + out, 1100)
    p = f'{C}rsg-events/{eid}.json'
    r = json.load(open(p))
    r.update({'image': '/images/' + out, 'imageAlt': im['alt']['en'], 'imageWidth': w, 'imageHeight': h, 'imageSource': url})
    json.dump(r, open(p, 'w'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')
print('done')
