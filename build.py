"""Generate the public site from cached Valorant-API snapshots. Python 3.10+."""
import json
import os
import re
import shutil
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parent
out = root / "public"
out.mkdir(exist_ok=True)
origin = os.environ.get("SITE_ORIGIN", "").rstrip("/")
if origin and (urlsplit(origin).scheme != "https" or not urlsplit(origin).hostname or urlsplit(origin).username is not None or urlsplit(origin).path or urlsplit(origin).query or urlsplit(origin).fragment):
    raise ValueError("SITE_ORIGIN requires a public HTTPS origin")
def read(name):
    return json.loads((root / "data" / (name + ".json")).read_text(encoding="utf8"))["data"]
def media(url):
    if url and urlsplit(url).scheme == "https" and urlsplit(url).hostname == "media.valorant-api.com":
        return escape(url, quote=True)
    return ""
thumbnails = {}
for thumb in (root/"thumbs").glob("*.webp"):
    if re.fullmatch(r"[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}",thumb.stem):
        (out/"thumbs").mkdir(exist_ok=True)
        shutil.copyfile(thumb,out/"thumbs"/thumb.name)
        thumbnails[thumb.stem]=thumb
def picture(url, name):
    src = media(url)
    if src:
        parts=urlsplit(url).path.split("/")
        if len(parts)==4 and parts[1] in {"bundles","maps","agents"} and parts[2] in thumbnails:
            src="/thumbs/"+thumbnails[parts[2]].name
    return f'<img loading="lazy" src="{src}" alt="{escape(name)}">' if src else ""
