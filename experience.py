"""Rangefolio navigation and editorial surfaces."""
from html import escape

def icon(name):
    return f'<svg class="glyph" aria-hidden="true" width="20" height="20"><use href="/design/icons.svg#{name}"/></svg>'

def masthead(path,github):
    from atmosphere import controls
    def item(url,label,glyph):
        active=' aria-current="page"' if path.split("/")[0]==url.strip("/") else ""
        return f'<a href="{url}"{active}>{icon(glyph)}{label}</a>'
    git_shortcut = github.replace('>GitHub</a>',' title="GitHub source" aria-label="GitHub source">'+icon('code-xml')+'</a>').replace('<a href=','<a class="icon-button github-shortcut" href=')
    return f'''<header class="masthead"><a class="brand" href="/"><img src="/design/mark.svg" alt="" width="38" height="38">Rangefolio<span>.</span></a>
    <nav class="desktop-nav" aria-label="Main navigation">{item('/skins/','Skins','crosshair')}{item('/bundles/','Collections','layers')}{item('/tools/','Tools','sliders-horizontal')}{item('/locker/','Simulator','archive')}<details class="nav-drop"><summary>Explore {icon('chevron-down')}</summary><div>{item('/agents/','Agents','users')}{item('/maps/','Maps','map')}{item('/patches/','Patch notes','activity')}{item('/status/','Server status','radio')}{item('/start/','Player guide','map')}</div></details></nav>
    <div class="site-search">{icon('search')}<input type="search" id="global-search" aria-label="Search Rangefolio" placeholder="Search anything"><kbd>/</kbd><div id="global-results"></div></div>
    <div class="nav-actions">{controls()}{git_shortcut}<a class="icon-button favorite-shortcut" href="/dashboard/#favorites" aria-label="Favorites">{icon('heart')}</a><button id="theme" class="icon-button" aria-label="Switch theme">{icon('sun')}</button><a class="locker-link" href="/dashboard/">My locker {icon('arrow-up-right')}</a></div>
    <details class="mobile-nav"><summary aria-label="Open navigation">{icon('menu')}</summary><nav aria-label="Mobile navigation">{item('/skins/','Skins','crosshair')}{item('/bundles/','Collections','layers')}{item('/tools/','Tools','sliders-horizontal')}{item('/locker/','Simulator','archive')}{item('/dashboard/','My locker','heart')}{item('/agents/','Agents','users')}{item('/maps/','Maps','map')}{item('/start/','Player guide','map')}{github}</nav></details></header>'''

def footer(github):
    return f'''<footer class="site-footer"><div><a class="brand" href="/"><img src="/design/mark.svg" width="34" height="34" alt="">Rangefolio<span>.</span></a><p>The open-source VALORANT collection companion.</p>{github}</div><div><strong>Explore</strong><a href="/skins/">Skin database</a><a href="/bundles/">Collection archive</a><a href="/tools/">Player tools</a><a href="/locker/">Locker simulator</a><a href="/alternative/">Explorant alternative</a></div><div><strong>Transparency</strong><a href="/security/">Security &amp; transparency</a><a href="/privacy/">Privacy Policy</a><a href="/terms/">Terms of Service</a><a href="/feedback/">Feedback</a><a href="/source/">Source code</a></div><p class="footer-note">Independent fan project. VALORANT and its game artwork belong to Riot Games.</p></footer>'''

def tool_links():
    tools=[
        ("crosshair-generator","Crosshair studio","Design and copy your crosshair.","crosshair","cyan"),
        ("inventory-calculator","Inventory value","Price a personal collection.","layers","gold"),
        ("sensitivity-converter","Sensitivity converter","Match your aim across DPI settings.","mouse","violet"),
        ("battle-pass-calculator","Battle pass planner","Calculate the XP you need each day.","activity","green"),
        ("vp-calculator","VP calculator","Plan your next VP purchase.","calculator","red"),
    ]
    return '<div class="tool-grid">'+''.join(f'<a class="tool-tile accent-{color}" href="/{path}/"><span class="tool-icon">{icon(glyph)}</span><strong>{title}</strong><p>{description}</p>{icon("arrow-up-right")}</a>' for path,title,description,glyph,color in tools)+'</div>'

