# Plan: teachers send in their own profiles

Status: plan for the owner and the group to approve (28 Nov 2026). Nothing is built yet.

## The goal

Each certified teacher gets a link from the site owner. It opens a page where they enter or update their own profile:

- name as shown;
- bio;
- photo;
- website and other links;
- where they teach;
- whether they teach online or in person.

The profile appears on their page on the site once a maintainer has checked it.

## What shapes the design

- **The site is static.** It is plain files on GitHub Pages, with no server, so it cannot store uploads itself. A form service has to receive them.
- **The repository is public.** Teachers' private details (email address, anything they do not want shown) must never be in it. Only what they agree to publish goes into `redesign/data/teachers.json`.
- **"Private" can only mean unlisted on a static site.** The page is not in any menu, is marked `noindex`, and each teacher's link carries a code. Anyone who has the link could open the form, which is why every submission is checked by a person before it goes live.

## Options

| Option | For | Against |
|---|---|---|
| **Tally form, embedded on an unlisted page** (recommended) | Free. File uploads up to 10 MB per file on the free plan. Hidden fields filled from the link, so each teacher's link carries their name code. No account needed by teachers. Exports to CSV and Google Sheets. | Data sits in the group's Tally account (a third party). 10 MB photo limit. |
| Google Form | Free; the group may already use Google. | File uploads require the teacher to sign in with a Google account. |
| GitHub issue form | No third party beyond GitHub. | Teachers would need GitHub accounts, and submissions would be public. |
| Own small server (e.g. a Cloudflare Worker with storage) | Full control. | Code to build and maintain, which works against the "no single point of failure" aim. |

The Tally details come from Tally's own help pages, checked by web search on 28 Nov 2026, not by using the service: [file uploads](https://tally.so/help/file-uploads), [hidden fields](https://tally.so/help/hidden-fields), [FAQ on embeds](https://tally.so/help/faq). Test them on a free account before relying on them.

## How it would work (recommended option)

1. **Set up.** The group creates a Tally account under the group's shared email (see the brief §4), so no one person owns it. A maintainer builds the form; the fields are listed below.
2. **The page.** An unlisted page on the site, `teachers/update/` (`noindex`, not linked anywhere), embeds the form and explains in two sentences what will be published.
3. **The links.** The owner sends each teacher a link such as `…/teachers/update/?teacher=jane-doe&code=7f3k`. The page passes `teacher` and `code` to the form as hidden fields. The codes are kept with the logins in the group's Google Sheet, never in the repository.
4. **The teacher fills it in.** The form shows the current details where we have them, so the teacher only corrects.
5. **Review.** A maintainer checks each submission in Tally:
   - Does the code match the teacher?
   - Is the photo theirs to use?
   - Is the text fine to publish?
6. **Publishing.**
   - The maintainer exports the approved rows (CSV) and runs a small script, to be written: it adds the published fields to `redesign/data/teachers.json` and the photos to `redesign/assets/img/teachers/` (resized).
   - The site is then rebuilt and pushed. This can be done by Claude or by a volunteer.
7. **Updates later.** The same link works again; the newest approved submission wins.

## The form's fields

| Field | Published? | Notes |
|---|---|---|
| Name as you would like it shown | Yes | Prefilled from the site |
| Photo (JPG or PNG, up to 10 MB) | Yes | Square crop shown; the teacher confirms they may use it |
| Bio, up to 150 words | Yes | Plain text |
| Website | Yes | One link |
| Other links (up to 3: e.g. retreats, podcast, booking) | Yes | |
| Town or region, country | Yes | Shown on the page; used for the map and "Near me" once enough teachers fill it in |
| Teaches: online, in person, retreats | Yes | Turns the Teachers filters back on |
| Languages you teach in | Yes | |
| Email for students to contact you | Yes | Optional. Shown on the teacher's page as a link written out by script, so simple address harvesters miss it |
| Contact email for the maintainers | **No** | Only so a maintainer can ask a question; never published, never in the repository |
| Consent | — | "I agree that the details above, except my contact email, may be published on culadasa.com, and I can ask for them to be changed or removed at any time." |
| Hidden: `teacher`, `code` | No | From the link |

