# Roadmap and feasibility record · 2026-12-09
1. Feasibility assessed. https://developer.riotgames.com/docs/valorant requires production RSO for player opt-in. https://developer.riotgames.com/apis lists content, match, ranked and status services but no documented VALORANT ownership service. RSO authentication would establish identity only.
2. Account proof of concept blocked. Require explicit Riot authorization for a read-only entitlements interface, permitted scopes, a production client and a consenting test account. Verify known owned, upgraded and unowned items before implementing refresh. Local client endpoints documented at https://valdocs.prometheuz.me/endpoint/owned-items are not evidence of third-party permission. https://github.com/valentinps/valorant-companion uses a local client session. This implementation does not adopt that flow.
3. Account backend deferred. After approval use server-side token exchange, expiring secure sessions and owner-scoped storage. Private by default. Publish only user-selected fields under a separate revocable public identifier. Test deletion and access isolation before sharing.
4. Original Rangefolio identity and responsive static layout implemented.
5–6. Dashboard, competitive statistics, wallets, account restrictions and multi-profile showcases pending verified sources and consent.
7. Public game catalog, weapon and skin detail pages, tier and weapon filters, bundle archive, videos where supplied and VP arithmetic implemented. Calculator is not an ownership estimate.
8–9. Source download, transparency, comparison, metadata and configurable sitemap implemented. Public repository, community submissions, public disclosure contact and domain verification pending. Publish substantive patch and collection guides before pursuing community links.
10. Local structural checks only. Browser accessibility, load testing and Lighthouse targets remain unverified.
11–12. Static deployment configuration prepared. No public deployment, search submission or ranking claim.
## Competitor evidence
https://explorant.space/ serves a JavaScript shell to HTTP readers. No authenticated import, refresh, pricing or preview was verified. Do not publish claims about its internal access method. https://github.com/Canyon-C/valorant-skin-viewer demonstrates the separate public-catalog approach. Public metadata from https://valorant-api.com/ is sufficient for browsing cosmetics.

## Second milestone · 9 December 2026
The following supersedes the initial release notes above.
- Inventory feasibility expanded to five named sources, project-specific consent requirements and a draft request in integration.md. No current authorized live inventory test. Core release milestone remains open.
- Added a modular sanitized snapshot provider, strict catalog allowlist, file export, private browser wishlist, dream builder, comparisons and catalog loadout generator.
- Optional community origin supports explicit publication, deletion and anonymous topic ratings. Public profiles use self-reported snapshots. Dream links are portable fragments. Local review tests use disposable databases.
- Added DPI sensitivity conversion, eDPI, XP pace, regional single-pack pricing, crosshair presets and import codes, agents, maps, Riot regional bulletins and patch links with refresh scripts.
- Added an install manifest, generated icons and offline calculator shell. Added structured data, profile noindex and sitemap exclusions, reproducible checks, GitHub CI and static-host preparation.
- Testing: 390px browser overflow and automated axe checks on six routes. Browser interactions exercise local persistence, sharing, calculators and offline tools. Mobile Lighthouse on /tools/ only: performance 100, accessibility 100, best practices 96, SEO 100. No field Vitals, full manual accessibility audit, live game crosshair validation or guaranteed rankings.
- Pending: Riot response, approved entitlement adapter and integration tests, verified current pricing, automatic collection valuation, live deployment, public repository, moderation and externally validated production controls.

Snapshot valuation now totals individually entered VP prices and shows how many items are priced. Verified the 875 VP single-item workflow in Chromium. Provider validation and two isolated HTTP integration scenarios passed, including denial of unexpected fields and cross-origin writes, deletion key enforcement, privacy after removal, real rating aggregation and the daily write cap. No test ratings were submitted to the running service.

## Public beta release candidate · 9 December 2026
Local implementation and review package prepared. Added global search, catalogue pagination and filters, side-by-side video, 41 documented skin prices, original pricing on two specific bundle IDs, personalized card export, recovery files, topical guides, a scheduled catalog refresh workflow and a reviewed-revision deployment script. See release/TEST_RESULTS.md for actual test coverage. No public beta or verified account connection is live.
Outstanding external steps: owner approval before GitHub publication or external account creation; private reporting contact; persistent host, HTTPS origin, backup/restore and throttling verification; manual Riot submission and written entitlement decision; in-game crosshair acceptance and production performance monitoring.