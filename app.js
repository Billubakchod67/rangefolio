const byId = id => document.getElementById(id);
const theme = byId("theme");
try { document.documentElement.classList.toggle("light", localStorage.getItem("theme") === "light"); } catch {}
theme.onclick = () => {
  const light = document.documentElement.classList.toggle("light");
  try { localStorage.setItem("theme", light ? "light" : "dark"); } catch {}
};
if (byId("price")) {
  const calculate=()=>{
    const price=byId("price").valueAsNumber, qty=byId("qty").valueAsNumber;
    byId("total").textContent=price>=0 && qty>=1 && Number.isInteger(price) && Number.isInteger(qty) && Number.isSafeInteger(price*qty)
      ? (price*qty).toLocaleString()+" VP" : "Enter a whole price and positive quantity.";
  };
  document.addEventListener("input",calculate);calculate();
}
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});

document.addEventListener("DOMContentLoaded",()=>{
  for(const panel of document.querySelectorAll(".tool-panel")){
    const fields=[...panel.querySelectorAll("input[id]:not([readonly]),select[id]")];
    const output=panel.querySelector("output");
    if(!fields.length)continue;
    const defaults=fields.map(f=>f.defaultValue ?? f.options[0].value);
    const key="rf-tool-"+fields[0].id;
    let saved={};
    try{saved=JSON.parse(localStorage.getItem(key))||{};}catch{}
    for(const field of fields){
      if(Object.hasOwn(saved,field.id) && typeof saved[field.id]==="string" && (field.tagName!=="SELECT" || [...field.options].some(option=>option.value===saved[field.id])))field.value=saved[field.id];
    }
    const notify=()=>fields[0].dispatchEvent(new Event("input",{bubbles:true}));
    const actions=document.createElement("div");actions.className="tool-actions";
    const reset=document.createElement("button");reset.textContent="Reset";
    reset.onclick=()=>{
      for(const [i,field] of fields.entries())field.value=defaults[i];
      notify();
    };
    panel.oninput=()=>{try{localStorage.setItem(key,JSON.stringify(Object.fromEntries(fields.map(f=>[f.id,f.value]))));}catch{}};
    actions.append(reset);
    if(output){
      const copy=document.createElement("button");copy.textContent="Copy result";
      copy.onclick=async()=>{
        try{await navigator.clipboard.writeText(output.textContent);copy.textContent="Copied";}catch{copy.textContent="Select result to copy";}
      };
      actions.append(copy);
    }
    panel.append(actions);
    notify();
  }
});
