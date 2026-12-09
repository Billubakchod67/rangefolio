"""Page palette and accessible, local-only atmosphere controls."""
from experience import icon

def palette(path, collection=""):
    themes = {
        "skins":"nebula", "weapons":"nebula", "bundles":"cyber", "dashboard":"gold",
        "locker":"forge","crosshair-generator":"arctic","inventory-calculator":"gold",
        "battle-pass-calculator":"emerald","sensitivity-converter":"magenta",
        "agents":"agent","maps":"maps","tools":"arctic","calculator":"crimson","vp-calculator":"crimson",
    }
    for name in ("kuronami","reaver","prime","rgx","elderflame","glitchpop","oni"):
        if collection.casefold().startswith(name):
            return name
    return themes.get(path.split("/")[0],"cinema")

def scene():
    return '<div class="atmosphere" aria-hidden="true"><div class="aura"></div><div class="atmosphere-grid"></div><div class="starlight"></div><div class="light-streak"></div></div>'

def controls():
    return f'''<details class="atmosphere-controls"><summary title="Atmosphere settings" aria-label="Atmosphere settings">{icon("settings")}</summary>
    <div class="atmosphere-panel"><strong>Site atmosphere</strong>
    <label>Palette<select id="scene-preset"><option value="auto">Default cinematic</option><option value="crimson">Crimson energy</option><option value="cyber">Neon cyberpunk</option><option value="nebula">Purple nebula</option><option value="arctic">Arctic blue</option><option value="gold">Golden luxury</option><option value="emerald">Emerald energy</option><option value="minimal">Minimal static</option></select></label>
    <label>Intensity<input id="scene-intensity" type="range" min="0" max="100" value="72"></label>
    <label><input type="checkbox" id="scene-motion" checked> Animate background</label></div></details>'''
