// Only load the full searchable catalog when a visitor uses a filter.
const field = id => document.getElementById(id);
const grid=field("skin-results");
const perPage=48;
let pending, pageNumber=1;
const pager=field("filter-pages");
function card(row){
  const a=document.createElement("a");a.className="card";a.href="/skins/"+row.id+"/";
  const img=document.createElement("img");img.loading="lazy";img.alt=row.name;img.src=row.art;
  const caption=document.createElement("small");caption.textContent=row.weapon+" / "+row.tier;
  const title=document.createElement("strong");title.textContent=row.name;
  a.append(img,caption,title);return a;
}
async function apply(){
  try{
    pending??=fetch("/catalog.json").then(r=>{if(!r.ok)throw Error();return r.json();});
    const rows=await pending;
    const [q,w,t,c,v,p]=["q","weapon","tier","collection","animation","cost-filter"].map(id=>field(id).value.trim().toLowerCase());
    const animationLevel=field("animation-level").value;
    const hits=rows.filter(r=>r.name.toLowerCase().includes(q)&&(!w||r.weapon.toLowerCase()===w)&&(!t||r.tier.toLowerCase()===t)&&r.collection.toLowerCase().includes(c)&&(!animationLevel||r.animated===(animationLevel==="yes"))&&(!v||Number(Boolean(r.video))===Number(v))&&(!p||(r.price||0)===Number(p)));
    const start=(pageNumber-1)*perPage;
    grid.replaceChildren(...hits.slice(start,start+perPage).map(card));
    field("count").textContent=hits.length? (start+1)+"–"+Math.min(start+perPage,hits.length)+" of "+hits.length+" matching skins":"No matching skins.";
    field("static-pages").hidden=true;pager.replaceChildren();
    for(const [label,delta] of [["Previous",-1],["Next",1]]){
      const button=document.createElement("button");button.textContent=label;
      button.disabled=delta<0?pageNumber===1:start+perPage>=hits.length;
      button.onclick=()=>{pageNumber+=delta;apply();};pager.append(button);
    }
  }catch{pending=null;field("count").textContent="Unable to load filters. Browse the catalog pages or retry.";}
}
document.querySelector(".filters").oninput=()=>{pageNumber=1;apply();};
