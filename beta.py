"""Public catalog annotations, guide pages and indexable onboarding."""
from html import escape
import json

ONI = {"Oni Shorty":1775,"Oni Bucky":1775,"Oni Guardian":1775,"Oni Phantom":1775,"Oni Claw":3550}
PRICES = dict(ONI)
for family,names,cost in [("Prime","Classic Spectre Guardian Vandal",1775),("Prime","Axe",3550),("Reaver","Sheriff Guardian Vandal Operator Ghost Spectre Phantom Odin Bandit",1775),("Reaver","Knife",3550),("Reaver","Karambit",4350),("Recon","Ghost Spectre Guardian Phantom",1775),("Recon","Balisong",3550),("Reverie","Classic Guardian Phantom Marshal",875),("Reverie","Sword",1750),("Minima","Sheriff Spectre Phantom Operator Ares Ghost Bulldog Vandal Marshal",1275),("Minima","Karambit",3550)]:
    PRICES.update({family+" "+suffix:cost for suffix in names.split()})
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
    for slug,title,desc,body,target,action in GUIDES:
        page(slug,title,desc,f'<section class="panel"><p>{escape(body)}</p><a class="cta" href="/{target}">{action}</a></section>'.replace('/dashboard"','/dashboard/"'))
    page("start","Getting started","Choose how you want to use Rangefolio.",'<div class="grid">'+''.join('<a class="card" href="/'+slug+'/"><strong>'+title+'</strong><p>'+desc+'</p></a>' for slug,title,desc,*_ in GUIDES)+'</div>')