repo_url=os.environ.get("GITHUB_REPOSITORY_URL","")
if repo_url and not re.fullmatch(r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+",repo_url):
    raise ValueError("Expected a public GitHub repository URL")
github = f'<a href="{escape(repo_url)}">GitHub</a>' if repo_url else ""
urls = []
search_index=[]
def page(path, title, desc, body):
    folder = out / path
    folder.mkdir(parents=True, exist_ok=True)
    urls.append("/" + (path + "/" if path else ""))
    if path not in {"404","profile","showcase"}: search_index.append([title,urls[-1]])
    canonical = f'<link rel="canonical" href="{escape(origin + urls[-1])}">' if origin else ""
    structured = '<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"WebSite" if not path else "WebPage","name":title,"description":desc},ensure_ascii=True).replace("<",r"\u003c")+'</script>'
    if path in {"dashboard","showcase","profile","404"}:
        structured += '<meta name="robots" content="noindex">'
    verification="".join(f'<meta name="{tag}" content="{escape(os.environ[var])}">' for var,tag in [("GOOGLE_SITE_VERIFICATION","google-site-verification"),("BING_SITE_VERIFICATION","msvalidate.01")] if not path and os.environ.get(var))
    (folder / "index.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} | Rangefolio</title><meta name="description" content="{escape(desc)}"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta name="twitter:card" content="summary_large_image"><meta property="og:image" content="{escape(origin)}/social.png">{canonical}{structured}{verification}<link rel="icon" href="/icon192.png"><link rel="manifest" href="/manifest.json"><link rel="stylesheet" href="/style.css"><script defer src="/beta.js"></script><script defer src="/app.js"></script><a class="skip" href="#main">Skip to content</a><header><a class="brand" href="/">◩ Rangefolio</a><div class="site-search"><input type="search" id="global-search" aria-label="Search Rangefolio" placeholder="Search Rangefolio"><div id="global-results"></div></div><nav>{github}<a href="/start/">Player guide</a><a href="/dashboard/">Dashboard</a><a href="/tools/">Tools</a><a href="/skins/">Skins</a><a href="/bundles/">Bundles</a><a href="/connect/">Connect</a><button id="theme">Theme</button></nav></header><main id="main"><h1>{escape(title)}</h1><p class="intro">{escape(desc)}</p>{body}</main><footer>{github} <a href="/privacy/">Privacy Policy</a> · <a href="/terms/">Terms of Service</a> · <a href="/feedback/">Feedback</a> · <a href="/security/">Privacy &amp; security</a> · <a href="/alternative/">Explorant alternative</a> · <a href="/calculator/">VP calculator</a> · <a href="/source/">Source code</a><p>Independent fan project. Riot Games does not endorse Rangefolio. Game artwork belongs to Riot Games.</p></footer></html>""", encoding="utf8")
import sys
sys.path.insert(0, str(root))
from beta import metadata, release_pages, SOURCE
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
        meta = metadata(skin,weapon["displayName"])
        price_note = f'<a href="https://valorant.fandom.com/wiki/Weapon_Skins">{meta["price"]:,} VP base price</a>' if meta["price"] else "Price unavailable"
        art = picture(icon, skin["displayName"])
        hero_art = art.replace('loading="lazy"','loading="eager" fetchpriority="high"')
        details = []
        for item in levels + skin["chromas"]:
            raw_video = item.get("streamedVideo") or ""
            video = escape(raw_video) if raw_video.startswith("https://valorant.dyn.riotcdn.net/x/videos/") else media(raw_video)
            link = f' · <a href="{video}" rel="noreferrer">Watch preview</a>' if video else ""
            details.append(f'<li>{escape(item["displayName"])}{link}</li>')
        page(path, skin["displayName"], f'{weapon["displayName"]} cosmetic · {tier}', f'<a href="/skins/">← Skin catalog</a><section class="hero">{hero_art}</section><p>{price_note}</p><h2>Upgrade levels and variants</h2><ul>{"".join(details)}</ul>')
        collection,base_price,has_video = escape(meta['collection']),meta['price'] or 0,int(bool(meta['video']))
        card = f'<a class="card" data-collection="{collection}" data-price="{base_price}" data-preview="{has_video}" data-weapon="{w}" data-tier="{tier}" href="/{path}/">{art}<small>{w} / {tier}</small><strong>{name}</strong></a>'
        group.append(card)
        if name in ("Oni Phantom","Prime Vandal","Reaver Operator"):
            featured.append(card)
    cards.extend(group)
    page("weapons/" + weapon["uuid"], weapon["displayName"] + " skins", "Explore this weapon’s finishes, variants and upgrade previews.", '<div class="grid">' + "".join(group) + "</div>")
def options(items):
    return "".join(f"<option>{escape(x)}</option>" for x in sorted(set(items)))
filters = '<section class="filters"><label>Skin name<input id="q" type="search" placeholder="Search skins"></label><label>Weapon<select id="weapon"><option value="">All weapons</option>'+options(w["displayName"] for w in weapons)+'</select></label><label>Edition<select id="tier"><option value="">All editions</option>'+options([*tiers.values(),"Unclassified"])+'</select></label><label>Collection name<input id="collection"></label><label>Preview<select id="animation"><option value="">Any</option><option value="1">Video available</option><option value="0">No video</option></select></label><label>Animation upgrade<select id="animation-level"><option value="">Any</option><option value="yes">Animation level listed</option><option value="no">No listed animation level</option></select></label><label>Base price<select id="cost-filter"><option value="">Any</option><option value="875">875 VP</option><option value="1275">1,275 VP</option><option value="1750">1,750 VP</option><option value="4350">4,350 VP</option><option value="2175">2,175 VP</option><option value="2375">2,375 VP</option><option value="2550">2,550 VP</option><option value="5350">5,350 VP</option><option value="1775">1,775 VP</option><option value="3550">3,550 VP</option><option value="0">Unknown</option></select></label></section>'
for offset in range(0,len(cards),48):
    number=offset//48+1
    path="skins" if number==1 else f"skins/page/{number}"
    links=[]
    if number>1: links.append('<a href="'+('/skins/' if number==2 else f'/skins/page/{number-1}/')+'">Previous page</a>')
    if offset+48<len(cards): links.append(f'<a href="/skins/page/{number+1}/">Next page</a>')
    intro="Browse weapon finishes by weapon, edition, preview, collection name and documented VP price."
    title="VALORANT skin database" if number==1 else f"VALORANT skin database · page {number}"
    body=filters+f'<p id="count" aria-live="polite">{offset+1}–{min(offset+48,len(cards))} of {len(cards)} skins</p><div id="skin-results" class="grid">'+''.join(cards[offset:offset+48])+'</div><nav id="static-pages" aria-label="Catalog pages">'+' '.join(links)+'</nav><div id="filter-pages"></div><script type="module" src="/catalog.js"></script>'
    page(path,title,intro,body)
page("","The skin archive","Explore VALORANT weapon finishes, from the first upgrade to the last variant.",'<a class="cta" href="/skins/">Browse '+str(len(cards))+' skins →</a><h2>Collection highlights</h2><div class="grid">'+"".join(featured)+'</div><h2>Browse by weapon</h2><div class="links">'+"".join(f'<a href="/weapons/{w["uuid"]}/">{escape(w["displayName"])}</a>' for w in weapons)+'</div>')
bundles = read("bundles")
for offset in range(0,len(bundles),24):
    number=offset//24+1
    path="bundles" if number==1 else f"bundles/page/{number}"
    group=[]
    for bundle in bundles[offset:offset+24]:
        base=bundle["uuid"] in {"2116a38e-4b71-f169-0d16-ce9289af4bfa","ebfb909d-45ba-c514-3369-55bf014ba293"}
        price='<a href="https://valorant.fandom.com/wiki/Store">7,100 VP original bundle</a>' if base else 'Bundle price unavailable'
        group.append('<article class="card" id="entry-'+escape(bundle["uuid"])+'">'+picture(bundle["displayIcon"],bundle["displayName"])+'<strong>'+escape(bundle["displayName"])+'</strong><small>'+price+'</small></article>')
        search_index.append([bundle["displayName"]+" · bundle","/"+path+"/#entry-"+bundle["uuid"]])
    links=[]
    if number>1:links.append('<a href="'+('/bundles/' if number==2 else f'/bundles/page/{number-1}/')+'">Previous bundles</a>')
    if offset+24<len(bundles):links.append(f'<a href="/bundles/page/{number+1}/">More bundles</a>')
    page(path,"Bundle archive" if number==1 else f"Bundle archive · page {number}","Browse collection artwork and documented original bundle prices.",'<div class="grid">'+"".join(group)+'</div><nav aria-label="Bundle pages">'+' '.join(links)+'</nav>')
page("calculator","VP calculator","Estimate a group of purchases using your own unit price and quantity. Discounts and upgrades can change actual spending.",'<label>Unit price in VP<input id="price" type="number" min="0" step="1"></label><label>Quantity<input id="qty" type="number" min="1" step="1" value="1"></label><output id="total" aria-live="polite"></output>')
page("connect","Account connection","Automatic inventory import is unavailable.",'<p>Riot Sign On requires production approval. The public API directory does not document an owned-skins endpoint. This build accepts no account credentials and cannot verify or refresh an account.</p><a href="/security/">How data is handled →</a>')
page("alternative","Free Explorant alternative in development","Compare free collection planning, privacy controls and inventory access before choosing a showcase platform.",'<h2>Account showcases</h2><p>Automatic ownership remains pending. Players can share a self-reported inventory snapshot on community-enabled hosts. The catalog shows game content, not your purchases. Rangefolio publishes its AGPL source and provides a portable deletion key for each shared profile. Explorant’s landing page requires JavaScript. Its authenticated import, retention, current fees and refresh behavior were unverified in this review. Compare those terms directly on <a href="https://explorant.space/">Explorant’s website</a> before connecting an account.</p><a href="/skins/">Explore the catalog →</a>')
page("security","Security and Transparency","Browsing the archive requires no login.",'<p>The site has no account database, analytics, advertising, password fields or free-text submissions. Theme, wishlist and dream selections stay in your browser. The dashboard can delete collections. Inventory snapshot files are processed in memory. Shared dream links include the selected cosmetic IDs in the URL fragment. Clearing site data removes local preferences. Media requests disclose your IP address to the media host. Your hosting provider can also record access logs.</p><p>Catalog metadata comes from Valorant-API. Preview videos open on its media host. The optional community server stores explicitly published cosmetic IDs, a hash of each deletion key and aggregate ratings. It suppresses application request logs. Save the private deletion file to manage a published profile after changing browsers. Anyone who has this file can delete that profile. Clearing browser storage alone leaves published profiles online. No Riot tokens are requested.</p>')
page("source","Source code","Rangefolio’s application source is available under the GNU AGPL version 3.",'<a class="cta" href="/source.zip">Download application source</a><p>Game metadata and artwork are separate from the application license.</p>')
generate(page,read,out,picture,tiers)
release_pages(page,urls,out)
for kind in ("agents","maps"):
    search_index.extend([[item["displayName"]+" · "+kind, "/"+kind+"/#entry-"+item["uuid"]] for item in read(kind)])
(out/"search.json").write_text(json.dumps(search_index,ensure_ascii=False),encoding="utf8")
page("404","Page not found","This address does not match a page in the archive.",'<a href="/">Return to the archive</a>')
(out/"404.html").write_bytes((out/"404/index.html").read_bytes())
(out/"robots.txt").write_text("User-agent: *\nAllow: /\n"+("Sitemap: "+origin+"/sitemap.xml\n" if origin else ""))
if origin:
    (out/"sitemap.xml").write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join("<url><loc>"+escape(origin+p)+"</loc></url>" for p in urls if p not in ("/404/","/dashboard/","/showcase/","/profile/"))+"</urlset>")
elif (out/"sitemap.xml").exists():
    (out/"sitemap.xml").unlink()
import shutil
import zipfile
riot_verification = os.environ.get("RIOT_SITE_VERIFICATION")
if riot_verification:
    if any(c.isspace() for c in riot_verification):
        raise ValueError("Riot verification must be the exact string without whitespace")
    (out/"riot.txt").write_bytes(riot_verification.encode("utf8"))
else:
    (out/"riot.txt").unlink(missing_ok=True)
(out/"_routes.json").write_text('{"version":1,"include":["/api/*"],"exclude":[]}',encoding="utf8")
for asset in ("catalog.js","beta.js","social.png","app.js","studio.js","providers.js","community.js","sw.js","style.css","_headers","manifest.json","icon192.png","icon512.png"):
    shutil.copyfile(root/asset,out/asset)
with zipfile.ZipFile(out/"source.zip","w",zipfile.ZIP_DEFLATED) as archive:
    sources = """functions/api/[[route]].js deploy/cloudflare/0001.sql CLOUDFLARE.md catalog.js beta.py beta.js social.png build.py RIOT_APPLICATION.md LAUNCH.md BETA_HOSTING.md refresh_cosmetics.py audit_release.mjs test_distribution.py test_beta.mjs package_review.py release/TEST_RESULTS.md release/audit-package.json release/audit-package-lock.json deploy/nginx.conf deploy/rangefolio.service deploy/release.sh .github/workflows/deploy.yml .github/workflows/refresh.yml studio.py server.py refresh_patches.py refresh_status.py verify.py test_service.py
    test_provider.mjs browser_tests.mjs app.js studio.js providers.js community.js sw.js style.css manifest.json
    icon192.png icon512.png _headers .env.example .gitignore LICENSE README.md PROJECT_PLAN.md CHANGELOG.md
    SECURITY.md CONTRIBUTING.md CODE_OF_CONDUCT.md integration.md DEPLOYMENT.md .github/workflows/verify.yml""".split()
    for thumb in thumbnails.values():
        archive.write(thumb,"thumbs/"+thumb.name)
    for name in sources:
        archive.write(root/name,name)
    for name in ("agents","bundles","competitivetiers","contenttiers","maps","patches","status","version","weapons"):
        archive.write(root/"data"/(name+".json"),"data/"+name+".json")
print(f"{len(cards)} skin records, {len(urls)} pages")