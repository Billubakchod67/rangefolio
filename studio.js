import {snapshot, SnapshotFile} from "./providers.js";
const el = id => document.getElementById(id);
function node(tag, text) {
  const n = document.createElement(tag);
  n.textContent = text;
  return n;
}
async function collections() {
  const response = await fetch("/catalog.json");
  if (!response.ok) throw Error();
  const rows = await response.json();
  const index = new Map(rows.map(r => [r.id,r]));
  const known = new Set(index.keys());
  const describe = r => r.name + " · " + r.weapon + " · " + r.tier;
  function list(id, ids, remove, compare = false) {
    el(id).replaceChildren(...ids.map(key => {
      const r = index.get(key);
      const li = node("li", describe(r) + (compare ? " · " + r.levels + " level(s), " + r.variants + " variant(s)" : ""));
      li.dataset.item = key;
      if (compare && r.video) {
        const video=document.createElement("video");
        video.controls=true;video.preload="none";video.src=r.video;
        video.setAttribute("aria-label",r.name+" preview");li.append(video);
      }
      if (remove) {
        const button = node("button","Remove");
        button.setAttribute("aria-label","Remove " + r.name);
        button.onclick = () => remove(key);
        li.append(" ", button);
      }
      return li;
    }));
  }
  if (el("shared")) {
    const input = location.hash.slice(1).split(",");
    if (input.length > 100 || input.some(id => !known.has(id))) {
      el("shared").textContent = "This collection link is empty or invalid.";
    } else list("shared", [...new Set(input)]);
    return;
  }
  const state = {wishes: [], dreams: [], comparison: []};
  let inventory = null;
  for (const name of ["wishes","dreams"]) {
    try {
      state[name] = snapshot(new SnapshotFile(localStorage.getItem("rf-"+name)),known).items;
    } catch {}
  }
  function render() {
    for (const name of Object.keys(state)) list(name,state[name], key => {
      state[name] = state[name].filter(id => id !== key);
      save(name);
    },name === "comparison");
  }
  function save(name) {
    el("url").replaceChildren();
    if (name !== "comparison") {
      try { localStorage.setItem("rf-"+name,JSON.stringify({version:1,items:state[name]})); }
      catch { el("message").textContent = "Browser storage unavailable. Changes last for this visit."; }
    }
    render();
  }
  function search() {
    const term = el("search").value.trim().toLowerCase();
    el("pick").replaceChildren(...rows.filter(r => r.name.toLowerCase().includes(term)).map(r=>new Option(r.name,r.id)));
  }
  el("search").oninput = search;
  search(); render();
  for (const [button,name,max] of [["wish","wishes",2000],["dream","dreams",100],["compare","comparison",4]]) {
    el(button).onclick = () => {
      const id = el("pick").value;
      if (!known.has(id)) return;
      if (state[name].length >= max) { el("message").textContent = "Remove a selection first (limit " + max + ")."; return; }
      if (!state[name].includes(id)) state[name].push(id);
      el("message").textContent = index.get(id).name + " selected.";
      save(name);
    };
  }
  el("roll").onclick = () => {
    const groups = Map.groupBy(rows,r => r.weapon);
    list("loadout",[...groups.values()].map(g=>g[Math.floor(Math.random()*g.length)].id));
  };
  el("share").onclick = () => {
    if (!state.dreams.length) { el("url").textContent = "Add a dream skin first."; return; }
    const link = node("a","Open or copy collection link");
    link.href = "/showcase/#"+state.dreams.join(",");
    el("url").replaceChildren(link);
  };
  el("erase").onclick = () => {
    for (const key of Object.keys(state)) state[key] = [];
    for (const key of ["wishes","dreams"]) localStorage.removeItem("rf-"+key);
    inventory = null; el("file").value = ""; el("export").disabled = true;
    for (const key of ["inventory","loadout","url","valuation"]) el(key).replaceChildren();
    el("message").textContent = "Collections cleared.";
    render();
  };
  el("export").disabled = true;
  el("file").onchange = async () => {
    const file = el("file").files[0];
    inventory = null; el("export").disabled = true; el("inventory").replaceChildren(); el("valuation").textContent = "";
    try {
      if (!file || file.size > 100000) throw Error();
      const clean = snapshot(new SnapshotFile(await file.text()),known);
      if (el("file").files[0] !== file) return;
      inventory = clean;
      list("inventory",inventory.items);
      const inputs = [];
      function valueInventory() {
        const priced = inputs.filter(input => input.value !== "");
        if (priced.some(input => !input.validity.valid)) {
          el("valuation").textContent = "Use whole VP amounts from 0 to 1,000,000."; return;
        }
        const total = priced.reduce((sum,input)=>sum+input.valueAsNumber,0);
        el("valuation").textContent = total.toLocaleString()+" VP · "+priced.length+" of "+inputs.length+" items priced";
      }
      for (const row of el("inventory").children) {
        const label = node("label","Known VP price for "+index.get(row.dataset.item).name);
        const input = document.createElement("input");
        if (index.get(row.dataset.item).price != null) input.value=index.get(row.dataset.item).price;
        input.type="number"; input.min="0"; input.max="1000000"; input.step="1";
        input.oninput=valueInventory; inputs.push(input); label.append(input); row.append(label);
      }
      valueInventory(); el("export").disabled = false;
      el("message").textContent = inventory.items.length + " self-reported cosmetic IDs loaded.";
    } catch { el("message").textContent = "File rejected. Use a version 1 Rangefolio snapshot with catalog IDs only."; }
  };
  el("export").onclick = () => {
    if (!inventory) return;
    const link = node("a","");
    link.download = "rangefolio-inventory.json";
    link.href = URL.createObjectURL(new Blob([JSON.stringify(inventory)],{type:"application/json"}));
    link.click(); setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  };
}
if (el("pick") || el("shared")) collections().catch(()=>{
  (el("message") || el("shared")).textContent = "Catalog unavailable. Reload to try again.";
});
if (el("mouse")) {
  const val = id => el(id).valueAsNumber;
  function calculate() {
    const dpi=val("dpi"), sens=val("sens"), target=val("newdpi");
    el("mouse").textContent = dpi>0 && sens>0 && target>0 ? (dpi*sens).toFixed(2)+" eDPI · "+(dpi*sens/target).toFixed(4)+" sensitivity at new DPI" : "Enter positive settings.";
    const days=val("days"), xp=val("xp");
    el("pace").textContent = xp>=0 && days>=1 && Number.isInteger(days) ? Math.ceil(xp/days).toLocaleString()+" XP per day" : "Enter XP and days remaining.";
    const packs=Math.ceil(val("needed")/val("pack")), price=val("cost");
    const currency=el("currency").value.toUpperCase();
    el("purchase").textContent = val("pack")>0 && Number.isSafeInteger(packs) && packs>=0 && price>=0 && /^[A-Z]{3}$/.test(currency)
      ? packs+" pack(s) · "+new Intl.NumberFormat(undefined,{style:"currency",currency}).format(packs*price) : "Enter your regional pack details.";
  }
  const presets=[[5,"cyan",3,2],[1,"lime",5,3],[0,"white",4,0]];
  function crosshair() {
    const [color,paint]=presets[el("preset").selectedIndex];
    const length=val("length"), gap=val("gap");
    el("code").value=["0;P;c",color,"h;0;0l",length,"0t;1;0o",gap,"0a;1;0m;0;0f;0;1b;0"].join(";");
    const ctx=el("reticle").getContext("2d");
    ctx.fillStyle="#202930";ctx.fillRect(0,0,160,90);ctx.fillStyle=paint;
    for (const start of [-gap-length,gap]) {
      ctx.fillRect(80+start*2,44,length*2,2);ctx.fillRect(79,45+start*2,2,length*2);
    }
  }
  el("preset").onchange=()=>{
    const p=presets[el("preset").selectedIndex];el("length").value=p[2];el("gap").value=p[3];crosshair();
  };
  document.addEventListener("input",()=>{calculate();crosshair();});calculate();crosshair();
}
