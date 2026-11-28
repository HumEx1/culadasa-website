"""Make each certified teacher's personal link to the profile form (docs/TEACHER_PROFILES_PLAN.md).

Usage:  python3 tools/make_teacher_links.py <output.csv> [base URL]

Writes name, slug, code and link for every real teacher in redesign/data/teachers.json. The codes are private: keep the
file with the group's logins (the shared Google Sheet), never in this repository. Running it again keeps the codes of
teachers already in the output file, so links that were sent keep working.
"""
import csv, json, secrets, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) < 2:
    sys.exit(__doc__)
out = pathlib.Path(sys.argv[1]).expanduser().resolve()
if ROOT in out.parents:
    sys.exit('The codes are private: write the file outside the repository.')
base = (sys.argv[2] if len(sys.argv) > 2 else 'https://humex1.github.io/culadasa-website/redesign-2/').rstrip('/') + '/'
teachers = [t for t in json.loads((ROOT / 'redesign/data/teachers.json').read_text())['teachers'] if t.get('profile') != 'sample' and not t.get('hidden')]
old = {}
if out.exists():
    with out.open(newline='') as f:
        old = {r['slug']: r['code'] for r in csv.DictReader(f)}
with out.open('w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['name', 'slug', 'code', 'link'])
    for t in teachers:
        code = old.get(t['slug']) or secrets.token_urlsafe(6)
        w.writerow([t['name'], t['slug'], code, f"{base}teachers/update/?teacher={t['slug']}&code={code}"])
print(f'{len(teachers)} links written to {out}')
