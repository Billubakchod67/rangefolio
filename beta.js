const globalQuery=document.querySelector("#global-search");
const matches=document.querySelector("#global-results");
let indexPromise;
async function suggest(){
  const query=globalQuery.value.trim().toLowerCase();
  if(!query){matches.replaceChildren();return;}
  try {
    indexPromise ??= fetch("/search.json").then(r=>{if(!r.ok)throw Error();return r.json();});
    const index=await indexPromise;
    if(globalQuery.value.trim().toLowerCase()!==query)return;
    const hits=index.filter(([name])=>name.toLowerCase().includes(query)).slice(0,8);
    matches.replaceChildren(...hits.map(([name,url])=>{const a=document.createElement("a");a.textContent=name;a.href=url;return a;}));
    if(!hits.length)matches.textContent="No matches";
  }catch{indexPromise=null;matches.textContent="Search unavailable";}
}
globalQuery.addEventListener("input",suggest);
globalQuery.onkeydown=e=>{if(e.key==="Escape"){matches.replaceChildren();}if(e.key==="ArrowDown"){e.preventDefault();matches.querySelector("a")?.focus();}if(e.key==="Enter")matches.querySelector("a")?.click();};
document.addEventListener("focusin",e=>{if(!e.target.closest(".site-search"))matches.replaceChildren();});
async function copy(button,text){
  try{await navigator.clipboard.writeText(text);button.textContent="Copied";}catch{button.textContent="Select the value to copy";}
}
const code=document.querySelector("#code");
if(code){
  const button=document.createElement("button");button.textContent="Copy crosshair code";
  button.onclick=()=>copy(button,code.value);code.parentElement.after(button);
}
const currency=document.querySelector("#currency");
if(currency){
  try{currency.value=localStorage.getItem("rf-currency")||currency.value;}catch{}
  currency.dispatchEvent(new Event("input",{bubbles:true}));
  currency.addEventListener("change",()=>{try{localStorage.setItem("rf-currency",currency.value);}catch{}});
}
const showcase=document.querySelector("#download-card");
if(showcase)showcase.onclick=()=>{
  const rows=[...document.querySelectorAll("#inventory li")];
  if(!rows.length){document.querySelector("#message").textContent="Open an inventory snapshot to design your card.";return;}
  const canvas=document.createElement("canvas");canvas.width=1200;canvas.height=220+Math.min(rows.length,20)*45;
  const ctx=canvas.getContext("2d");ctx.fillStyle="#121a20";ctx.fillRect(0,0,canvas.width,canvas.height);
  ctx.fillStyle="#ff7974";ctx.font="bold 30px sans-serif";ctx.fillText("RANGEFOLIO",64,62);
  ctx.fillStyle="white";ctx.font="bold 52px sans-serif";ctx.fillText(document.querySelector("#card-name").value.trim()||"My collection",64,136,1072);
  ctx.font="24px sans-serif";ctx.fillText("Self-reported inventory · "+rows.length+" cosmetics · showing "+Math.min(rows.length,20),64,181);
  rows.slice(0,20).forEach((row,i)=>ctx.fillText(row.firstChild.textContent,64,235+45*i,1072));
  const a=document.createElement("a");a.href=canvas.toDataURL();a.download="rangefolio-showcase.png";a.click();
};

function attachCopyLinks(container){
  if(!container)return;
  const observer=new MutationObserver(()=>{
    for(const a of container.querySelectorAll("a")){
      if(a.nextElementSibling?.dataset.copyLink)continue;
      const button=document.createElement("button");button.dataset.copyLink="1";
      button.textContent="Copy share link";button.onclick=()=>copy(button,a.href);a.after(button);
    }
  });
  observer.observe(container,{subtree:true,childList:true});
}
attachCopyLinks(document.querySelector("#url"));
attachCopyLinks(document.querySelector("#managed"));
