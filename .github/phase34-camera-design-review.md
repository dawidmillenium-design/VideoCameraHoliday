# Phase 34 — camera discovery design pilot

Scope: homepage, Start Here and Buying Guides hub only. Base: merged Phase 30, `4702e98a7b10113c2188329f0e141c44bea2cf0f`.

- Editorial dark/gold Design B palette, original three SVG illustrations and all previous content, metadata, disclosures, media and links retained. Responsive two-column hero reveals headline, description and actions before the original illustration, followed by compact statistics.
- Home adds an explicit discovery route for Start Here, guide browsing, existing footage hub and camera comparisons. Start Here now puts the shared navigation before its heading, groups practical next steps and links to the existing camera footage hub. Guide sections have direct in-page jumps.
- The existing Viewfinder Survival 3D file is now linked prominently from both the Start Here and Buying Guides pages; its public URL returned HTTP 200 during review. This pilot does not alter the game, test footage or existing YouTube embeds.
- Three pages only load a scoped local CSS file. Existing header search/drawer scripts, all forms, canonical/locale tags, all article files and previous URL inventory unchanged. Responsive wrapping, minimum 44px primary touch targets, explicit keyboard-focus outlines, high-contrast text; reduced-motion support and continuously animated guide-hub decorations suppressed.

## Verification

- Existing check_site_links.py: 1,009 HTML files, 874 sitemap URL entries, no unreachable pages or errors, sitemap click depth maximum 3, keyboard bypass and ID guard zero findings. Evidence metadata checker: 874 pages and 865 heroes, zero errors. Conflict-marker check passed.
- Independently parsed all three changed pages with lxml: every existing link occurrence, source text node, existing ID, image source, head title/meta/canonical/alternate and script/JSON-LD is preserved; each page retains one H1; all new page fragments resolve.
- Source palette contrast measured on representative new text/background pairs from 9.23:1 to 16.19:1. Actual mobile/desktop browser render not verified locally because Chromium's installed wrapper has no executable; browser preview/live check remains necessary before claiming measured visual accessibility.
- Date-only generator executed with exact base: no lastmod edits needed (all three edited pages already carry today's UTC date, 2027-01-02); unchanged sitemap preserved all 874 URLs and alternates.
- Existing legacy validate_hreflang_consistency.py and validate_seo_quality.py require BeautifulSoup, which is unavailable in this local environment; normal CI can run these. Independent SEO tag preservation/evidence checks pass. Legacy strict OG audit has exactly the same report as the Phase 30 baseline (its 4,021 findings are not introduced by this pilot and include regex false positives on existing attribute ordering); no change to existing metadata.

No claim of ranking, indexing, improved measured performance, verified hardware tests, or WCAG conformance.