def home(featured, bundles, picture, count, version):
    wanted=["Oni","Prime","Reaver"]
    collection_tiles=[]
    for name in wanted:
        ix=next((i for i,b in enumerate(bundles) if b["displayName"]==name),None)
        if ix is None: continue
        bundle=bundles[ix]
        path="/bundles/" if ix<24 else f"/bundles/page/{ix//24+1}/"
        collection_tiles.append(f'<a class="collection-tile" href="{path}#entry-{bundle["uuid"]}">{picture(bundle["displayIcon"],name)}<strong>{name} {icon("arrow-up-right")}</strong></a>')
    return f'''<section class="landing-hero"><div class="hero-copy"><p class="kicker"><span></span> VALORANT COLLECTION COMPANION</p><h1>Build your<br><em>dream locker.</em></h1><p class="hero-summary">Explore weapon skins, plan your collection, and fine-tune your game. Free and open source.</p><div class="hero-actions"><a class="cta" href="/skins/">{icon("crosshair")} Explore skins</a><a class="secondary" href="/locker/">Open simulator {icon("arrow-up-right")}</a></div><p class="hero-facts"><strong>{count:,}</strong> catalog skins <span></span> Patch {escape(version)}</p></div>
    <div class="hero-visual"><div class="hero-orbit"></div><img class="hero-agent" src="/design/jett.webp" alt="Jett from VALORANT" width="820" height="820" fetchpriority="high"><div class="hero-name"><span>DUELIST</span><strong>JETT</strong></div></div></section>
    <section class="landing-section"><div class="section-head"><div><p class="kicker">THE SKIN ARCHIVE</p><h2>Featured skins</h2></div><a href="/skins/">View skin database {icon("arrow-up-right")}</a></div><div class="grid featured-grid">{''.join(featured)}</div></section>
    <section class="landing-section panel locker-teaser"><div><p class="kicker">LOCKER SIMULATOR</p><h2>One slot. A different look.</h2><p>Try variants, fit your VP budget, and save alternate loadouts.</p><a class="cta" href="/locker/">{icon("archive")} Build a loadout</a></div><div class="grid featured-grid">{''.join(featured)}</div></section>
    <section class="landing-section" id="recent-section" hidden><h2>Recently viewed</h2><ul class="recent-list" id="recent-skins"></ul></section>
    <section class="landing-section"><div class="section-head"><div><p class="kicker">COLLECTION ARCHIVE</p><h2>Collection spotlight</h2></div><a href="/bundles/">Browse collections {icon("arrow-up-right")}</a></div><div class="grid spotlight">{''.join(collection_tiles)}</div></section>
    <section class="landing-section"><div class="section-head"><div><p class="kicker">PLAYER UTILITIES</p><h2>Fine-tune your setup.</h2></div><a href="/tools/">All player tools {icon("arrow-up-right")}</a></div>{tool_links()}</section>
    <section class="trust-strip"><a href="/source/">{icon("code-xml")}<span><strong>Free and open source</strong><small>AGPL-3.0 · No subscriptions</small></span></a><a href="/security/">{icon("shield-check")}<span><strong>No Riot passwords</strong><small>Manual collections stay on your device</small></span></a><a href="/privacy/">{icon("lock-keyhole")}<span><strong>No data selling</strong><small>Choose what you share</small></span></a></section>'''

def skin_card(uuid,name,weapon,tier,art,price,video):
    edition=escape(tier.split()[0].lower())
    price_label=f"{price:,} VP" if price is not None else "VP price unknown"
    return f'''<article class="card skin-card edition-{edition}" data-skin="{uuid}"><a class="skin-art" href="/skins/{uuid}/" aria-label="{name} details">{art}</a><div class="skin-copy"><div class="skin-meta"><small>{weapon}</small><small class="edition">{escape(tier)}</small></div><a class="skin-name" href="/skins/{uuid}/"><strong>{name}</strong></a><span class="skin-price">{price_label}</span></div><div class="skin-actions">
    <button data-action="favorite" aria-label="Favorite {name}" title="Favorite" aria-pressed="false">{icon("heart")}</button><button data-action="preview" aria-label="Preview {name}" title="Quick preview">{icon("play")}</button><button data-action="compare" aria-label="Compare {name}" title="Compare">{icon("columns-2")}</button><button data-action="collection" aria-label="Add {name} to collection" title="Add to collection">{icon("plus")}</button></div></article>'''
