"""Generate the public site from cached Valorant-API snapshots. Python 3.10+."""
import json
import os
import re
import shutil
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, quote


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
def page(path, title, desc, body, collection=None):
    folder = out / path
    folder.mkdir(parents=True, exist_ok=True)
    urls.append("/" + (path + "/" if path else ""))
    if path not in {"404","profile","showcase"}: search_index.append([title,urls[-1]])
    canonical = f'<link rel="canonical" href="{escape(origin + urls[-1])}">' if origin else ""
    structured = '<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"WebSite" if not path else "WebPage","name":title,"description":desc},ensure_ascii=True).replace("<",r"\u003c")+'</script>'
    if path in {"dashboard","showcase","profile","404"}:
        structured += '<meta name="robots" content="noindex">'
    verification="".join(f'<meta name="{tag}" content="{escape(os.environ[var])}">' for var,tag in [("GOOGLE_SITE_VERIFICATION","google-site-verification"),("BING_SITE_VERIFICATION","msvalidate.01")] if not path and os.environ.get(var))
    heading = f'<h1>{escape(title)}</h1><p class="intro">{escape(desc)}</p>' if path else ""
    main_class = "home-main" if not path else "page-main"
    (folder / "index.html").write_text(f"""<!doctype html><html lang="en" data-atmosphere="{palette(path,collection or title)}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} | Rangefolio</title><meta name="description" content="{escape(desc)}"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta name="twitter:card" content="summary_large_image"><meta property="og:image" content="{escape(origin)}/social.png">{canonical}{structured}{verification}<link rel="icon" href="/design/mark.svg"><link rel="manifest" href="/manifest.json"><link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/atmosphere.css"><link rel="stylesheet" href="/locker.css"><script defer src="/atmosphere.js"></script><script defer src="/beta.js"></script><script defer src="/app.js"></script><script type="module" src="/experience.js"></script><body>{scene()}<a class="skip" href="#main">Skip to content</a>{masthead(path,github)}<main id="main" class="{main_class}">{heading}{body}</main>{footer(github)}<dialog class="preview-dialog" id="preview-dialog" aria-labelledby="preview-title"><button type="button" class="preview-close" aria-label="Close preview">{glyph('x')}</button><h2 id="preview-title">Skin preview</h2><div id="preview-media"></div><a id="preview-link">Skin details</a> · <a id="preview-locker" class="secondary">Try in locker</a></dialog><div id="notice" role="status"></div></body></html>""", encoding="utf8")
import sys
sys.path.insert(0, str(root))
from experience import home, masthead, footer, icon as glyph, skin_card
from beta import metadata, release_pages, SOURCE
from studio import generate
from atmosphere import palette, scene
from locker import generate_locker
weapons = read("weapons")
tiers = {x["uuid"]: x["displayName"] for x in read("contenttiers")}
family_members = {}
for weapon in weapons:
    for skin in weapon["skins"]:
        family = metadata(skin,weapon["displayName"])["collection"]
        if family: family_members.setdefault(family,[]).append(skin)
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
        def item_markup(item):
            raw_video = item.get("streamedVideo") or ""
            video = escape(raw_video) if raw_video.startswith("https://valorant.dyn.riotcdn.net/x/videos/") else media(raw_video)
            image = media(item.get("displayIcon") or item.get("fullRender"))
            label = escape(item["displayName"])
            external = f' <a href="{video}">Watch preview</a>' if video else ""
            return f'<li><button type="button" data-detail-image="{image}" data-detail-video="{video}">{label}</button>{external}</li>'
        up = "".join(item_markup(item) for item in levels)
        variants = "".join(item_markup(item) for item in skin["chromas"])
        collection_link = f'<a href="/bundles/#bundle-search">Browse collections</a>'
        if meta["collection"]:
            collection_link = f'<a href="/bundles/?q={quote(meta["collection"])}#bundle-search">Find {escape(meta["collection"])} bundles</a>'
        markup = f'<a class="back-link" href="/skins/">← Skin database</a><div class="detail-layout"><section class="hero" id="detail-media">{hero_art}</section><section class="panel"><h2>Skin details</h2><p>{price_note} · {collection_link}</p><h3>Variants</h3><ul>{variants}</ul><h3>Upgrade timeline</h3><ol class="timeline">{up}</ol><a href="/weapons/{weapon["uuid"]}/">More {w} skins</a></section></div>'
        quick = f'<div class="detail-actions" data-skin="{skin["uuid"]}"><span class="skin-name" hidden>{name}</span><a class="cta" href="/locker/?skin={skin["uuid"]}">Try in locker</a><div class="skin-actions"><button data-action="favorite" aria-label="Favorite {name}" aria-pressed="false">{glyph("heart")}</button><button data-action="compare" aria-label="Compare {name}">{glyph("columns-2")}</button></div></div>'
        family = meta["collection"]
        relatives = [candidate for candidate in family_members.get(family,[]) if candidate["uuid"]!=skin["uuid"] and candidate["displayIcon"]][:3]
        related = "".join(f'<a class="card" href="/skins/{x["uuid"]}/">{picture(x["displayIcon"],x["displayName"])}<strong>{escape(x["displayName"])}</strong></a>' for x in relatives)
        if related: markup += '<h2 class="related-title">Related cosmetics</h2><div class="grid">'+related+"</div>"
        page(path, skin["displayName"], f'{weapon["displayName"]} cosmetic · {tier}', quick+markup, family)
        card = skin_card(skin["uuid"],name,w,tiers.get(skin["contentTierUuid"],"Unclassified"),art,meta["price"],meta["video"])
        group.append(card)
        if name in ("Oni Phantom","Prime Vandal","Reaver Operator"):
            featured.append(card)
    cards.extend(group)
    page("weapons/" + weapon["uuid"], weapon["displayName"] + " skins", "Explore this weapon’s finishes, variants and upgrade previews.", '<div class="grid">' + "".join(group) + "</div>")
