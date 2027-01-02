# Phase 35 — Viewfinder accessibility and evidence review

Base: `1c304d8bc2ed506f830b3114f834e423adda86d2` (Camera Phase 34 merge).

## Viewfinder Survival

The prior template cleanup had removed the game-specific CSS and several input/setup functions. The original public URL and shared header/footer are retained. The local game now has native radio choices, labeled Record and Stabilize buttons, hold and toggle modes, R/S and Space/Enter keyboard input, pointer capture with release/cancel handling, pause/resume and blur/visibility safety. Four normalized meters have accessible names and numeric values; status, warnings, milestones and results are readable without the canvas. The 10 destinations and four camera profiles remain. The 2D viewfinder and all camera values are explicitly fictional game settings, not test results or product rankings.

Actual Chromium desktop (1366px) and mobile-emulation (320px touch) tests: 67/67 passed, using the local checkout's assets, including keyboard-only setup, concurrent Record/Stabilize, pause, pointer release outside, simulated touch cancel, toggle mode, win/loss paths (controlled near-end fixtures), frame progression, touch targets and zero JavaScript exceptions. No physical mobile device or screen-reader test; no claim of WCAG conformance. The separate Global Lens Quest at `/game/` and its monthly AI tips workflow are outside this patch.

## Camera evidence

Source checks on 2027-01-02. Retain existing canonical URLs, anchors, internal links and media. Replace unsubstantiated personal testing with labeled editorial comparisons and practical checklists; distinguish manufacturer specifications from independent performance measurements. Canon G7 X Mark IV and Lumix S9 II remain unverified, not confirmed or declared nonexistent. See individual guides for primary-source links and limitations.

All 874 sitemap entries and 4,080 alternate references remain identical, including date-only lastmod values already reflecting 2027-01-02. This is a targeted cleanup, not a claim that every historical article has been verified. No indexing/ranking claims or paid plugin credits.

Eight articles revised; 22 manufacturer-source link placements, 16 unique URLs.
