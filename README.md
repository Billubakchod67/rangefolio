# Rangefolio
Rangefolio is a free, self-hostable VALORANT cosmetic archive and collection planner. It runs without Riot credentials. Account ownership verification and live imports are pending Riot authorization. The dashboard labels player-supplied inventory as self-reported.

## Start the full app
Use Python 3.13 or later. Run these commands from this repository.
```sh
python build.py
python server.py
```
Open http://127.0.0.1:8766/. This Windows workspace also includes a local interpreter at tools/runtime/python.exe. The source distribution needs only Python's standard library. The service binds to loopback and stores published profiles and aggregate ratings in private/community.sqlite. Use RF_DB to select a persistent database location. Use the configured origin when testing writes.
## Player guide
- Search across skins, weapons, agents, bundles, maps and tools from the header. The skin database has paginated browsing and combined filters.
- Use the dashboard to compare skin preview videos, favorite skins, plan dream collections and generate a cosmetic loadout.
- Import a local JSON snapshot with exactly two fields: version (the number 1) and items (an array of public skin UUIDs). Example empty inventory: `{"version":1,"items":[]}`. Ownership cannot be inferred from this format.
- Review documented historical base VP prices, fill gaps if desired and download a personalized PNG card. Acquisition cost, Radianite upgrades, discounts and account resale value are outside this estimate.
- Publish only when you want a public link. Save the private deletion file, keep it separate from the public link, and restore it in the same site's dashboard to revoke a profile. Neither loss of the browser and backup together nor copies saved by another person can be reversed by this mechanism.
- Regional VP estimates use the pack and price you enter. Offline tools, DPI conversion, crosshair codes, XP pacing and regional status snapshots are available in Player tools.
## Architecture
build.py, studio.py and beta.py generate accessible HTML, catalog indexes and a source archive from data/. The browser normalizes snapshots through providers.js. No input data is automatically published. server.py exposes same-origin, schema-validated JSON operations for publishing, removal and aggregate ratings. The static-only version can run on a CDN; community operations need the Python service.
## Development and verification
```sh
python build.py
python verify.py
python test_service.py
node test_provider.mjs
```
For browser tests use Chromium and Node 24. Put release/audit-package.json and release/audit-package-lock.json under tools/audit-next as package.json and package-lock.json, then run npm ci --ignore-scripts in that directory. Set BROWSER_PATH to Chromium, PYTHON to the Python executable and TEST_ORIGIN for the running app. Run node browser_tests.mjs, node test_beta.mjs and node audit_release.mjs. The beta tests create disposable data under tools/. Screenshot and audit outputs go to release/. Run python package_review.py after audits to create the manual review bundle.
## Updates and deployment
Refresh public metadata with python refresh_cosmetics.py in a disposable checkout; refresh_patches.py and refresh_status.py update news and status. The scheduled GitHub workflow tests refreshed data before committing. It runs only in an enabled repository. See BETA_HOSTING.md for the full-service hosting design, DEPLOYMENT.md for deployment modes and SECURITY.md for privacy and operational controls. Set SITE_ORIGIN during build for canonical URLs and a sitemap.
## Release materials
RIOT_APPLICATION.md is an unsent application. integration.md records the technical evidence. PROJECT_PLAN.md tracks remaining work, LAUNCH.md contains draft announcement copy, and release/screens contains local browser captures. CI runs build, static, provider and database tests.
## License
Original software is AGPL-3.0-only. Riot owns its game assets and marks. Third-party data and media retain their rights. Rangefolio is independent of Riot Games. The portable Python interpreter, Git and browser audit tools are excluded from source.zip.