def options(items):
    return "".join(f"<option>{escape(x)}</option>" for x in sorted(set(items)))
filters = '<section class="filters"><label>Skin name<input id="q" type="search" placeholder="Search skins"></label><label>Weapon<select id="weapon"><option value="">All weapons</option>'+options(w["displayName"] for w in weapons)+'</select></label><label>Edition<select id="tier"><option value="">All editions</option>'+options([*tiers.values(),"Unclassified"])+'</select></label><details class="filter-advanced" open><summary>Advanced filters</summary><div><label>Collection name<input id="collection"></label><label>Preview<select id="animation"><option value="">Any</option><option value="1">Video available</option><option value="0">No video</option></select></label><label>Animation upgrade<select id="animation-level"><option value="">Any</option><option value="yes">Animation level listed</option><option value="no">No listed animation level</option></select></label><label>Base price<select id="cost-filter"><option value="">Any</option><option value="875">875 VP</option><option value="1275">1,275 VP</option><option value="1750">1,750 VP</option><option value="4350">4,350 VP</option><option value="2175">2,175 VP</option><option value="2375">2,375 VP</option><option value="2550">2,550 VP</option><option value="5350">5,350 VP</option><option value="1775">1,775 VP</option><option value="3550">3,550 VP</option><option value="0">Unknown</option></select></label></div></details></section>'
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
bundles = read("bundles")
page("","Rangefolio VALORANT skins and collection tools","Explore VALORANT weapon skins, build a dream collection and fine-tune your game.",home(featured,bundles,picture,len(cards),read("version")["branch"].removeprefix("release-")))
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
    bundle_search='<section class="filters" id="bundle-search"><label>Find a bundle<input id="bundle-query" type="search"></label></section><div id="bundle-hits" class="grid"></div>'
    page(path,"Bundle archive" if number==1 else f"Bundle archive · page {number}","Browse collection artwork and documented original bundle prices.",bundle_search+'<div id="bundle-grid" class="grid">'+"".join(group)+'</div><nav aria-label="Bundle pages">'+' '.join(links)+'</nav>')
