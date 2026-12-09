const find=id=>document.getElementById(id);
const shortcuts={favorite:["heart","Favorite","wishes",2000],preview:["play","Quick preview"],compare:["columns-2","Compare","comparison",4],collection:["plus","Add to collection","dreams",100]};
const ns="http://www.w3.org/2000/svg";
export function glyph(name){
 const svg=document.createElementNS(ns,"svg");svg.classList.add("glyph");svg.setAttribute("width","20");svg.setAttribute("height","20");svg.setAttribute("aria-hidden","true");
 const use=document.createElementNS(ns,"use");use.setAttribute("href","/design/icons.svg#"+name);svg.append(use);return svg;
}
function element(tag,text,cls){
 const item=document.createElement(tag);if(text)item.textContent=text;if(cls)item.className=cls;return item;
}
export function loadList(key){
 try{const saved=JSON.parse(localStorage.getItem("rf-"+key));return saved?.version===1&&Array.isArray(saved.items)?saved.items:[];}catch{return [];}
}
function actionButton(action,name){
 const [symbol,label]=shortcuts[action];const button=element("button");
 button.type="button";button.dataset.action=action;button.title=label;button.setAttribute("aria-label",label+" "+name);button.append(glyph(symbol));
 if(action==="favorite")button.setAttribute("aria-pressed","false");
 return button;
}
export function skinTile(row){
 const article=element("article","","card skin-card edition-"+row.tier.split(" ")[0].toLowerCase());
 article.dataset.skin=row.id;
 const art=element("a","","skin-art"), name=element("a","","skin-name");
 art.href=name.href="/skins/"+row.id+"/";art.setAttribute("aria-label",row.name+" details");
 const img=element("img");img.src=row.art;img.alt=row.name;img.loading="lazy";art.append(img);
 name.append(element("strong",row.name));
 const copy=element("div","","skin-copy"), meta=element("div","","skin-meta");
 meta.append(element("small",row.weapon),element("small",row.tier,"edition"));
 copy.append(meta,name,element("span",row.price!=null?row.price.toLocaleString()+" VP":"VP price unknown","skin-price"));
 const actions=element("div","","skin-actions");for(const action of Object.keys(shortcuts))actions.append(actionButton(action,row.name));
 article.append(art,copy,actions);return article;
}
let soundTimer;
function announce(text){
 const box=find("notice");box.textContent=text;clearTimeout(soundTimer);soundTimer=setTimeout(()=>box.textContent="",4000);
}
export function updateFavorites(){
 const saved=new Set(loadList("wishes"));
 for(const button of document.querySelectorAll('[data-action="favorite"]'))button.setAttribute("aria-pressed",saved.has(button.closest("[data-skin]").dataset.skin));
}
updateFavorites();
let catalog;
function getCatalog(){
 return catalog??=fetch("/catalog.json").then(r=>{if(!r.ok)throw Error();return r.json();}).catch(e=>{catalog=null;throw e;});
}
function makeMedia(row,preview=false){
 if(row.video && preview){
  const video=element("video");video.src=row.video;video.controls=true;video.playsInline=true;video.preload="metadata";video.setAttribute("aria-label",row.name+" video");return video;
 }
 if(!row.art)return element("p","Artwork unavailable.");
 const image=element("img");image.alt=row.name;image.src=row.art;return image;
}
const dialog=find("preview-dialog");
dialog.querySelector(".preview-close").onclick=()=>dialog.close();
dialog.addEventListener("click",e=>{if(e.target===dialog)dialog.close();});
dialog.addEventListener("close",()=>find("preview-media").replaceChildren());
document.addEventListener("click",async e=>{
 const button=e.target.closest("button[data-action]");
 if(!button)return;
 const tile=button.closest("[data-skin]"),id=tile.dataset.skin,action=button.dataset.action;
 const name=tile.querySelector(".skin-name").textContent;
 if(action==="preview"){
  try{
   const row=(await getCatalog()).find(row=>row.id===id);if(!row)throw Error();
   find("preview-title").textContent=row.name;find("preview-link").href="/skins/"+id+"/";find("preview-locker").href="/locker/?skin="+id;
   find("preview-media").replaceChildren(makeMedia(row,true));
   if(!dialog.open)dialog.showModal();
  }catch{announce("Preview unavailable.");}
  return;
 }
 const [,,key,max]=shortcuts[action];
 const items=loadList(key);
 const exists=items.includes(id);
 if(!exists&&items.length>=max){announce("Your selection is full. Remove an item in My locker.");return;}
 try{
  const next=exists&&action==="favorite"?items.filter(value=>value!==id):[...new Set([...items,id])];
  localStorage.setItem("rf-"+key,JSON.stringify({version:1,items:next}));updateFavorites();
  announce(exists?(action==="favorite"?name+" removed from favorites.":name+" is already selected."):name+" saved to "+(action==="collection"?"your dream collection":action==="compare"?"comparison":"favorites")+".");
 }catch{announce("Browser storage is unavailable.");}
});
document.addEventListener("keydown",e=>{
 if(e.key==="/"&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.target.matches("input,select,textarea,[contenteditable]")){e.preventDefault();find("global-search").focus();}
 if(e.key==="Escape")for(const open of document.querySelectorAll(".masthead details[open]"))open.open=false;
});
for(const button of document.querySelectorAll("[data-detail-image]")){
 button.onclick=()=>{
  const {detailImage,detailVideo}=button.dataset;
  if(!detailImage&&!detailVideo){announce("Media unavailable for this variant.");return;}
  for(const other of document.querySelectorAll("[data-detail-image]"))other.setAttribute("aria-pressed",other===button);
  find("detail-media").replaceChildren(makeMedia({art:detailImage,video:detailVideo,name:button.textContent},true));
 };
}
const query=find("bundle-query");
if(query){
 const filter=async()=>{
  const term=query.value.trim().toLowerCase();
  if(!term){find("bundle-grid").hidden=false;find("bundle-hits").replaceChildren();return;}
  try{
   const rows=await fetch("/search.json").then(r=>r.json());
   if(query.value.trim().toLowerCase()!==term)return;
   const hits=rows.filter(([name,url])=>url.startsWith("/bundles/")&&url.includes("#entry-")&&name.toLowerCase().includes(term)).slice(0,24);
   find("bundle-grid").hidden=true;
   find("bundle-hits").replaceChildren(...hits.map(([name,url])=>{const a=element("a",name,"card");a.href=url;return a;}));
   if(!hits.length)find("bundle-hits").textContent="No matching bundles.";
  }catch{announce("Bundle search is unavailable.");}
 };
 query.value=new URLSearchParams(location.search).get("q")||"";
 query.addEventListener("input",filter);if(query.value)filter();
}

const viewed=location.pathname.match(/^\/skins\/([a-f0-9-]{36})\/$/);
if(viewed){
 const ids=loadList("recent").filter(id=>id!==viewed[1]).slice(0,7);
 try{localStorage.setItem("rf-recent",JSON.stringify({version:1,items:[viewed[1],...ids]}));}catch{}
}
if(find("recent-skins")&&loadList("recent").length){
 getCatalog().then(rows=>{
  const known=new Map(rows.map(r=>[r.id,r]));
  for(const id of loadList("recent").slice(0,5)){
   const row=known.get(id);if(!row)continue;
   const li=element("li"),link=element("a");link.href="/skins/"+id+"/";
   const img=element("img");img.alt="";img.src=row.art;img.loading="lazy";
   link.append(img,row.name);li.append(link);find("recent-skins").append(li);
  }
  find("recent-section").hidden=!find("recent-skins").children.length;
 }).catch(()=>{});
}
