import {buildSlots,cleanName,normalize,priceOf,readShare,shareHash,ordinal} from "./locker-model.js";
import {glyph,loadList} from "./experience.js";

const $=id=>document.getElementById(id);
const storageKey="rf-loadouts-v1";
const dialog=$("slot-dialog");
const details=new Map();
const byId=new Map();
let groups,buddies,rows,records,active=0;
let currentWeapon=null,selected=null,selectionVersion=0,visible=48;
function tag(type,label,cls){
 const el=document.createElement(type);
 if(label)el.textContent=label;
 if(cls)el.className=cls;
 return el;
}
function image(src,alt){
 const img=tag("img");img.alt=alt;img.loading="lazy";if(src)img.src=src;return img;
}
function button(text,action,icon){
 const b=tag("button");b.type="button";
 if(icon)b.append(glyph(icon)," ");
 b.append(text);b.onclick=action;return b;
}
function message(text){$("locker-message").textContent=text;}
function read(key){
 try{return JSON.parse(localStorage.getItem(key));}catch{return null;}
}
function store(key,value){
 try{localStorage.setItem(key,JSON.stringify(value));return true;}catch{return false;}
}
async function json(url){
 const response=await fetch(url);if(!response.ok)throw Error("Data unavailable");return response.json();
}
function readDetails(weapon){
 if(!details.has(weapon))details.set(weapon,json("/locker-data/"+encodeURIComponent(weapon)+".json").catch(()=>{details.delete(weapon);return {};}));
 return details.get(weapon);
}
function normalizeLoadout(raw){return normalize(raw,byId,groups,buddies);}
function save(){
 if(!store(storageKey,{records,active}))message("Browser storage is unavailable. Changes last for this visit.");
}
function update(){save();draw();}
function packEstimate(){
 const {vp,known,total}=priceOf(records[active].slots,byId);
 const quantity=$("locker-pack").valueAsNumber,price=$("locker-pack-cost").valueAsNumber;
 const packs=Math.ceil(vp/quantity);
 $("locker-regional").textContent=Number.isSafeInteger(quantity)&&quantity>0&&price>=0&&known>0
  ? packs+" pack(s) · "+new Intl.NumberFormat(undefined,{style:"currency",currency:$("locker-currency").value}).format(packs*price)+(known<total?" for priced skins":"")
  : "Enter the VP and local price for one regional pack.";
}
function loadoutTitle(){
 return records[active].name;
}
function draw(){
 const record=records[active];
 $("loadout-select").replaceChildren(...records.map((r,i)=>new Option(r.name,i,i===active,i===active)));
 $("loadout-name").value=record.name;
 $("loadout-delete").disabled=records.length<2;
 const compare=$("loadout-compare").value;
 $("loadout-compare").replaceChildren(new Option("Choose an alternative",""),...records.flatMap((r,i)=>i===active?[]:[new Option(r.name,i)]));
 if(compare&&Number(compare)!==active&&records[Number(compare)])$("loadout-compare").value=compare;
 const {vp,known,total}=priceOf(record.slots,byId);
 $("loadout-value").textContent=vp.toLocaleString()+" VP";
 $("loadout-coverage").textContent=total?known+" of "+total+" skins priced · base skins only":"Select weapon skins to start.";
 const list=$("locker-slots");
 list.replaceChildren(...Object.entries(groups).map(([group,weapons])=>{
  const section=tag("section",null,"weapon-group");section.id=group.toLowerCase().replaceAll(" ","-");
  section.append(tag("h3",group));
  const grid=tag("div",null,"slot-grid");
  for(const weapon of weapons){
   const entry=record.slots[weapon.name];
   const skin=entry&&byId.get(entry.id);
   const card=tag("article",null,"weapon-slot"+(skin?" filled":""));
   const pick=tag("button",null,"pick-slot");
   pick.setAttribute("aria-label","Choose "+weapon.name+" skin");
   const artwork=image(skin?.art||weapon.art,skin?.name||weapon.name);
   if(entry?.variant)readDetails(weapon.name).then(data=>{const art=data[entry.id]?.variants[entry.variant]?.art;if(art&&artwork.isConnected)artwork.src=art;});
   pick.append(tag("span",weapon.name,"slot-label"),artwork,tag("strong",skin?.name||"Choose a skin"));
   pick.onclick=()=>openSlot(weapon);
   card.append(pick);
   const actions=tag("div",null,"slot-actions");
   actions.append(button("Randomize",()=>randomSlot(weapon.name),"activity"));
   if(entry)actions.append(button("Clear",()=>{delete record.slots[weapon.name];update();},"x"));
   card.append(actions);grid.append(card);
  }
  section.append(grid);return section;
 }));
 list.setAttribute("aria-busy","false");
 compareLoadouts();packEstimate();
}
function compareLoadouts(){
 const value=$("loadout-compare").value;
 const host=$("loadout-diff");host.replaceChildren();
 if(value==="")return;
 const entries=records[Number(value)];
 if(!entries)return;
 const own=records[active];
 const a=priceOf(own.slots,byId),b=priceOf(entries.slots,byId);
 host.append(tag("p",own.name+": "+a.vp.toLocaleString()+" VP ("+a.known+"/"+a.total+" priced)"),tag("p",entries.name+": "+b.vp.toLocaleString()+" VP ("+b.known+"/"+b.total+" priced)"));
 const diff=tag("ul");
 for(const weapon of Object.values(groups).flat()){
  const here=own.slots[weapon.name],there=entries.slots[weapon.name];
  if(JSON.stringify(here)===JSON.stringify(there))continue;
  const names=slot=>slot?((byId.get(slot.id)?.name||"Unknown")+(slot.variant?" · variant "+(slot.variant+1):"")+(slot.level?" · upgrade "+(slot.level+1):"")+(slot.buddy?" · "+buddies.get(slot.buddy).name:"")):"Empty";
  diff.append(tag("li",weapon.name+" · "+names(here)+" / "+names(there)));
 }
 host.append(diff.children.length?diff:tag("p","Selections match."));
}
function criteria(){
 const budget=$("builder-budget").valueAsNumber;
 return {budget:$("builder-budget").value===""?null:budget,theme:$("builder-theme").value,tier:$("builder-tier").value,
  family:$("builder-family").value.trim().toLowerCase(),favorites:$("builder-favorites").checked?new Set(loadList("wishes")):null};
}
function generate(fill,only){
 const rule=criteria();
 if(rule.budget!==null&&!(Number.isSafeInteger(rule.budget)&&rule.budget>=0)){message("Enter a whole VP budget.");return;}
 const old=records[active].slots;
 const existing=fill?{...old}:only?Object.fromEntries(Object.entries(old).filter(([weapon])=>weapon!==only)):{};
 const {slots,reason}=buildSlots({existing,rows,index:byId,criteria:rule,weapons:only?[only]:Object.values(groups).flat().map(w=>w.name)});
 if(reason){message(reason);return;}
 const changed=Object.keys(slots).length-Object.keys(existing).length;
 if(!changed){message("No compatible skins fit the selected rules.");return;}
 records[active].slots=slots;
 message(changed+" weapon slot"+(changed===1?"":"s")+" filled.");update();
}
function randomSlot(weapon){generate(false,weapon);}
function openSlot(weapon){
 currentWeapon=weapon;selected=null;visible=48;
 $("slot-title").textContent=weapon.name+" skins";$("slot-search").value="";$("slot-tier").value="";
 $("slot-settings").hidden=true;$("slot-skin").textContent="Choose a skin";$("slot-art").replaceChildren(image(weapon.art,weapon.name));
 $("slot-buddy-label").hidden=!weapon.buddy;
 const entry=records[active].slots[weapon.name];
 $("slot-buddy").value=entry?.buddy||"";
 fillPicker();dialog.showModal();$("slot-search").focus();
 if(entry)selectSkin(byId.get(entry.id),entry);
}
function fillPicker(){
 const query=$("slot-search").value.trim().toLowerCase(),tier=$("slot-tier").value;
 const choices=rows.filter(r=>r.weapon===currentWeapon.name&&(!tier||r.tier===tier)&&r.name.toLowerCase().includes(query));
 const fragment=choices.slice(0,visible).map(row=>{
  const b=button(row.name,()=>selectSkin(row));b.className="slot-choice";
  b.prepend(image(row.art,""));b.append(tag("small",row.price==null?"Unknown VP":row.price.toLocaleString()+" VP"));
  b.setAttribute("aria-pressed",String(row.id===selected?.row.id));return b;
 });
 $("slot-results").replaceChildren(...(fragment.length?fragment:[tag("p","No compatible skins match this filter.")]));
 $("slot-more").hidden=visible>=choices.length;
}
async function selectSkin(row,entry){
 const version=++selectionVersion;
 const weapon=currentWeapon.name;
 $("slot-skin").textContent=row.name;
 $("slot-art").replaceChildren(image(row.art,row.name));
 $("slot-settings").hidden=true;selected=null;
 const options=(await readDetails(weapon))[row.id]||{variants:[],levels:[]};
 if(version!==selectionVersion||!dialog.open)return;
 selected={row,...options};
 for(const [name,items] of [["variant",options.variants],["level",options.levels]]){
  const field=$("slot-"+name);
  field.replaceChildren(...(items.length?items.map((item,i)=>new Option(item.name,i)):[new Option("Base",0)]));
  field.value=ordinal(entry?.[name],items.length);
 }
 $("slot-settings").hidden=false;
 $("slot-favorite").setAttribute("aria-pressed",String(loadList("wishes").includes(row.id)));
 fillPicker();slotPreview();
}
function slotPreview(play=false){
 if(!selected)return;
 const variant=selected.variants[Number($("slot-variant").value)],level=selected.levels[Number($("slot-level").value)];
 const clip=level?.video||variant?.video||selected.row.video;
 if(play&&clip){
  const v=tag("video");v.src=clip;v.controls=true;v.playsInline=true;v.preload="metadata";v.setAttribute("aria-label",selected.row.name+" video");
  $("slot-art").replaceChildren(v);v.play().catch(()=>{});
 }else{
  $("slot-art").replaceChildren(image(variant?.art||level?.art||selected.row.art,selected.row.name));
 }
 $("slot-play").disabled=!clip;
}
function newLoadout(copy){
 if(records.length>=32){message("Delete a loadout before adding another.");return;}
 records.push(copy?normalizeLoadout({...records[active],name:loadoutTitle().slice(0,42)+" copy"}):{name:"Dream loadout "+(records.length+1),slots:{}});
 active=records.length-1;update();$("loadout-name").focus();
}
async function copyLink(){
 const share=new URL("/locker/",location.href);
 share.hash="share="+shareHash(records[active]);
 try{await navigator.clipboard.writeText(share.href);message("Share link copied. Anyone with it can view these picks.");}
 catch{const link=tag("a","Open or copy this share link");link.href=share.href;$("locker-message").replaceChildren(link);}
}
async function exportCard(){
 const selections=Object.entries(records[active].slots);
 if(!selections.length){message("Equip a skin before exporting.");return;}
 const b=$("loadout-export");b.disabled=true;
 try{
  const canvas=document.createElement("canvas");canvas.width=1600;canvas.height=250+Math.ceil(selections.length/4)*185;
  const ctx=canvas.getContext("2d");const gradient=ctx.createLinearGradient(0,0,1600,950);gradient.addColorStop(0,"#19172d");gradient.addColorStop(1,"#08192b");
  ctx.fillStyle=gradient;ctx.fillRect(0,0,canvas.width,canvas.height);
  ctx.fillStyle="#ff697e";ctx.font="bold 24px sans-serif";ctx.fillText("RANGEFOLIO / DREAM LOCKER",64,58);
  ctx.fillStyle="#fff";ctx.font="bold 62px sans-serif";ctx.fillText(loadoutTitle(),64,130,1450);
  const total=priceOf(records[active].slots,byId);
  ctx.fillStyle="#bdc7dc";ctx.font="23px sans-serif";ctx.fillText(total.vp.toLocaleString()+" VP documented base cost · "+total.known+"/"+total.total+" priced · self-reported",64,175,1450);
  const artworks=await Promise.all(selections.map(async ([weapon,slot])=>{
   const row=byId.get(slot.id);
   const variants=slot.variant?await readDetails(weapon):{};
   const source=variants[row.id]?.variants[slot.variant]?.art||row.art;
   const img=new Image();img.crossOrigin="anonymous";img.src=source;
   try{await Promise.race([img.decode(),new Promise((_,reject)=>setTimeout(reject,3500))]);return img;}catch{return null;}
  }));
  selections.forEach(([weapon,slot],i)=>{
   const row=byId.get(slot.id),art=artworks[i],x=64+(i%4)*370,y=212+Math.floor(i/4)*185;
   ctx.fillStyle="#282b45";ctx.fillRect(x,y,354,170);
   if(art){const fit=Math.min(320/art.naturalWidth,91/art.naturalHeight);ctx.drawImage(art,x+177-art.naturalWidth*fit/2,y+17,art.naturalWidth*fit,art.naturalHeight*fit);}
   ctx.fillStyle="#ccd2e8";ctx.font="17px sans-serif";ctx.fillText(weapon,x+12,y+131,324);
   ctx.fillStyle="#fff";ctx.font="bold 22px sans-serif";ctx.fillText(row.name,x+12,y+156,325);
  });
  const link=tag("a");link.href=canvas.toDataURL("image/png");link.download="rangefolio-loadout.png";
  document.body.append(link);link.click();link.remove();
  const fallback=link.cloneNode();fallback.textContent="Download PNG";
  $("locker-message").replaceChildren(artworks.every(Boolean)?"Collection image ready. ":"Collection image ready. Some artwork was unavailable. ",fallback);
 }catch{message("Unable to export the image.");}
 finally{b.disabled=false;}
}
function openShared(){
 if(location.hash.startsWith("#share=")){
  try{
   const shared=normalizeLoadout(readShare(location.hash.slice(7)));
   if(!Object.keys(shared.slots).length)throw Error();
   if(records.length>=32)throw Error();
   records.push(shared);active=records.length-1;history.replaceState(null,"",location.pathname);
   message("Shared dream loadout opened and saved locally.");
   update();
  }catch{message("The shared loadout is empty, invalid or your locker is full.");}
 }
}
async function initialize(){
 const [data,catalog]=await Promise.all([json("/locker-data/index.json"),json("/catalog.json")]);
 rows=catalog;groups=data.groups;buddies=new Map(data.buddies.map(b=>[b.id,b]));for(const row of rows)byId.set(row.id,row);
 const previous=read(storageKey);
 records=Array.isArray(previous?.records)?previous.records.slice(0,32).map(normalizeLoadout):[];
 if(!records.length){
  const wishes=loadList("dreams");
  records=[normalizeLoadout({name:"Dream loadout",slots:Object.fromEntries(wishes.flatMap(id=>byId.has(id)?[[byId.get(id).weapon,{id}]]:[]))})];
 }
 active=ordinal(previous?.active,records.length);
 openShared();
 window.addEventListener('hashchange',openShared);
 const initial=new URLSearchParams(location.search).get("skin");
 const selectedSkin=byId.get(initial);
 $("locker-families").append(...[...new Set(rows.map(r=>r.collection).filter(Boolean))].sort().map(n=>new Option(n)));
 $("slot-buddy").replaceChildren(new Option("No buddy",""),...data.buddies.map(b=>new Option(b.name,b.id)));
 $("slot-close").onclick=()=>dialog.close();dialog.onclick=e=>{if(e.target===dialog)dialog.close();};
 dialog.onclose=()=>{selectionVersion++;$("slot-art").replaceChildren();};
 for(const id of ["slot-tier","slot-search"])$(id).oninput=()=>{visible=48;fillPicker();};
 $("slot-more").onclick=()=>{visible+=48;fillPicker();};
 $("slot-variant").onchange=$("slot-level").onchange=()=>slotPreview();
 $("slot-play").onclick=()=>slotPreview(true);
 $("slot-favorite").onclick=()=>{
  if(!selected)return;const id=selected.row.id;const set=new Set(loadList("wishes"));
  if(set.has(id))set.delete(id);else if(set.size<2000)set.add(id);
  if(store("rf-wishes",{version:1,items:[...set]}))$("slot-favorite").setAttribute("aria-pressed",String(set.has(id)));
 };
 $("slot-apply").onclick=()=>{
  if(!selected)return;
  records[active].slots[currentWeapon.name]={id:selected.row.id,variant:Number($("slot-variant").value),level:Number($("slot-level").value),buddy:$("slot-buddy-label").hidden?"":$("slot-buddy").value};
  dialog.close();message(selected.row.name+" equipped.");update();
  $("locker-slots").querySelector('[aria-label="Choose '+currentWeapon.name+' skin"]')?.focus();
 };
 $("loadout-select").onchange=()=>{active=Number($("loadout-select").value);update();};
 $("loadout-name").onchange=()=>{records[active].name=cleanName($("loadout-name").value);update();};
 $("loadout-new").onclick=()=>newLoadout(false);
 $("loadout-duplicate").onclick=()=>newLoadout(true);
 $("loadout-delete").onclick=()=>{if(records.length>1&&confirm("Delete "+loadoutTitle()+"?")){records.splice(active,1);active=0;update();}};
 $("loadout-compare").onchange=compareLoadouts;
 $("builder-fill").onclick=()=>generate(true);$("builder-random").onclick=()=>generate(false);
 $("loadout-share").onclick=copyLink;$("loadout-export").onclick=exportCard;
 const prices=read("rf-locker-pack")||{};
 for(const id of ["locker-pack","locker-pack-cost","locker-currency"]){
  if(prices[id])$(id).value=prices[id];
  $(id).oninput=()=>{prices[id]=$(id).value;store("rf-locker-pack",prices);packEstimate();};
 }
 update();
 if(selectedSkin){const weapon=Object.values(groups).flat().find(w=>w.name===selectedSkin.weapon);if(weapon){openSlot(weapon);selectSkin(selectedSkin);}}
}
initialize().catch(()=>{$("locker-slots").replaceChildren();$("locker-slots").setAttribute("aria-busy","false");message("The cosmetic index is unavailable. Reload to try again.");});
