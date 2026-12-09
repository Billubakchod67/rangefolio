# Rangefolio · VALORANT Developer Portal application
**Submission draft.** Maintainer supplies the registered contact, approved public URL and repository URL in the portal. Include the screenshots of the dashboard, connection page, privacy page and profile flow from release/screens. A localhost URL is only usable on the developer machine.
## Product description for the reviewer
Rangefolio is a free AGPL-licensed collection planner for VALORANT players. Visitors can explore public cosmetic metadata, compare skin preview videos, build wishlists and share a collection they choose. Player tools include XP planning, sensitivity conversion, crosshair generation and a regional VP calculator. There are no subscriptions, advertisements, paid refreshes or data sales.
## Current demo
Start at /start/, choose /skins/, search a weapon and open a finish. The dashboard accepts a bounded, self-reported file of public cosmetic IDs. Inspect the list locally; the separate publish checkbox and button send only selected catalog IDs to a revocable profile. Try a second browser with a saved deletion file to remove it. Themes and private plans remain on device. No live verification badges are awarded.
## Requested access and decision
We request product registration and guidance on an optional production RSO integration and read-only retrieval of a consenting player's cosmetic entitlements, base skins, owned levels and variants. Which supported scopes, endpoints or export interfaces, if any, may this product use? Does Riot explicitly permit a Windows companion to access inventory through an existing signed-in client? Which local interface, authentication flow and native client registration should it use? Could Riot supply testing credentials or a sandbox, supported regions, terms for caching and limits for manual refresh? Please distinguish permission for local display from permission to share a player-approved subset publicly.
## Proposed consent and revocation
The player initiates every connection. An approved native flow would retain Riot credentials on the PC and resolve entitlements to a strict allowlist before any transfer. Players would preview cosmetics and opt in separately to publication. Disconnect would terminate local access and discard temporary authorization. Independent deletion would revoke the public profile. These are proposed connection controls; only local snapshot and public-profile deletion flows currently exist. We request guidance for any required RSO opt-in notice and origin or callback registration before development.
## Data handling and game integrity
The current server stores published cosmetic IDs, hashed deletion keys and aggregated feedback. No Riot passwords, cookies, tokens or identifiers enter the service. No real-time opponent information, match assistance, game automation, equipment changes, memory access, Vanguard interaction or private store tracking is part of the product. We will keep live retrieval disabled until authorized and independently validated.
## Evidence and review route
See integration.md for the five community references and their limits. Official policy: https://developer.riotgames.com/docs/valorant . Submit privately through the Riot Developer Portal. No application has been submitted.

## Portal submission fields
- Product name: Rangefolio
- Game: VALORANT
- Request: Production application registration and guidance on authorization for an optional owned-cosmetics integration. Request production RSO only if Riot confirms the approved workflow.
- Product category: Web application, with an optional Windows companion under review.
- Product URL: https://rangefolio-6ka.pages.dev/. Review https://rangefolio-6ka.pages.dev/start/, https://rangefolio-6ka.pages.dev/inventory-checker/, https://rangefolio-6ka.pages.dev/connect/, https://rangefolio-6ka.pages.dev/privacy/, https://rangefolio-6ka.pages.dev/terms/ and https://rangefolio-6ka.pages.dev/security/.
- Public source: https://github.com/saadjiskani1/rangefolio
- Contact: use the project maintainer's verified email and Riot Developer Portal account.
- Monetization: none. All user features remain free and application code is AGPL-3.0-only.
- API access currently used for player inventory: none. Request no entitlement scopes or callbacks until Riot identifies a supported integration. When enabled, the approved scopes, redirect URLs and review test flow must be recorded in this application.
- Ownership: after submission, use the exact text from the portal as RIOT_SITE_VERIFICATION in the private deployment environment. Confirm https://rangefolio-6ka.pages.dev/riot.txt returns those bytes, verify in the portal and remove that file in a follow-up deployment.
- Provide the current hosted demo and, if useful, the synthetic capture examples in release/screens. Distinguish a self-reported test collection from an authorized live connection.