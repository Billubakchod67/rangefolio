"""Public catalog annotations, guide pages and indexable onboarding."""
from html import escape
import json

ONI = {"Oni Shorty":1775,"Oni Bucky":1775,"Oni Guardian":1775,"Oni Phantom":1775,"Oni Claw":3550}
PRICES = dict(ONI)
for family,names,cost in [("Prime","Classic Spectre Guardian Vandal",1775),("Prime","Axe",3550),("Reaver","Sheriff Guardian Vandal Operator Ghost Spectre Phantom Odin Bandit",1775),("Reaver","Knife",3550),("Reaver","Karambit",4350),("Recon","Ghost Spectre Guardian Phantom",1775),("Recon","Balisong",3550),("Reverie","Classic Guardian Phantom Marshal",875),("Reverie","Sword",1750),("Minima","Sheriff Spectre Phantom Operator Ares Ghost Bulldog Vandal Marshal",1275),("Minima","Karambit",3550)]:
    PRICES.update({family+" "+suffix:cost for suffix in names.split()})
# Individually listed collection entries; do not substitute edition defaults.
for family, weapons, cost in [
    ("Altitude","Sheriff Bucky Vandal Odin",1275),
    ("Aperture","Ghost Bulldog Phantom Outlaw",1275),
    ("Araxys","Shorty Bulldog Vandal Operator Sheriff Guardian Phantom Outlaw",2175),
    ("Aristocrat","Sheriff Stinger Bulldog Vandal Ares",1275),
    ("Avalanche","Classic Spectre Phantom Vandal Marshal",1275),
    ("Ayakashi","Ghost Phantom",2375),
    ("Black.Market","Classic Bulldog Vandal Marshal",1775),
    ("Galleria","Classic Bucky Guardian Phantom Marshal",875),
    ("Glitchpop","Frenzy Judge Bulldog Odin Classic Phantom Vandal Operator",2175),
    ("Gravitational Uranium Neuroblaster","Classic Spectre Bucky Operator",1775),
    ("Helix","Spectre Phantom",1775),
    ("Holomoku","Frenzy Bulldog Vandal Outlaw",1275),
    ("Holo Meridian","Sheriff Judge Vandal Operator",2175),
    ("Ruination","Ghost Spectre Guardian Phantom",2175),
    ("Rupture","Ghost Spectre Judge Bulldog Marshal",875),
    ("Rush","Frenzy Judge Bulldog Phantom Ares",875),
    ("Sakura","Classic Sheriff Stinger Vandal Ares",1275),
]:
    PRICES.update({family+" "+weapon:cost for weapon in weapons.split()})
PRICES.update({"Glitchpop Dagger":4350,"Glitchpop Axe":4350,"Aperture Stiletto":2550,
               "Altitude Knuckle Knife":2550,"Araxys Bio Harvester":4350,
               "Araxys Bio-Atomizers":5350,"Helix Daggers":4350,"Kaimana":2550,
               "Kogitsune":5350,"Black.Market Butterfly Knife":3550,"Holoflare":4350})
SOURCE = "https://valorant.fandom.com/wiki/Oni_Collection"
def metadata(skin, weapon):
    name=skin["displayName"]
    suffix=" "+weapon
    collection=name[:-len(suffix)] if name.endswith(suffix) else ("Oni" if name=="Oni Claw" else "")
    videos=[v.get("streamedVideo") for v in skin["levels"]+skin["chromas"]]
    video=next((v for v in videos if v and v.startswith(("https://media.valorant-api.com/","https://valorant.dyn.riotcdn.net/x/videos/"))),None)
    return dict(animated=any((v.get("levelItem") or "").endswith("::Animation") for v in skin["levels"]),price=PRICES.get(name),collection=collection,video=video)
