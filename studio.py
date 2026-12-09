"""Static pages for the offline collection planner and game reference."""
from html import escape
import json
from beta import metadata
from locker import matching_themes
from experience import icon

def generate(page, read, out, picture, tiers):
    catalog = []
    for weapon in read("weapons"):
        for skin in weapon["skins"]:
            art = skin["displayIcon"] or next((v["displayIcon"] for v in skin["levels"] if v["displayIcon"]), None)
            if art and not skin["displayName"].startswith("Random Favorite"):
                catalog.append(dict(art=art if art.startswith("https://media.valorant-api.com/") else "", **metadata(skin,weapon["displayName"]), themes=matching_themes(skin["displayName"]), id=skin["uuid"], name=skin["displayName"], weapon=weapon["displayName"], tier=tiers.get(skin["contentTierUuid"], "Unclassified"), levels=len(skin["levels"]), variants=len(skin["chromas"])))
    (out/"catalog.json").write_text(json.dumps(catalog,ensure_ascii=False,separators=(",",":")),encoding="utf8")
    def module(body):
        return body+'<script type="module" src="/studio.js"></script>'
    page("dashboard","My locker","Plan collections, compare finishes and share your picks.",module("""
<p><a class="cta" href="/locker/">Open visual locker simulator</a></p><div class="dashboard-layout">
<section class="feature-panel wide"><div class="section-head"><div><p class="kicker">COLLECTION WORKSPACE</p><h2>Your collection at a glance</h2></div><a class="secondary" href="/skins/">Browse skins</a></div>
<div class="metric-grid"><div class="metric"><strong id="metric-wishes">0</strong><small>Favorites</small></div><div class="metric"><strong id="metric-dreams">0</strong><small>Dream skins</small></div><div class="metric"><strong id="metric-vp">0 VP</strong><small>Known base value</small></div></div>
<p id="progress-copy" class="intro" role="status"></p><progress id="collection-progress" value="0" max="1" aria-label="Weapons represented in dream collection"></progress>
<details><summary>Find a skin to add</summary><section class="filters"><label>Find a skin<input id="search" type="search"></label><label>Matching skins<select id="pick"></select></label></section><div class="workspace-actions"><button id="wish">Add to wishlist</button><button id="dream">Add to dream inventory</button><button id="compare">Compare skin</button></div></details>
<p id="message" role="status"></p></section>
<section class="feature-panel" id="favorites"><h2>Favorites</h2><ul id="wishes" class="collection-list"></ul></section>
<section class="feature-panel"><h2>Dream collection</h2><p>Manually selected cosmetics.</p><ul id="dreams" class="collection-list"></ul><button id="share">Create dream collection link</button><output id="url"></output></section>
<section class="feature-panel wide"><h2>Compare finishes</h2><ul id="comparison"></ul></section>
<section class="feature-panel"><h2>Random loadout</h2><button id="roll">Draw one skin per weapon</button><ul id="loadout" class="collection-list"></ul></section>
<section class="feature-panel"><p class="kicker">ACCOUNT CONNECTION</p><h2>Riot connection</h2><p>Live inventory retrieval is pending Riot authorization. Your manual collection is self-reported.</p><a href="/connect/">Connection details</a></section>
<section class="feature-panel wide"><h2>Share a showcase</h2><p>Choose your dream collection or import a snapshot in Advanced settings. Published inventories are self-reported and visible to anyone with the link.</p>
<div class="workspace-actions"><button id="use-dream">Use dream collection</button></div>
<ul id="inventory" class="collection-list"></ul><output id="valuation"></output><label>Showcase title<input id="card-name" maxlength="50"></label><button id="download-card">Download showcase PNG</button>
<label><input id="consent" type="checkbox"> Publish all listed cosmetic IDs</label><button id="publish">Publish inventory</button><p id="publishStatus" role="status"></p><ul id="managed"></ul>
<details><summary>Advanced settings</summary><label>Open Rangefolio JSON<input type="file" id="file" accept=".json,application/json"></label><button id="export">Export snapshot</button><label>Restore a profile management file<input id="restore" type="file" accept=".json"></label><p>Save the private deletion file for each published profile. Clearing local collections does not remove published profiles.</p><button id="erase">Clear saved collections</button></details>
<script type="module" src="/community.js"></script></section></div>"""))
    page("showcase","Dream collection","A player-selected collection of catalog cosmetics.",module('<ul id="shared" class="collection-list"></ul>'))
    tier_list = read("competitivetiers")[-1]["tiers"]
    rank_cards = "".join(f'<li>{picture(tier["smallIcon"],tier["tierName"])}{escape(tier["tierName"].removesuffix(" 1").title())}</li>' for tier in tier_list if tier["smallIcon"] and (tier["tierName"].endswith(" 1") or tier["tierName"]=="RADIANT"))
    page("tools","Player tools","Tune your aim, plan your progress and price your next pickup.",module('<div class="tools-layout">'+"""
<section class="tool-panel accent-violet"><h2>"""+icon("mouse")+""" Mouse sensitivity</h2><label>Current DPI<input id="dpi" type="number" value="800"></label><label>VALORANT sensitivity<input id="sens" type="number" step="any" value="0.4"></label><label>New DPI<input id="newdpi" type="number" value="1600"></label><output id="mouse"></output></section>
<section class="tool-panel accent-green"><h2>"""+icon("activity")+""" Battle pass pace</h2><label>Remaining XP to your target<input id="xp" type="number"></label><label>Days remaining<input id="days" type="number"></label><output id="pace"></output></section>
<section class="tool-panel accent-red"><h2>"""+icon("calculator")+""" Regional VP purchase</h2><p>Use the price and VP shown for one pack in your region.</p><label>VP needed after current balance<input id="needed" type="number"></label><label>VP per pack, including bonus<input id="pack" type="number"></label><label>Local price per pack<input id="cost" type="number" step="0.01"></label><label>Currency code<select id="currency"><option>PKR</option><option>USD</option><option>EUR</option><option>GBP</option><option>INR</option><option>AUD</option><option>BRL</option><option>JPY</option></select></label><output id="purchase"></output></section>
<section class="tool-panel accent-cyan"><h2>"""+icon("crosshair")+""" Crosshair studio</h2><canvas id="reticle" width="320" height="180" aria-label="Crosshair preview"></canvas><label>Preview background<select id="reticle-bg"><option value="range">Practice range</option><option value="shadow">Dark corner</option><option value="stone">Bright wall</option></select></label><label>Preset<select id="preset"><option>Compact cyan</option><option>Open green</option><option>White cross</option></select></label><label>Inner line length<input id="length" type="range" min="1" max="10" value="3"></label><label>Gap<input id="gap" type="range" min="0" max="10" value="2"></label><label>Game import code<input id="code" readonly></label><p><small>Import code format checked. Game client validation pending.</small></p></section>
<section class="tool-panel accent-gold wide"><h2>"""+icon("layers")+""" Inventory value</h2><p>Build a visual collection and total its documented historical VP prices.</p><a class="secondary" href="/dashboard/#valuation">Estimate your collection</a></section><section class="tool-panel wide"><h2>Competitive ranks</h2><ul class="ranks">"""+rank_cards+"""</ul></section></div>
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
