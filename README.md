# ISCB Student Council website prototype

A design prototype of a possible new iscbsc.org (today WordPress), built by RSG-Türkiye to show the SC Web Committee. Not the live site; every page is `noindex`.

## Run

    npm install
    npm run dev        # or: npm run build && npm run preview
    npx astro check

Astro 7 (static), Tailwind 4, content collections with Zod schemas in `src/content.config.ts`.

## Data provenance

All content was scraped on 2026-12-06 from the public site (WordPress REST JSON plus rendered HTML where the page builder hid content, e.g. the executive team on /organisation/). `tools/extract.py` turns the scrape (`scrape/`, not committed) into one file per entry in `src/content/`: `rsgs` (39), `events` (13), `people` (15), `committees` (9), `podcast` (10), `newsletters` (2), plus `pages` texts. Anything the site does not state is `null`; the UI omits it. Counts on pages are computed from the data. Upcoming vs past is derived from the event date at build time, never from WordPress categories. The `scs-template` post is skipped.

Derived by us, not on the source site: each RSG's country and region (and "United States" for RSG-Oregon / RSG-Southeastern USA; Northern Africa has no country). Each RSG is stored with its latest recognition year only, because that is how the source tables list them.

## What the prototype fixes

- RSG-Türkiye: the old site still says "RSG-Turkey" and links `rsgturkey.com` (dead). The group has been RSG-Türkiye since the country's name change (2022); name, country and URL (`/rsgs/turkiye/`, redirect from `/rsgs/turkey/`) updated, website `https://rsg-turkiye.iscbsc.org/`. The contact alias `rsg-turkey@iscbsc.org` is unchanged (it is the real address).
- Podcast titles like "Copy of Copy of Podcast Episode 10" become "Episode 10: How to Make the Most of a Bioinformatic Conference. A chat with Michelle Brazas", taken from the post body. Episode 1 has no title in its body, so it is shown as "Episode 1". Episodes 4 and 5 both carry "S1.04" on the source; kept in data as `sourceCode`, not shown, not renumbered. Spotify links are built from the embeds.
- "26 RSGs" on the RSGs page vs 14 listed: the UI shows computed numbers (14 recognised for 2026, 39 listed). "More than 1500 members" is dropped (unverifiable).
- Empty Contact page: replaced by real aliases found on the site, each with where it was found.
- Duplicated Organization/Organisation menus and the stray menu entries (Internship Test, "(no title)", Contact page, symposia volunteers): one nav of seven items plus a Get involved button.
- Outdated text: the 2015-2016 sentences are on the RSGs page, not Initiatives ("11 proposals ... first call of 2016", "Spotlight RSGs of the year 2015"). They are left off the rendered page and recorded in `src/content/pages/rsg-programmes.md`. The Initiatives page itself is only an update notice and a Scholar link; its text is kept as data (`pages/initiatives.md`) but not rendered, and no new content was invented.
- "Wasington DC" typo corrected to Washington DC; RSG name "RSG Argentina" normalised to "RSG-Argentina"; one mixed-case email lowercased.
- Podcast and newsletter dates: the site's post dates are batch-import dates (episode 6 is a 2025 kick-off posted in 2026), so they are not used.
- RSG websites (research pass of 6 Dec 2026, `tools/extract_rsg_sites.py`): dead, placeholder and compromised sites are never linked and show "Website unavailable" (five dead domains, two placeholder pages, one site filled with injected spam). RSG-Denmark's listed domain now redirects to an unrelated online-casino affiliate page, so it is not linked either. Legitimate redirects link the final address: Australia (combine.org.au), Belgium (rsg-belgium.org), France (jebif.fr), Iran (rsgiran.com), Colombia (GitHub Pages), Nigeria (Google Sites) and Brazil (Google Sites). Morocco's listed "website" was an X profile; it is shown as a social link.
- RSG events from group sites are added to the calendar only when the page states a date (month-only dates shown as a month). News-post dates, inferred years and events on unsafe sites were left out. "Active" in the directory means dated activity within 12 months of the build date.
- Broken links from the old site: the Anna Tramontano Fellowship Fund link (404) now points to ISCB's current page, https://www.iscb.org/membership-details/support-iscb/anna-tramontano-fellowship-fund (internship text and Funding page); the malformed `http://https://www.hitseq.org/` in podcast episode 1 is `https://www.hitseq.org/`; the two `bioinformatics.ca/hub/...` links in episode 10 (404) are removed and the text says "page no longer online"; the dead `cabana.online` link in episode 4 is removed ("website no longer online"); `scs2023.iscbsc.org` (HTTP 500) is no longer linked and the SCS 2023 page says the site is no longer online. The PLOS article link on the internship page resolves with its full address, so it is unchanged.
- Logos: `tools/hunt_logos.py` takes each group's logo from its own live website (header image, apple-touch-icon, og:image, icon) and records where in `logoSource`; RSG-Türkiye uses its own file. Generic ISCB or society logos, photos, stock icons and the WordPress logo were rejected by hand. Compromised or unrelated sites were never used. 24 of 39 groups have a logo; the other 15 (dead, placeholder, no website, or no usable image) show an initials tile.
- Post-event "upcoming" labels: the site still lists the four 2026 symposia as upcoming; all have passed, so the prototype shows an empty state plus the most recent editions.

