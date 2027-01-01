# Phase 12 content quality review

This branch stages a content-focused improvement based on the January 2027 public crawl and deeper editorial audit. It is not a deployment. The existing 874 sitemap URLs and canonical URLs remain unchanged.

## Proposed review scope
- Source and evidence notes on the 91 sitemap interview articles and the interview index; no assertion that a particular interview is fictional or genuine without a primary source.
- Evidence notes on 40 review articles; suppress nine unsubstantiated Review/AggregateRating markup objects, preserve product details, and replace unsupported test claims in the Canon V10 example with source-based scenarios.
- Localized editorial methodology notices and topic-related navigation on 387 articles; nine cleaning-kit introductions rewritten to remove unverified first-person biographies; retain the separate language URLs.
- Distinguish four duplicate-title pairs, add two game descriptions, correct four duplicate H1 structures and two missing HTML language attributes, and add contextual resources to the harsh sunlight guide.
- Correct the 14 invalid `jp` sitemap annotations to generic Japanese `ja` without changing the alternate destination or duplicating the existing `ja-JP` code. No arbitrary x-default or English counterpart mapping.
- Scope styling to editorial notes and related resources; preserve the existing Design B workflow.

Evidence still needed: authentic interview records, original test logs/images, reliable current specifications and an explicitly approved language-equivalence map. Do not invent evidence. No blanket redirects, deletion, noindex, canonical edits, or search ranking claims.

Local QA: existing link validator passed across 1,009 HTML files, 874 sitemap pages, zero unreachable URLs, maximum click depth three, zero errors. Git whitespace check passed. Review localization and claims before publication.