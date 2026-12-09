"""Build the public cosmetic index and the manual loadout planner shell."""
import json
from html import escape
from experience import icon

GROUPS={"Sidearm":"Sidearms","SMG":"SMGs","Shotgun":"Shotguns","Rifle":"Rifles","Sniper":"Sniper rifles","Heavy":"Machine guns","Melee":"Melee"}
THEMES={
    "Red":("oni","reaver","elderflame","araxys"),
    "Purple":("reaver","kuronami","singularity","nebula"),
    "Gold":("prime","sovereign","imperium","champions"),
    "Futuristic":("rgx","glitchpop","protocol","ion","spectrum"),
    "Minimal":("minima","prism","daydreams","sakura"),
}
def matching_themes(name):
    name=name.casefold()
    return [theme for theme,prefixes in THEMES.items() if name.startswith(prefixes)]

def asset(url,video=False):
    if url and (url.startswith("https://media.valorant-api.com/") or video and url.startswith("https://valorant.dyn.riotcdn.net/x/videos/")):
        return url
    return None

def generate_locker(page,read,out,picture):
    groups={group:[] for group in GROUPS.values()}
    for w in read("weapons"):
        group=GROUPS.get(w["category"].rsplit("::",1)[-1])
        if group is None:continue
        name=w["displayName"]
        groups[group].append(dict(name=name,art=asset(w["displayIcon"]),buddy=group!="Melee"))
        skins={}
        for skin in w["skins"]:
            record=dict(
                variants=[dict(name=x["displayName"],art=asset(x["fullRender"] or x["displayIcon"]),video=asset(x.get("streamedVideo"),True)) for x in skin["chromas"]],
                levels=[dict(name=x["displayName"],art=asset(x["displayIcon"]),video=asset(x.get("streamedVideo"),True)) for x in skin["levels"]]
            )
            skins[skin["uuid"]]=record
        directory=out/"locker-data";directory.mkdir(exist_ok=True)
        (directory/(name+".json")).write_text(json.dumps(skins,ensure_ascii=False,separators=(",",":")),encoding="utf8")
    buddies=[dict(id=b["uuid"],name=b["displayName"],art=asset(b.get("displayIcon"))) for b in read("buddies")]
    (out/"locker-data/index.json").write_text(json.dumps(dict(groups=groups,buddies=buddies),ensure_ascii=False,separators=(",",":")),encoding="utf8")
    rank_opts="".join(f"<option>{escape(t)}</option>" for t in ("Select Edition","Deluxe Edition","Premium Edition","Exclusive Edition","Ultra Edition"))
    theme_opts="".join(f"<option>{escape(theme)}</option>" for theme in THEMES)
    static="".join(f'<a href="#{group.lower().replace(" ","-")}">{escape(group)}</a>' for group in groups)
    page("locker","VALORANT locker simulator","Build a dream loadout, compare collections and preview cosmetic upgrades. Manual collections are self-reported and saved on this device.",f"""
<div class="locker-toolbar panel">
  <label>Saved loadouts<select id="loadout-select"></select></label><label>Loadout name<input id="loadout-name" maxlength="48"></label>
  <div class="workspace-actions"><button id="loadout-new">{icon("plus")} New</button><button id="loadout-duplicate">{icon("layers")} Duplicate</button><button id="loadout-delete">Delete</button><button id="loadout-share">{icon("share-2")} Copy link</button><button id="loadout-export">Export PNG</button></div>
</div>
<div class="locker-workbench">
<aside class="locker-side">
  <section class="feature-panel"><h2>{icon("layers")} Collection value</h2><output id="loadout-value" aria-live="polite">0 VP</output><p id="loadout-coverage">Select weapon skins to start.</p><details><summary>Regional pack estimate</summary><label>VP per pack<input id="locker-pack" type="number" min="1" step="1"></label><label>Local price per pack<input id="locker-pack-cost" type="number" min="0" step="0.01"></label><label>Currency<select id="locker-currency">{''.join(f'<option>{c}</option>' for c in ("USD","PKR","EUR","GBP","INR","AUD","BRL","JPY"))}</select></label><output id="locker-regional" aria-live="polite"></output></details></section>
  <section class="feature-panel"><h2>{icon("sliders-horizontal")} Smart builder</h2><label>Collection style<select id="builder-theme"><option value="">Any style</option>{theme_opts}</select></label><p>Style presets match curated cosmetic collection families.</p><label>Collection family<input id="builder-family" list="locker-families" placeholder="e.g. Oni"><datalist id="locker-families"></datalist></label><label>Edition<select id="builder-tier"><option value="">Any edition</option>{rank_opts}</select></label><label>VP budget<input id="builder-budget" type="number" min="0" step="1" placeholder="Optional"></label><label><input type="checkbox" id="builder-favorites"> Use only favorites</label><div class="workspace-actions"><button id="builder-fill">Fill empty slots</button><button id="builder-random">Randomize all</button></div></section>
  <section class="feature-panel"><h2>{icon("columns-2")} Compare</h2><label>Compare with<select id="loadout-compare"></select></label><div id="loadout-diff"></div></section>
</aside>
<div class="locker-collection"><div class="section-head"><h2>Weapon slots</h2></div><nav class="links" aria-label="Weapon categories">{static}</nav><p id="locker-message" role="status"></p><div id="locker-slots" aria-busy="true"><div class="locker-skeleton"><span></span><span></span><span></span></div></div></div></div>
<dialog id="slot-dialog" class="preview-dialog slot-dialog" aria-labelledby="slot-title"><button id="slot-close" class="preview-close" aria-label="Close skin picker">{icon("x")}</button><h2 id="slot-title"></h2>
<div class="slot-picker"><div><label>Find a compatible skin<input id="slot-search" type="search"></label><label>Edition<select id="slot-tier"><option value="">Any edition</option>{rank_opts}</select></label><div id="slot-results" class="slot-results"></div><button id="slot-more">More skins</button></div>
<div class="slot-preview"><h3 id="slot-skin">Choose a skin</h3><div id="slot-art"></div><div id="slot-settings" hidden><label>Variant<select id="slot-variant"></select></label><label>Preview upgrade<select id="slot-level"></select></label><button id="slot-play">Play preview</button> <button id="slot-favorite">{icon("heart")} Favorite</button><label id="slot-buddy-label">Gun buddy<select id="slot-buddy"></select></label><button id="slot-apply" class="cta">Equip in loadout</button></div></div></div></dialog>
<script type="module" src="/locker.js"></script>
<section class="locker-guide panel"><h2>Build your VALORANT dream inventory</h2><p>Choose a slot to browse compatible finishes and preview variants, upgrades and finishers. Use the smart builder to fill empty slots with a collection family or stay within a documented VP budget. Use a share link to send your selected cosmetics without publishing a profile.</p><a href="/collection-builder/">Collection builder guide</a> · <a href="/inventory-calculator/">Inventory value guide</a> · <a href="/dashboard/">Shared profiles and advanced settings</a></section>""")
    page("collection-builder","VALORANT collection builder and loadout generator","Plan a themed VALORANT loadout and estimate documented VP costs.",'''<section class="panel"><h2>Make a matching collection</h2><p>Start with a collection family such as Oni or Prime, then fill empty weapon slots. The locker only selects compatible cosmetics. Some families cover just a few weapons. Use the remaining slots to complete the theme with other finishes.</p><h2>Build within a VP cap</h2><p>Budget mode selects only cosmetics with documented base prices. An existing item with an unknown price must be removed before using budget mode on the remaining slots. Prices exclude upgrades, buddies and discounts.</p><h2>Compare and share</h2><p>Duplicate a loadout to try alternate variants, then compare the two locally. A share link contains the selected names and cosmetic references. Keep the link private if you want the collection to stay private.</p><a class="cta" href="/locker/">Open locker simulator</a></section>''')
