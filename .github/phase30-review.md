# Phase 30 — OpenSEO-guided camera buying content

Review proposal only; publish after explicit approval of exact commit.

## Scope

Seven existing pages: six targeted guides (two compact, vlogging, general holiday video, solo vlogging, budget) and broad travel camera review. No URL, canonical, sitemap, language alternate, SVG hero, skip link or original unique anchor href removed. The broad review now directs readers to distinct intent-specific guides. Its existing video and poster paths previously incorrectly pointed into `reviews/media`; corrected to the existing assets in `/VideoCameraHoliday/media/`, both confirmed HTTP 200 by HEAD. The footage is not characterized as a controlled test. Original iframe references preserved.

- Six captioned comparison tables with 37 model/use-case rows, 25 distinct new official manufacturer or manual source URLs, six distinct uploader-identified YouTube video links (eight placements) plus contextual footage library links. Footage metadata verified via Phase 23 manifest and fresh oEmbed on five linked videos; playback and camera performance not authenticated. No music downloads.
- Compact stills vs video hybrid article 8-word-shingle Jaccard similarity (main article text) fell 44.56% to 2.25%; this is a text metric, not proven cannibalization or ranking data.
- Replaced unsupported first-person test claims and inaccurate camera specs with dated cited specifications and explicitly editorial decision guidance. Corrected HERO13 8K claim, Sony ZV-1 II 4K60 claim, Canon V1 1.2-type sensor, EOS R50 4K60 claim, XP130 depth, and DJI Pocket 4P regional launch/availability scope.
- Budget guide distinguishes verified US manufacturer list prices, legacy/discontinued options and unverified current price or stock. Not a claim of universal availability or all cameras being under $500.
- All seven sitemap dates already 2027-01-02 UTC; sitemap bytes unchanged. No new OpenSEO research credits used for content edits, no purchases. Existing repository DeepSeek PR scorer may invoke an existing configured API key; usage/billing not established. No workflow edits.

## QA

- Full repository internal-link checker: 1009 HTML, 874 sitemap pages, 0 unreachable, depth 3 maximum, 0 errors.
- Full metadata/evidence audit: 874 pages, 865 SVG heroes, 0 errors; keyboard bypass and ID guard 0 findings; OG audit 1009 files, 0 errors/warnings; conflict markers clean; git diff --check pass.
- Per-file exact canonical, H1 focus, all old unique hrefs/IDs, hero and iframe source invariants verified; source HTML table captions and scope headers checked. No rendered mobile/assistive-tech test or actual video playback verification before PR.
- No ranking, indexing or measured traffic gain claims.