page("calculator","VP calculator","Estimate a group of purchases using your own unit price and quantity. Discounts and upgrades can change actual spending.",'<section class="tool-panel accent-red"><h2>Purchase estimate</h2><label>Unit price in VP<input id="price" type="number" min="0" step="1"></label><label>Quantity<input id="qty" type="number" min="1" step="1" value="1"></label><output id="total" aria-live="polite"></output></section>')
page("connect","Account connection","Automatic inventory import is unavailable.",'<p>Riot Sign On requires production approval. The public API directory does not document an owned-skins endpoint. This build accepts no account credentials and cannot verify or refresh an account.</p><a href="/security/">How data is handled →</a>')
page("alternative","Free Explorant alternative in development","Compare free collection planning, privacy controls and inventory access before choosing a showcase platform.",'<h2>Account showcases</h2><p>Automatic ownership remains pending. Players can share a self-reported inventory snapshot on community-enabled hosts. The catalog shows game content, not your purchases. Rangefolio publishes its AGPL source and provides a portable deletion key for each shared profile. Explorant’s landing page requires JavaScript. Its authenticated import, retention, current fees and refresh behavior were unverified in this review. Compare those terms directly on <a href="https://explorant.space/">Explorant’s website</a> before connecting an account.</p><a href="/skins/">Explore the catalog →</a>')
page("security","Security and Transparency","Browsing the archive requires no login.",f'<div class="trust-strip security-summary"><a href="/source/">{glyph("code-xml")}<span><strong>Open-source software</strong><small>Inspect the code yourself</small></span></a><a href="/connect/">{glyph("shield-check")}<span><strong>No Riot sign-in</strong><small>We do not ask for Riot credentials</small></span></a><a href="/privacy/">{glyph("lock-keyhole")}<span><strong>Sharing is optional</strong><small>Manage what you publish</small></span></a></div><section class="panel"><h2>On your device</h2><p>The site has no account database, analytics, advertising, password fields or free-text submissions. Theme, wishlist and dream selections stay in your browser. The dashboard can delete collections. Inventory snapshot files are processed in memory. Shared dream links include the selected cosmetic IDs in the URL fragment. Clearing site data removes local preferences. Media requests disclose your IP address to the media host. Your hosting provider can also record access logs.</p></section><section class="panel"><h2>When you publish</h2><p>Catalog metadata comes from Valorant-API. Preview videos open on its media host. The optional community server stores explicitly published cosmetic IDs, a hash of each deletion key and aggregate ratings. It suppresses application request logs. Save the private deletion file to manage a published profile after changing browsers. Anyone who has this file can delete that profile. Clearing browser storage alone leaves published profiles online. No Riot tokens are requested.</p></section>')
page("source","Source code","Rangefolio’s application source is available under the GNU AGPL version 3.",'<a class="cta" href="/source.zip">Download application source</a><p>Game metadata and artwork are separate from the application license.</p>')
generate(page,read,out,picture,tiers)
generate_locker(page,read,out,picture)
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
google_verification = root / "verification" / "google3469819445fd45e9.html"
shutil.copyfile(google_verification, out / google_verification.name)
riot_verification = os.environ.get("RIOT_SITE_VERIFICATION")
if riot_verification:
    if any(c.isspace() for c in riot_verification):
        raise ValueError("Riot verification must be the exact string without whitespace")
    (out/"riot.txt").write_bytes(riot_verification.encode("utf8"))
else:
    (out/"riot.txt").unlink(missing_ok=True)
(out/"_routes.json").write_text('{"version":1,"include":["/api/*","/google3469819445fd45e9.html"],"exclude":[]}',encoding="utf8")
shutil.copytree(root/"design",out/"design",dirs_exist_ok=True)
for asset in ("atmosphere.css","atmosphere.js","locker.css","locker.js","locker-model.js","experience.js","catalog.js","beta.js","social.png","app.js","studio.js","providers.js","community.js","sw.js","style.css","_headers","manifest.json","icon192.png","icon512.png"):
    shutil.copyfile(root/asset,out/asset)
with zipfile.ZipFile(out/"source.zip","w",zipfile.ZIP_DEFLATED) as archive:
    sources = """functions/google3469819445fd45e9.html.js verification/google3469819445fd45e9.html test_locker.mjs atmosphere.py atmosphere.css atmosphere.js locker.py locker.js locker-model.js locker.css experience.py experience.js functions/api/[[route]].js deploy/cloudflare/0001.sql CLOUDFLARE.md catalog.js beta.py beta.js social.png build.py RIOT_APPLICATION.md LAUNCH.md BETA_HOSTING.md refresh_cosmetics.py audit_release.mjs test_distribution.py test_beta.mjs package_review.py release/TEST_RESULTS.md release/audit-package.json release/audit-package-lock.json deploy/nginx.conf deploy/rangefolio.service deploy/release.sh .github/workflows/deploy.yml .github/workflows/refresh.yml studio.py server.py refresh_patches.py refresh_status.py verify.py test_service.py
    test_provider.mjs browser_tests.mjs app.js studio.js providers.js community.js sw.js style.css manifest.json
    icon192.png icon512.png _headers .env.example .gitignore LICENSE README.md PROJECT_PLAN.md CHANGELOG.md
    SECURITY.md CONTRIBUTING.md CODE_OF_CONDUCT.md integration.md DEPLOYMENT.md .github/workflows/verify.yml""".split()
    for asset in sorted((root/"design").iterdir()):
        archive.write(asset,asset.relative_to(root))
    for thumb in thumbnails.values():
        archive.write(thumb,"thumbs/"+thumb.name)
    for name in sources:
        archive.write(root/name,name)
    for name in ("agents","buddies","bundles","competitivetiers","contenttiers","maps","patches","status","version","weapons"):
        archive.write(root/"data"/(name+".json"),"data/"+name+".json")
print(f"{len(cards)} skin records, {len(urls)} pages")