## Known gaps (null in data)

SCS 2024 (date, place), AfSCS 2025 (exact date, format; only "the day before the ISCB Africa ASBCB Conference"), LA-SCS 2023 (day and place; "September 2023"), formats for several events, edition for SCS 2023/2024, venues for most events, Finland's website, Northern Africa's country, descriptions/members for the Symposia Committee and Webinars Initiative (named in the old menu only), the web committee contact, all podcast dates, the January 2024 newsletter link (text is in the post), photo for Mirko Treccani, Jose Abel Lovaco Flores and Emmanuel Adamolekun (not on source; placeholder images are not used).

## Features added in round 2

Built to answer the eight concerns on the SC's "Concerns from RSG and SC Committee Engagement" slide:

- Volunteer board `/volunteer/` (tasks in `src/content/tasks`, each tied to a real gap in the data)
- Support us `/support/`, Funding `/funding/`
- RSG renewal `/rsgs/renewal/`, Start an RSG `/rsgs/start/`, Mentoring `/rsgs/mentoring/` (adapted from the 2026 recognition guide and the RSG Start-up Kit)
- Shared calendar `/calendar/` and feed `/calendar.ics`: symposia from `events` plus `rsg-events` (seeded only with RSG-Türkiye's own public events via `tools/extract_rsg_events.py`)
- Newsletter page with e-mail digest block; "Stay in the loop" on the home page
- RSG map (static SVG, built with d3-geo and world-atlas, no client JS) and one page per RSG at `/rsgs/<slug>/`

## Round 3 and 4 additions

- Site search (`/search/`, Pagefind): `npm run build` runs `astro build` and then `pagefind --site dist`. Search works on a built site (`npm run preview`), not in `npm run dev`.
- RSG website status board (`/rsgs/status/`), opportunity board (`/opportunities/`, collection `src/content/opportunities`), talks archive (`/talks/`), RSG resources, history and impact (inline SVG charts with table fallback), FAQ (every answer links to its source page), and a draft symposium organiser's guide.
- Per-RSG research data (`description`, `founded`, `hosts`, `social`, `lastActivity`, `siteStatus`, `sources`, `logo`) from `tools/extract_rsg_sites.py`; 10 logos were downloaded and resized to 160 px, groups without a usable logo (SVG or white-on-transparent files were skipped) get an initials tile.

### Rechecking RSG websites

    node tools/check-rsg-sites.mjs                 # all groups, one request at a time
    node tools/check-rsg-sites.mjs --only=iran,belgium

For every site it records the HTTP status, the final URL after redirects, whether the redirect leaves the original domain (`redirects-to-other-domain`, which also flags harmless moves such as Belgium, so a person decides) and spam words (casino, betting, slot gacor and similar) in the title or body. It writes `tools/reports/rsg-site-check-<date>.json` (git-ignored) and prints a table. `.github/workflows/rsg-link-check.yml` runs it every Monday and on demand, and opens or updates one GitHub issue (label `rsg-link-check`) when a linked site is dead, taken over, spam-flagged or redirects somewhere unexpected, or when an unlinked site looks healthy again; it closes the issue when all is well. It needs no secrets beyond the default token. It can also run from cron on any machine with Node 22 or newer, then update `siteStatus` and `websiteLink` in the RSG files for anything flagged. Run it rarely: it makes about one request per group.

## Look and feel

The visual language follows the ISCB family with a modern touch: deep navy from iscb.org (#011f43, defined in OKLCH in `src/styles/global.css`), a readable navy-blue for links, ISCB red (#A51F18) used only for the active navigation underline, call-to-action buttons and a few highlights, Roboto throughout, sentence-case navigation. Symposium logos on the home page come from the symposium pages themselves.

### Images, side columns and type

Photos come from the Student Council's own pages (`tools/prepare_images.py`): symposium group photos with captions built from the event title and place, per-episode podcast artwork, the 2025 internship call poster, and RSG-Türkiye's own event photos with the alt text from its website (source address kept in `imageSource`). Headshots of speakers and stock or AI-generated illustrations were not used as photos. A side column (on this page, key facts, contact, related pages, next deadline) appears on content pages; on phones it follows the content. All text sizes come from one scale defined in `src/styles/global.css` (`text-caption`, `text-small`, `text-ui`, `text-body`, `text-lead`, `text-h3`, `text-h2`, `text-h1`). The About, Internships and Get involved texts were restructured by hand (subheadings, numbered steps, callouts) and are now edited in the CMS; `tools/extract.py` only seeds the first version.

## Round 9: gaps found by the old-vs-new audit

- Event facts corrected from the old pages: LA-SCS 2023 is virtual on 10 November 2023 (source: its own site); SCS 2024 is 12 July 2024 in Montréal; ASCS 2025's "Registration 10 December 2025" was the event day and is no longer a deadline; ASCS 2023 (2nd, virtual, 25 November 2023) is added. Event pages now carry the full published text (topics, rules, venue), keynotes, panels and chairs, registration, abstract, programme, visa and venue links, sponsorship brochures and the series' social accounts, all taken from the old pages (`tools/enrich_events.py`, `tools/event_people.py`). Past events carry a note that their text was written before the event. Fees are not restated; the registration links carry them.
- 2027: `SCS 2027` and `AfSCS 2027` are listed as symposia alongside ISMB/ECCB 2027 (Copenhagen, 18 to 22 July) and the ISCB Africa ASBCB Conference 2027 (Hammamet, 4 to 7 May) because those official pages list the Student Council Symposium; only the conference dates are given, and the pages say so. Seven ISCB conferences of 2027 are in `src/content/conferences` with their sources, and the ISCB-UK 2027 student symposium abstract deadline (16 February 2027) is on the Deadlines page. No separate 2027 call from the Student Council was found.
- Talks: 46 webinar recordings from @ISCBSCWebinars and videos from the eight RSG channels that exist (Bangladesh, Brazil, Chile, Ecuador, France, India, Norway, Spain), grouped by channel, with YouTube thumbnails. No upload dates were retrieved, so none are shown.
- Internships: the mentor and call text is labelled "2025 programme"; no newer call exists.
- Organisation: published bios, "Earlier executive teams" (Gonzalo Parra, Wisdom Akurugu, Yesid Cuesta-Astroz, titles as on their old posts, no years) and the web team's call for members (the old text said the new site would use WordPress; it now says "web development"). The home page has the two published quotes. Open-place counts ignore committees that publish a call instead.
- RSG posters and banners from each group's own site (Belgium, India, Iran, Argentina, Spain) are on the matching events with their source address; RSG-Japan's photos show identifiable people and are not used.
- `public/_redirects` maps the old WordPress paths (pages, symposium posts, podcast posts, categories, tags, feed) to the new ones. Sub-domains need DNS-level handling when the domain moves: `scs2023`, `scs2024`, `scs2025`, `scs2026`, `ascs2023` to `ascs2026`, `escs2024`, `escs2026`, `lascs2023` (a live Drupal site, keep it), `wp.iscbsc.org` (a staging copy) and every `rsg-*.iscbsc.org`. `community.iscbsc.org` and `rsg.iscbsc.org` no longer resolve and were dropped from the text.
- Sponsorship brochures and the programme PDF still point at files on the old site (`iscbsc.org/wp-content/uploads/...`) and Google Drive; copy them to the new host before the old site is switched off.

## Editing panel (Sveltia CMS)

`/admin/` is a Sveltia CMS (Decap-compatible) panel, loaded from a pinned version (`@sveltia/cms@5.6.3`) in `public/admin/index.html`. Its config is `public/admin/config.yml`, generated by `scripts/build-cms-config.py`; run `npm run cms:config` after changing it. `npm test` (also part of `npm run build`) fails if a field in `src/content.config.ts` or `src/data/facts.json` is missing from the panel, or if the panel has a field the schema does not know. Collections: RSGs, symposia, RSG events, people, committees, podcast, newsletters, opportunities, volunteer tasks, page texts, and Facts. The workflow is editorial: save a draft, move it to review, publish; each publish is a pull request on the `main` branch of `RSG-Turkiye/iscbsc-prototype` (change the repository in `config.yml` when the project moves to the Student Council's own organisation).

Try it locally: `npm run dev`, open http://localhost:4321/admin/index.html in Chrome or Edge, press "Work with Local Repository" and pick the project folder. Edits are written straight to the files; nothing goes to GitHub.

Signing in for real, two options:

1. Demo: choose "Sign in with token" and paste a GitHub personal access token with write access to the repository (fine-grained, contents and pull requests).
2. Real use: deploy the Sveltia CMS Auth worker (https://github.com/sveltia/sveltia-cms-auth) on a separate Cloudflare account owned by the Student Council, never on RSG-Türkiye's. Create a GitHub OAuth app, give its client id and secret to the worker, and add `base_url: https://<your-worker>.workers.dev` under `backend:` in `scripts/build-cms-config.py`. Nothing is deployed from this repository.

## Publishing and sign-in

- **Live site:** https://iscbsc-prototype.pages.dev (Cloudflare Pages project `iscbsc-prototype`; `*.pages.dev` is blocked in Türkiye, use a VPN there).
- **Automatic publishing:** `.github/workflows/deploy.yml` builds and publishes on every push to `main` (panel edits land on `main` when their pull request is merged) and can be run by hand from the Actions tab. It needs one repository secret, `CLOUDFLARE_API_TOKEN` (a token with only *Account › Cloudflare Pages › Edit*).
- **"Sign in with GitHub" in the panel:** `cms-auth/` is the Sveltia CMS Auth Cloudflare Worker (`iscbsc-cms-auth`, https://iscbsc-cms-auth.turkey-rsg.workers.dev). It needs a GitHub OAuth app owned by the GitHub organisation (callback `https://iscbsc-cms-auth.turkey-rsg.workers.dev/callback`), its client ID in `cms-auth/wrangler.toml` and its client secret as the Worker secret `GITHUB_CLIENT_SECRET`. Editors need write access to this repository; publishing is a merge, so only maintainers publish.
- **Moving to the Student Council's own accounts:** transfer this repository to the SC's GitHub organisation; transfer the OAuth app to it and update its callback; create a Pages project and deploy the Worker on the SC's Cloudflare account; update `CLOUDFLARE_ACCOUNT_ID`/`PAGES_PROJECT` in `deploy.yml`, `base_url` and `repo` in `scripts/build-cms-config.py`, and set the two secrets again. Content and code move with the repository unchanged.

## Review mode

Facts the Executive Team has not supplied are empty in `src/data/facts.json`. On the public site they show nothing or a neutral sentence. Add `?review` to any address to see dashed "To be confirmed by the Executive Team" blocks (it stays on for the browser session; `?review=off` ends it). `/review/` lists every empty fact and the page it belongs to. `/handover/` is the guide for the Web Committee, `/about/governance/` the governance page, `/deadlines/` and `/deadlines.ics` the deadline hub (only dates that are stated).

## Facts the SC needs to supply

All live in `src/data/facts.ts` (null renders as a dashed "To be confirmed by the Executive Team" block):

- Renewal deadline date (the days-left counter appears when set); renewal Google Form URL; DOCX template URL
- RSG funding: dates for each of the 3 calls (opens, closes, decision); reimbursement rules; participant-fee rules; largest grant; funding application form URL; fellowship call URL
- Sponsorship: tier names, contributions and benefits (3 tiers); a dedicated sponsorship contact (falls back to et@iscbsc.org); brochure URL
- Google Form URLs: add-an-event, e-mail digest sign-up, mentoring request, mentor offer; Slack invite link
- Opportunity submission form URL; logo templates (rsg-logo.psd and .svg), slide and poster templates for `/rsgs/resources/`
- Opportunity deadlines (the three RSG funding calls take theirs from the funding call dates above; internship and fellowship deadlines are null until set in `src/content/opportunities`)
- Symposium organiser's guide: the Symposia Committee should adopt, change or replace the draft
- Governance: current call for nominations, bylaws or charter link, meeting notes link, annual reports link
- Privacy: who is responsible for form data, retention, the data-request address (et@iscbsc.org is a placeholder)
- Mentoring: pairing length and who confirms matches; `firstRecognised` year per RSG (optional field in each `src/content/rsgs/*.json`, not on the old site)
- Task owners agree time estimates with volunteers; task list itself is editable in `src/content/tasks`
- Start-up kit summary dates from 2015; confirm it is still current

## For the SC

- The RSG recognition application form (https://docs.google.com/forms/d/e/1FAIpQLSf_JHv7cVUVfxUfJGtMVQ_R6GYSf0BBXPU_57Qu3nGLoFLAUQ/viewform), linked from the RSGs page, Start an RSG page and the RSG programme text, answers HTTP 401 for visitors who are not signed in to Google. Check its sharing settings ("anyone with the link").
- The site needs a public address for its RSS and calendar feeds: set `SITE_URL` when building.

## Next steps

An editing panel so volunteers can change the data files without code; Google Forms responses imported into the data (forms stay Google Forms); fuller event pages (programme, speakers) once the Committee agrees what to carry over; a design pass after review.
