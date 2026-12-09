# Rangefolio
Free independent VALORANT cosmetic archive. Python 3.10+ generates static HTML from cached public data. The static catalog has no runtime dependencies. The optional community service uses Python and SQLite for published snapshots and anonymous ratings.
## Run locally
From this directory on Windows run `tools\runtime\python.exe build.py` then `tools\runtime\python.exe -m http.server 8765 --bind 127.0.0.1 --directory public`. Open http://127.0.0.1:8765/. On other systems substitute python3.
Run `tools\runtime\python.exe server.py` for the full dashboard, revocable profiles and feedback on http://127.0.0.1:8766/. See DEPLOYMENT.md and integration.md for hosting and the inventory feasibility assessment.
## Deployment
Set SITE_ORIGIN to the final HTTPS origin before building. Upload only public/ to a static host such as Cloudflare Pages, with its _headers support. Other servers must configure equivalent response headers and serve 404.html with status 404. Local http.server is for preview only. Verify the production hostname in webmaster tools before submitting sitemap.xml.
## Data flow
Build inputs are the English /v1/weapons, /v1/contenttiers, /v1/bundles and /v1/version responses from https://valorant-api.com/. No user-specific endpoint exists in this build. Browser filters operate on static cards. Remote artwork and videos are hosted by the metadata provider. Rebuild after refreshing cached inputs. Rank metadata is reserved for future work.
## Licensing
Original code: AGPL-3.0-only. See LICENSE. Python is separately distributed under its included license. Riot assets, marks and third-party data are excluded from the application license. No external frontend packages. Source downloads exclude the portable runtime.
