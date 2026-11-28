"""Add the teachers' approved profile submissions to the site (docs/TEACHER_PROFILES_PLAN.md).

Usage:  python3 tools/import_teacher_profiles.py <submissions.csv> <codes.csv> [--photos <folder>] [--fix-light] [--look none|warm|mono]

- submissions.csv: the form's export (Tally > Responses > Download CSV), with only the rows the maintainers approved.
- codes.csv: the private file from tools/make_teacher_links.py (kept outside this repository).
- --photos: a folder of the photos already downloaded, named <slug>.jpg / .png. Without it the script tries to
  download each photo from the link in the export.

What it does: checks each row's code against the teacher's code; keeps the newest approved row per teacher; writes
only the fields teachers agreed to publish into redesign/data/teachers.json; saves each photo as a square 800 px JPEG
in redesign/assets/img/teachers/<slug>.jpg, centred on the face (tools/photo.py), with notes on
photos that look too small or blurred. The contact email for the maintainers and the code are never written; the email for students is. Then rebuild the site
(python3 tools/build_redesign.py 2) and check the teacher pages before pushing.

The column names below are the form's question labels; if the form's labels change, change them here too.
"""
import csv, json, sys, pathlib, re, io, argparse, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import photo

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLS = {   # the form's labels -> what they are
    'teacher': 'teacher', 'code': 'code',
    'Name as you would like it shown': 'name',
    'Photo': 'photo',
    'Bio (up to 150 words)': 'bio',
    'Website': 'website',
    'Other link 1': 'link1', 'Other link 2': 'link2', 'Other link 3': 'link3',
    'Town or region, country': 'place',
    'How you teach': 'teaches',
    'Languages you teach in': 'languages',
    'Email for students (published)': 'email',
    'I agree': 'consent', 'Untitled checkboxes field': 'consent',
    'Submitted at': 'when',
}

ap = argparse.ArgumentParser()
ap.add_argument('submissions'); ap.add_argument('codes'); ap.add_argument('--photos')
ap.add_argument('--fix-light', action='store_true', help='even out light and colour (off for now)')
ap.add_argument('--look', default='none', choices=['none', 'warm', 'mono'], help='a shared look for every photo (tools/photo.py)')
a = ap.parse_args()
codes = {r['slug']: r['code'] for r in csv.DictReader(open(a.codes, newline=''))}
data_p = ROOT / 'redesign/data/teachers.json'
data = json.loads(data_p.read_text())
by_slug = {t['slug']: t for t in data['teachers']}
rows = []
rd = csv.reader(open(a.submissions, newline='', encoding='utf-8-sig'))
head, n_link = [], 0
for h in next(rd):   # Tally's own column names (test export, 28 Nov 2026): "Other link", "Other link (2)", "Other link (3)",
    h = h.strip().rstrip(':')                 # and the consent checkbox comes out as "Untitled checkboxes field"
    if re.fullmatch(r'Other link(?: \(\d\))?', h):
        n_link += 1; h = f'Other link {n_link}'
    head.append(h)
for r in rd:
    x = {COLS[k]: (v or '').strip() for k, v in zip(head, r) if k in COLS}
    rows.append(x)
rows.sort(key=lambda x: x.get('when', ''))   # the newest approved row per teacher wins
latest = {}
for x in rows:
    slug = x.get('teacher', '')
    if slug not in by_slug:
        print(f'skipped: unknown teacher "{slug}"'); continue
    if codes.get(slug) != x.get('code'):
        print(f'skipped: wrong code for {slug}'); continue
    if not x.get('consent'):
        print(f'skipped: no consent from {slug}'); continue
    latest[slug] = x
img_dir = ROOT / 'redesign/assets/img/teachers'
img_dir.mkdir(parents=True, exist_ok=True)


def save_photo(slug, src):
    if a.photos:
        for ext in ('jpg', 'jpeg', 'png', 'webp'):
            f = pathlib.Path(a.photos) / f'{slug}.{ext}'
            if f.exists():
                im = f; break
        else:
            return None
    elif src:
        url = src.split(',')[0].strip()
        im = io.BytesIO(urllib.request.urlopen(url, timeout=60).read())
    else:
        return None
    notes = photo.process(im, img_dir / f'{slug}.jpg', a.look, a.fix_light)
    for n in notes:
        print(f'note: photo for {slug}: {n}')
    return f'assets/img/teachers/{slug}.jpg'


for slug, x in latest.items():
    t = by_slug[slug]
    if x.get('name'):
        t['name'] = x['name']
    bio = [p.strip() for p in re.split(r'\n\s*\n|\r\n\r\n', x.get('bio', '')) if p.strip()]
    if bio:
        if sum(len(p.split()) for p in bio) > 150:
            print(f'note: {slug} bio is over 150 words; check it before publishing')
        t['bio'] = bio
    for k in ('website', 'link1', 'link2', 'link3'):   # Tally's Link question accepted an email address in the test
        if x.get(k) and not re.match(r'https?://', x[k]):
            if re.match(r'[\w.-]+\.[a-z]{2,}(/|$)', x[k], re.I):
                x[k] = 'https://' + x[k]
            else:
                print(f'skipped: {slug} {k} is not a web address ({x[k]!r})'); x[k] = ''
    if x.get('email') and not re.fullmatch(r'[^@\s]+@[^@\s]+\.[a-z]{2,}', x['email'], re.I):
        print(f"skipped: {slug} email for students is not an email address ({x['email']!r})"); x['email'] = ''
    for k in ('website', 'place', 'teaches', 'languages', 'email'):
        if x.get(k):
            t[k] = x[k]
    links = [{'url': x[k]} for k in ('link1', 'link2', 'link3') if x.get(k)]
    if links:
        t['links'] = links
    if x.get('teaches'):   # the teacher's answer wins, so unticking Online takes them off the online filter
        t['online'] = 'online' in x['teaches'].lower()
    try:
        ph = save_photo(slug, x.get('photo', ''))
        if ph:
            t['photo'] = ph
    except Exception as e:
        print(f'note: photo for {slug} not saved ({e}); add it with --photos')
    t['profile'] = 'teacher'   # sent in by the teacher
    if t.get('place') and not t.get('lat'):
        print(f'note: {slug} has a place but no map position; add lat/lng to show them on the map')
data_p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
print(f'{len(latest)} profile(s) added to {data_p.relative_to(ROOT)}')
