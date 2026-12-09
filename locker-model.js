export const SLOT_LIMIT=32;
export function cleanName(value){
 return typeof value==="string"?(value.trim().slice(0,48)||"Dream loadout"):"Dream loadout";
}
export function normalize(raw,index,groups,buddies){
 const allowed=new Map(Object.values(groups).flat().map(w=>[w.name,w.buddy]));
 const slots={};
 if(raw?.slots&&typeof raw.slots==="object"){
  for(const [weapon,slot] of Object.entries(raw.slots).slice(0,SLOT_LIMIT)){
   if(!allowed.has(weapon)||index.get(slot?.id)?.weapon!==weapon)continue;
   slots[weapon]={id:slot.id,variant:ordinal(slot.variant),level:ordinal(slot.level),buddy:allowed.get(weapon)&&buddies.has(slot.buddy)?slot.buddy:""};
  }
 }
 return {name:cleanName(raw?.name),slots};
}
export function ordinal(value,limit=64){
 return Number.isInteger(value)&&value>=0&&value<limit?value:0;
}
export function priceOf(slots,index){
 const records=Object.values(slots).map(slot=>index.get(slot.id));
 const priced=records.filter(row=>Number.isInteger(row?.price));
 return {vp:priced.reduce((subtotal,row)=>subtotal+row.price,0),known:priced.length,total:records.length};
}
export function buildSlots({weapons,existing,rows,index,criteria,random=Math.random}){
 const slots={...existing};
 const cost=priceOf(slots,index);
 const {budget,theme,tier,family,favorites}=criteria;
 if(budget!==null&&(cost.known!==cost.total||cost.vp>budget))
  return {slots,reason:"Budget cannot be verified with these existing selections."};
 const eligible=rows.filter(row=>
  (!theme||row.themes.includes(theme))&&(!tier||row.tier===tier)&&
  (!family||row.collection.toLowerCase()===family)&&(!favorites||favorites.has(row.id))&&
  (budget===null||Number.isInteger(row.price)));
 const groups=Map.groupBy(eligible,row=>row.weapon);
 let remaining=budget===null?Infinity:budget-cost.vp;
 const missing=weapons.filter(weapon=>!slots[weapon]&&groups.has(weapon));
 if(budget!==null){
  // Fill cheaper slots first to maximize the number represented under the cap.
  for(const list of groups.values())list.sort((a,b)=>a.price-b.price);
  missing.sort((a,b)=>groups.get(a)[0].price-groups.get(b)[0].price);
 }
 for(const weapon of missing){
  const group=groups.get(weapon);
  const row=budget===null?group[Math.floor(random()*group.length)]:group[0];
  if(budget!==null&&row.price>remaining)break;
  slots[weapon]={id:row.id,variant:0,level:0,buddy:""};
  remaining-=row.price||0;
 }
 return {slots,reason:""};
}
export function shareHash(loadout){
 const utf8=new TextEncoder().encode(JSON.stringify(loadout));
 return btoa(String.fromCharCode(...utf8)).replaceAll("+","-").replaceAll("/","_").replace(/=+$/,"");
}
export function readShare(hash){
 if(!/^[A-Za-z0-9_-]{2,7000}$/.test(hash))throw Error("Invalid share link");
 const bytes=Uint8Array.from(atob(hash.replaceAll("-","+").replaceAll("_","/")),c=>c.charCodeAt(0));
 return JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(bytes));
}