GUIDES=[
("inventory-checker","Free VALORANT inventory checker","Open a Rangefolio snapshot to inspect its cosmetic IDs on your device.","A snapshot can establish which catalog entries a file contains. Its author can edit it. Riot-verified ownership is unavailable. Open the file in the dashboard, review the normalized list, then decide whether to share it.","dashboard","Open dashboard"),
("inventory-calculator","VALORANT inventory calculator","Estimate a collection’s replacement cost in VP.","Open a snapshot. Documented base prices fill automatically where available. Add known prices to the remaining rows. The result shows the coverage count. Discounts, upgrades and bundles can change actual spending.","dashboard","Estimate collection"),
("crosshair-generator","VALORANT crosshair generator","Build a primary crosshair and copy its import string.","Choose a preset, adjust inner-line length and gap, and copy the code. In VALORANT, open Settings → Crosshair → Import Profile Code. Compare the color and line dimensions in the Practice Range. Record the game build before reporting a mismatch.","tools/#reticle","Build crosshair"),
("sensitivity-converter","VALORANT sensitivity converter","Keep the same effective sensitivity when switching mouse DPI.","Multiply your old sensitivity by old DPI and divide by new DPI. For example, 800 DPI at 0.4 gives 320 eDPI. Changing to 1600 DPI calls for 0.2. Use the same game and input settings for this conversion.","tools/#mouse","Convert sensitivity"),
("battle-pass-calculator","VALORANT battle pass calculator","Find the daily XP pace for your target.","Enter remaining XP to your chosen reward and days left in the act. The planner rounds up to a whole XP per day. Recalculate after earning weekly mission XP.","tools/#pace","Plan XP"),
("vp-calculator","VALORANT VP calculator","Estimate how many regional VP packs cover a purchase.","Subtract your current balance, enter the VP in one pack including its bonus, and enter its local price. The result rounds up to full packs. Changing the currency changes formatting only.","tools/#purchase","Estimate packs")]
def release_pages(page,urls,out):
    page("privacy","Privacy Policy","How Rangefolio handles data and how you can remove it.",'<h2>Collection and purpose</h2><p>Local inventories, favorites and preferences stay on your device unless you choose to publish. Publishing stores cosmetic IDs and a hash of a deletion key. Feedback stores aggregate anonymous ratings. We collect no Riot credentials and do not sell personal data or serve ads.</p><h2>Providers</h2><p>Cloudflare delivers the hosted site and stores published profiles. Infrastructure and remote media providers can process connection data such as IP addresses. Requests to media hosts are necessary to show their assets.</p><h2>Retention and removal</h2><p>Clear browser data to remove local favorites. Save your private deletion file and use the dashboard to revoke a shared profile. Public copies previously saved by others can persist. For privacy concerns use the maintainer contact on the GitHub repository.</p><a href="/security/">Security and Transparency</a>')
    page("terms","Terms of Service","Terms for using Rangefolio’s free community tools.",'<h2>Use of the service</h2><p>Publish only material you have permission to share. Do not submit account credentials, abuse feedback, impersonate other players or interfere with the service. Deletion files grant control over their profiles. Keep them private.</p><h2>Information and availability</h2><p>Cosmetic snapshots are self-reported. Historical prices may vary from current offers and are provided for planning. Rangefolio is an independent fan project. Riot game content belongs to its owners. AGPL-3.0 governs the original source code. The free hosted service may change or become unavailable.</p><a href="/privacy/">Privacy Policy</a>')
    for slug,title,desc,body,target,action in GUIDES:
        page(slug,title,desc,f'<section class="panel"><p>{escape(body)}</p><a class="cta" href="/{target}">{action}</a></section>'.replace('/dashboard"','/dashboard/"'))
    page("start","Getting started","Choose how you want to use Rangefolio.",'<div class="grid">'+''.join('<a class="card" href="/'+slug+'/"><strong>'+title+'</strong><p>'+desc+'</p></a>' for slug,title,desc,*_ in GUIDES)+'</div>')
