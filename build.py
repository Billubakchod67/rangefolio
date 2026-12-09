"""Generate the public site from cached Valorant-API snapshots. Python 3.10+."""
import json
import os
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parent
out = root / "public"
out.mkdir(exist_ok=True)
origin = os.environ.get("SITE_ORIGIN", "").rstrip("/")
if origin and (urlsplit(origin).scheme != "https" or not urlsplit(origin).hostname):
    raise ValueError("SITE_ORIGIN requires a public HTTPS origin")
def read(name):
    return json.loads((root / "data" / (name + ".json")).read_text(encoding="utf8"))["data"]
def media(url):
    if url and urlsplit(url).scheme == "https" and urlsplit(url).hostname == "media.valorant-api.com":
        return escape(url, quote=True)
    return ""
def picture(url, name):
    src = media(url)
    return f'<img loading="lazy" src="{src}" alt="{escape(name)}">' if src else ""
urls = []
def page(path, title, desc, body):
    folder = out / path
    folder.mkdir(parents=True, exist_ok=True)
    urls.append("/" + (path + "/" if path else ""))
    canonical = f'<link rel="canonical" href="{escape(origin + urls[-1])}">' if origin else ""
    structured = '<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"WebSite" if not path else "WebPage","name":title,"description":desc},ensure_ascii=True).replace("<",r"\u003c")+'</script>'
    if path in {"dashboard","showcase","profile","404"}:
        structured += '<meta name="robots" content="noindex">'
    (folder / "index.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} | Rangefolio</title><meta name="description" content="{escape(desc)}"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta name="twitter:card" content="summary">{canonical}{structured}<link rel="manifest" href="/manifest.json"><link rel="stylesheet" href="/style.css"><script defer src="/app.js"></script><a class="skip" href="#main">Skip to content</a><header><a class="brand" href="/">◩ Rangefolio</a><nav><a href="/dashboard/">Dashboard</a><a href="/tools/">Tools</a><a href="/skins/">Skins</a><a href="/bundles/">Bundles</a><a href="/connect/">Connect</a><button id="theme">Theme</button></nav></header><main id="main"><h1>{escape(title)}</h1><p class="intro">{escape(desc)}</p>{body}</main><footer><a href="/feedback/">Feedback</a> · <a href="/security/">Privacy &amp; security</a> · <a href="/alternative/">Explorant alternative</a> · <a href="/calculator/">VP calculator</a> · <a href="/source/">Source code</a><p>Independent fan project. Riot Games does not endorse Rangefolio. Game artwork belongs to Riot Games.</p></footer></html>""", encoding="utf8")
import sys
sys.path.insert(0, str(root))
from studio import generate
weapons = read("weapons")
tiers = {x["uuid"]: x["displayName"] for x in read("contenttiers")}
cards = []
featured = []
for weapon in weapons:
    group = []
    w = escape(weapon["displayName"])
    for skin in weapon["skins"]:
        tier = escape(tiers.get(skin["contentTierUuid"], "Unclassified"))
        name = escape(skin["displayName"])
        levels = skin["levels"]
        icon = skin["displayIcon"] or next((x["displayIcon"] for x in levels if x["displayIcon"]), None)
        if not icon or name.startswith("Random Favorite"):
            continue
        path = "skins/" + skin["uuid"]
        art = picture(icon, skin["displayName"])
        details = []
        for item in levels + skin["chromas"]:
            video = media(item.get("streamedVideo"))
            link = f' · <a href="{video}" rel="noreferrer">Watch preview</a>' if video else ""
            details.append(f'<li>{escape(item["displayName"])}{link}</li>')
        page(path, skin["displayName"], f'{weapon["displayName"]} cosmetic · {tier}', f'<a href="/skins/">← Skin catalog</a><section class="hero">{art}</section><h2>Upgrade levels and variants</h2><ul>{"".join(details)}</ul>')
        card = f'<a class="card" data-weapon="{w}" data-tier="{tier}" href="/{path}/">{art}<small>{w} / {tier}</small><strong>{name}</strong></a>'
        group.append(card)
        if name in ("Oni Phantom","Prime Vandal","Reaver Operator"):
            featured.append(card)
    cards.extend(group)
    page("weapons/" + weapon["uuid"], weapon["displayName"] + " skins", "Explore this weapon’s finishes, variants and upgrade previews.", '<div class="grid">' + "".join(group) + "</div>")
def options(items):
    return "".join(f"<option>{escape(x)}</option>" for x in sorted(set(items)))
page("skins","Skin catalog","Search weapon finishes by name, weapon and edition.", '<section class="filters"><label>Skin name<input id="q" type="search" placeholder="Search skins"></label><label>Weapon<select id="weapon"><option value="">All weapons</option>'+options(w["displayName"] for w in weapons)+'</select></label><label>Edition<select id="tier"><option value="">All editions</option>'+options([*tiers.values(),"Unclassified"])+'</select></label></section><p id="count" aria-live="polite"></p><div class="grid">'+"".join(cards)+"</div>")
page("","The skin archive","Explore VALORANT weapon finishes, from the first upgrade to the last variant.",'<a class="cta" href="/skins/">Browse '+str(len(cards))+' skins →</a><h2>Collection highlights</h2><div class="grid">'+"".join(featured)+'</div><h2>Browse by weapon</h2><div class="links">'+"".join(f'<a href="/weapons/{w["uuid"]}/">{escape(w["displayName"])}</a>' for w in weapons)+'</div>')
page("bundles","Bundle archive","Browse collection artwork from the public game catalog.",'<div class="grid">'+"".join('<article class="card">'+picture(b["displayIcon"],b["displayName"])+'<strong>'+escape(b["displayName"])+'</strong></article>' for b in read("bundles"))+'</div>')
page("calculator","VP calculator","Estimate a group of purchases using your own unit price and quantity. Discounts and upgrades can change actual spending.",'<label>Unit price in VP<input id="price" type="number" min="0" step="1"></label><label>Quantity<input id="qty" type="number" min="1" step="1" value="1"></label><output id="total" aria-live="polite"></output>')
page("connect","Account connection","Automatic inventory import is unavailable.",'<p>Riot Sign On requires production approval. The public API directory does not document an owned-skins endpoint. This build accepts no account credentials and cannot verify or refresh an account.</p><a href="/security/">How data is handled →</a>')
page("alternative","Free Explorant alternative in development","Rangefolio currently provides a free public cosmetic catalog and VP calculator.",'<h2>Account showcases</h2><p>Automatic ownership remains pending. Players can share a self-reported inventory snapshot on community-enabled hosts. The catalog shows game content, not your purchases. Explorant’s authenticated import, refresh behavior and current pricing have not been independently verified.</p><a href="/skins/">Explore the catalog →</a>')
page("security","Privacy and security","Browsing the archive requires no login.",'<p>The site has no account database, analytics, advertising, password fields or free-text submissions. Theme, wishlist and dream selections stay in your browser. The dashboard can delete collections. Inventory snapshot files are processed in memory. Shared dream links include the selected cosmetic IDs in the URL fragment. Clearing site data removes it. Media requests disclose your IP address to the media host. Your hosting provider can also record access logs.</p><p>Catalog metadata comes from Valorant-API. Preview videos open on its media host. The optional community server stores explicitly published cosmetic IDs, a hash of each deletion key and aggregate ratings. It suppresses application request logs. Delete published profiles in the originating browser before clearing its storage. No Riot tokens are requested.</p>')
page("source","Source code","Rangefolio’s application source is available under the GNU AGPL version 3.",'<a class="cta" href="/source.zip">Download application source</a><p>Game metadata and artwork are separate from the application license.</p>')
generate(page,read,out,picture,tiers)
page("404","Page not found","This address does not match a page in the archive.",'<a href="/">Return to the archive</a>')
(out/"404.html").write_bytes((out/"404/index.html").read_bytes())
(out/"robots.txt").write_text("User-agent: *\nAllow: /\n"+("Sitemap: "+origin+"/sitemap.xml\n" if origin else ""))
if origin:
    (out/"sitemap.xml").write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join("<url><loc>"+escape(origin+p)+"</loc></url>" for p in urls if p not in ("/404/","/dashboard/","/showcase/","/profile/"))+"</urlset>")
elif (out/"sitemap.xml").exists():
    (out/"sitemap.xml").unlink()
import shutil
import zipfile
for asset in ("app.js","studio.js","providers.js","community.js","sw.js","style.css","_headers","manifest.json","icon192.png","icon512.png"):
    shutil.copyfile(root/asset,out/asset)
with zipfile.ZipFile(out/"source.zip","w",zipfile.ZIP_DEFLATED) as archive:
    sources = """build.py studio.py server.py refresh_patches.py refresh_status.py verify.py test_service.py
    test_provider.mjs browser_tests.mjs app.js studio.js providers.js community.js sw.js style.css manifest.json
    icon192.png icon512.png _headers .env.example .gitignore LICENSE README.md PROJECT_PLAN.md CHANGELOG.md
    SECURITY.md CONTRIBUTING.md CODE_OF_CONDUCT.md integration.md DEPLOYMENT.md .github/workflows/verify.yml""".split()
    for name in sources:
        archive.write(root/name,name)
    for name in ("agents","bundles","competitivetiers","contenttiers","maps","patches","status","version","weapons"):
        archive.write(root/"data"/(name+".json"),"data/"+name+".json")
print(f"{len(cards)} skin records, {len(urls)} pages")