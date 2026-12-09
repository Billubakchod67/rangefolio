"""Static pages for the offline collection planner and game reference."""
from html import escape
import json
from beta import metadata

def generate(page, read, out, picture, tiers):
    catalog = []
    for weapon in read("weapons"):
        for skin in weapon["skins"]:
            art = skin["displayIcon"] or next((v["displayIcon"] for v in skin["levels"] if v["displayIcon"]), None)
            if art and not skin["displayName"].startswith("Random Favorite"):
                catalog.append(dict(art=art if art.startswith("https://media.valorant-api.com/") else "", **metadata(skin,weapon["displayName"]), id=skin["uuid"], name=skin["displayName"], weapon=weapon["displayName"], tier=tiers.get(skin["contentTierUuid"], "Unclassified"), levels=len(skin["levels"]), variants=len(skin["chromas"])))
    (out/"catalog.json").write_text(json.dumps(catalog,ensure_ascii=False,separators=(",",":")),encoding="utf8")
    def module(body):
        return body+'<script type="module" src="/studio.js"></script>'
    page("dashboard","Collection dashboard","Plan a loadout and keep your wishlist on this device.",module("""
<section class="filters"><label>Find a skin<input id="search" type="search"></label><label>Matching skins<select id="pick"></select></label></section>
<button id="wish">Add to wishlist</button> <button id="dream">Add to dream inventory</button> <button id="compare">Compare skin</button>
<p id="message" role="status"></p><h2>Wishlist</h2><ul id="wishes"></ul><h2>Dream inventory</h2><ul id="dreams"></ul>
<button id="share">Create dream collection link</button><output id="url"></output>
<h2>Compare finishes</h2><ul id="comparison"></ul><h2>Random loadout</h2><button id="roll">Draw one skin per weapon</button><ul id="loadout"></ul>
<h2>Inventory snapshot</h2><p>Open a cosmetic ID export locally. File contents are self-reported. Live Riot retrieval is pending authorization.</p><label>Open Rangefolio JSON<input type="file" id="file" accept=".json,application/json"></label><p>Documented base prices fill automatically. Enter a known VP price next to each item for a partial or complete replacement-cost estimate. Prices stay in memory and are excluded from shared profiles.</p><ul id="inventory"></ul><output id="valuation"></output><button id="export">Export snapshot</button>
<label>Showcase title<input id="card-name" maxlength="50"></label><button id="download-card">Download showcase PNG</button><h2>Share inventory profile</h2><p>Review the snapshot list above. Publishing makes every listed cosmetic accessible to anyone with the link. This browser holds the deletion key. Download a private management file to retain deletion access on another device.</p><label><input id="consent" type="checkbox"> Publish all listed cosmetic IDs</label><button id="publish">Publish inventory</button><p id="publishStatus" role="status"></p><ul id="managed"></ul><label>Restore a profile management file<input id="restore" type="file" accept=".json"></label><script type="module" src="/community.js"></script><h2>Privacy controls</h2><p>Wishlist and dream selections persist in this browser. Opened inventory files stay in memory. Shared dream links contain selected IDs and anyone with a copy can read them.</p><button id="erase">Clear saved collections</button>"""))
    page("showcase","Dream collection","A player-selected collection of catalog cosmetics.",module('<ul id="shared"></ul>'))
    page("tools","Player tools","Calculate your settings and plan the next purchase or battle pass session.",module("""
<h2>Mouse sensitivity</h2><label>Current DPI<input id="dpi" type="number" value="800"></label><label>VALORANT sensitivity<input id="sens" type="number" step="any" value="0.4"></label><label>New DPI<input id="newdpi" type="number" value="1600"></label><output id="mouse"></output>
<h2>Battle pass pace</h2><label>Remaining XP to your target<input id="xp" type="number"></label><label>Days remaining<input id="days" type="number"></label><output id="pace"></output>
<h2>Regional VP purchase estimate</h2><p>Enter a pack from your regional store. The estimate uses that single pack size and its displayed local price.</p><label>VP needed after current balance<input id="needed" type="number"></label><label>VP per pack, including bonus<input id="pack" type="number"></label><label>Local price per pack<input id="cost" type="number" step="0.01"></label><label>Currency code<select id="currency"><option>PKR</option><option>USD</option><option>EUR</option><option>GBP</option><option>INR</option><option>AUD</option><option>BRL</option><option>JPY</option></select></label><output id="purchase"></output>
<h2>Crosshair studio</h2><label>Preset<select id="preset"><option>Compact cyan</option><option>Open green</option><option>White cross</option></select></label><label>Inner line length<input id="length" type="range" min="1" max="10" value="3"></label><label>Gap<input id="gap" type="range" min="0" max="10" value="2"></label><canvas id="reticle" width="160" height="90" aria-label="Crosshair preview"></canvas><label>Game import code<input id="code" readonly></label>
<h2>Game reference</h2><div class="links"><a href="/agents/">Agents</a><a href="/maps/">Maps</a><a href="/patches/">Patch notes</a><a href="/status/">Regional service status</a></div>"""))
    for key, art in [("agents","displayIcon"),("maps","splash")]:
        rows = []
        for item in read(key):
            desc = item.get("description") or item.get("tacticalDescription") or ""
            detail = (item.get("role") or {}).get("displayName") or item.get("coordinates") or ""
            rows.append('<article class="card" id="entry-'+escape(item["uuid"])+'">'+picture(item.get(art),item["displayName"])+'<h2>'+escape(item["displayName"])+'</h2><small>'+escape(detail)+'</small><p>'+escape(desc)+'</p></article>')
        page(key,key.title(),"Browse the public VALORANT game catalog.",'<div class="grid">'+"".join(rows)+'</div>')
    links = read("patches")
    page("patches","Patch notes tracker","Official patch articles found in the cached Riot news index. Check Riot for newer releases.",'<a href="https://playvalorant.com/en-us/news/tags/patch-notes/">Open Riot’s current index</a><ul>'+''.join('<li><a href="https://playvalorant.com'+escape(x["path"])+'">VALORANT patch '+escape(x["version"])+'</a></li>' for x in links)+'</ul>')

    status = read("status")
    regions = []
    for region in status["regions"]:
        notices = region["notices"]
        summary = "Source unavailable" if notices is None else "; ".join(notices) or "No published incidents or maintenance"
        regions.append('<article class="card"><h2>'+escape(region["region"])+'</h2><p>'+escape(summary)+'</p><a href="'+escape(region["url"])+'">Check current Riot feed</a></article>')
    page("status","Regional service status","Riot bulletin snapshot checked "+status["checked"]+". Open the regional feed for the latest notices.",'<div class="grid">'+"".join(regions)+'</div>')
    page("profile","Shared inventory","Self-reported cosmetic IDs published by the profile creator.",'<ul id="profileItems"></ul><script type="module" src="/community.js"></script>')
    page("feedback","Community feedback","Submit a rating for an area you have used. Ratings are anonymous and counted per submission.",'<label>Topic<select id="topic"><option>Catalog</option><option>Tools</option><option>Accessibility</option><option>Account integration</option></select></label><label>Stars<select id="rating">'+''.join('<option>'+str(i)+'</option>' for i in range(1,6))+'</select></label><button id="submitRating">Submit rating</button><p id="feedbackStatus" role="status"></p><p id="summary"></p><script type="module" src="/community.js"></script>')