## What the group needs to decide

1. Use Tally, or another option above.
2. Who reviews submissions; two people are suggested, so nobody is a single point of failure.
3. The consent wording above.
4. Whether teachers' photos and bios can be edited for length before publishing, or only approved or returned.

## Effort

| Step | Who | Time |
|---|---|---|
| Tally account and form | Maintainer (Claude can draft the form) | 1 hour |
| Unlisted page and link codes | Claude | 1 hour |
| Import script and photo resizing | Claude | 2 hours |
| Sending links to 48 teachers | Owner | 1 hour |
| Reviewing and publishing | Two maintainers | 10–15 minutes per teacher |

## Built (28 Nov 2026)

- **The unlisted page.** `teachers/update/` is not in any menu or link and is `noindex`.
  - With a teacher's link, it shows what the site has for them now and the form.
  - Until the form exists, it says "The form is not connected yet".
  - Set the form's ID in `TALLY_FORM_ID` near the top of `tools/build_redesign.py` and rebuild.
- **The links.** `tools/make_teacher_links.py <file outside the repository>` writes each teacher's personal link and code. Running it again keeps existing codes. It refuses to write inside the repository.
- **The import.**
  - `tools/import_teacher_profiles.py <export.csv> <codes.csv> [--photos <folder>]` checks each row's code and consent, and keeps the newest row per teacher.
  - It writes only the published fields to `redesign/data/teachers.json`, and saves photos as 800 px squares in `redesign/assets/img/teachers/`.
  - It never writes the contact email or the code. It was tested with a made-up submission, including a wrong code, and the test was undone.
- **Profile pages** now also show the teacher's other links and languages.

### The form, as the import script expects it (Tally)

Hidden fields: `teacher`, `code`, `name`. Questions, with these exact labels:

| Label | Type | Required |
|---|---|---|
| Name as you would like it shown | Short answer | Yes |
| Photo | File upload | No |
| Bio (up to 150 words) | Long answer | No |
| Website | Link | No |
| Other link (three times; the import numbers them 1 to 3 in order) | Link | No |
| Town or region, country | Short answer | No |
| How you teach | Checkboxes: Online, In person, Retreats | No |
| Languages you teach in | Short answer | No |
| Email for students (published) | Email | No |
| Email for the web admin (not published) | Email | Yes |
| I agree | Checkbox, with the consent sentence above | Yes |

### Photos (28 Nov 2026)

`tools/photo.py`, used by the import, can do four things to each photo. **For now only the crop and the notes are on** (the owner, 28 Nov 2026): photos are published as the teachers sent them, and the light correction and shared look stay off until the group has seen real profiles together on the page. Samples of all three looks were made from the Lineage photos.

1. **Crop.** A square centred on the face, head and shoulders, using OpenCV's frontal-face model (kept in `tools/data/`). It never zooms in below 400 px when the photo has more. With no face found, it falls back to a centre crop set a little high.
2. **Light**, with `--fix-light`. Half-strength levels and a gentle white balance, capped so warm or candle-lit photos stay warm, plus light sharpening.
3. **A shared look**, with `--look`, so photos taken in different light sit together on the Teachers page:
   - `none`, the default: no change.
   - `warm`: slightly less saturated, slightly warmer, softer blacks.
   - `mono`: a duotone from the site's dark ink to its paper colour, which makes every photo match.
4. **Notes for the reviewer**: no face found, low resolution (under 400 px square) or possibly blurred. A noted photo is still saved; the reviewer decides whether to ask the teacher for a better one.

It needs `pip install pillow numpy "opencv-python-headless<5"`. OpenCV 5 dropped this face finder; without OpenCV the script still runs with the centre crop.
