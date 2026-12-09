const find = id => document.getElementById(id);
async function api(path,body) {
  const response = await fetch("/api/"+path,body===undefined?{cache:"no-store"}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  if(!response.ok) throw Error("Service unavailable or request declined.");
  return response.json();
}
function linkFor(id) {
  const a=document.createElement("a");a.href="/profile/#"+id;a.textContent="Open shared inventory profile";return a;
}
if(find("rating")) {
  const message=find("feedbackStatus");
  async function totals() {
    const {ratings}=await api("reviews");
    const count=ratings.reduce((sum,r)=>sum+r[2],0);
    find("summary").textContent=count ? count+" submissions · "+(ratings.reduce((sum,r)=>sum+r[1]*r[2],0)/count).toFixed(1)+" average stars" : "No ratings submitted yet.";
  }
  totals().catch(()=>message.textContent="Feedback needs a community-enabled host.");
  find("submitRating").onclick=async()=>{
    find("submitRating").disabled=true;
    try {await api("reviews",{topic:find("topic").value,stars:Number(find("rating").value)}); message.textContent="Rating recorded.";await totals();}
    catch {message.textContent="Could not confirm the rating.";}
    finally {find("submitRating").disabled=false;}
  };
}
if(find("profileItems")) {
  (async()=>{
    const id=location.hash.slice(1);
    if(!/^[a-zA-Z0-9_-]{22}$/.test(id)) throw Error();
    const [profile,catalog]=await Promise.all([api("profiles/"+id),fetch("/catalog.json").then(r=>r.json())]);
    const names=new Map(catalog.map(r=>[r.id,r.name]));
    find("profileItems").replaceChildren(...profile.items.map(id=>{const li=document.createElement("li");li.textContent=names.get(id)||"Unknown cosmetic";return li;}));
  })().catch(()=>find("profileItems").textContent="This inventory is unavailable or has been deleted.");
}
if(find("publish")) {
  const output=find("publishStatus");
  function management() {
    const list=find("managed");list.replaceChildren();
    for(let i=0;i<localStorage.length;i++) {
      const storageKey=localStorage.key(i);
      if(!storageKey.startsWith("rf-profile-")) continue;
      const id=storageKey.slice(11), row=document.createElement("li"), del=document.createElement("button");
      del.textContent="Delete public profile";
      del.onclick=async()=>{
        try {await api("remove",{id,key:localStorage.getItem(storageKey)});localStorage.removeItem(storageKey);management();output.textContent="Profile deleted.";}
        catch {output.textContent="Could not delete this profile.";}
      };
      const backup=document.createElement("button");
      backup.textContent="Save private deletion file";
      backup.onclick=()=>{
        const a=document.createElement("a");
        a.href=URL.createObjectURL(new Blob([JSON.stringify({id,key:localStorage.getItem(storageKey),origin:location.origin})],{type:"application/json"}));
        a.download="rangefolio-private-"+id+".json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
      };
      row.append(linkFor(id)," ",del," ",backup);list.append(row);
    }
  }
  find("restore").onchange=async()=>{
    try {
      const file=find("restore").files[0];if(!file||file.size>1024)throw Error();
      const {id,key,origin}=JSON.parse(await file.text());
      if(origin!==location.origin||typeof id!=="string"||typeof key!=="string"||!/^[a-zA-Z0-9_-]{22}$/.test(id)||!/^[a-zA-Z0-9_-]{43}$/.test(key))throw Error();
      const old=localStorage.getItem("rf-profile-"+id);
      if(old && old!==key)throw Error();
      localStorage.setItem("rf-profile-"+id,key);management();output.textContent="File restored. Choose Delete public profile to remove it.";
    } catch {output.textContent="Invalid management file or conflicting key.";}
    find("restore").value="";
  };
  management();
  find("publish").onclick=async()=>{
    const ids=Array.from(find("inventory").children,row=>row.dataset.item);
    if(!find("consent").checked || !ids.length || ids.length>100){output.textContent="Open a snapshot containing 1–100 cosmetics and confirm publication.";return;}
    find("publish").disabled=true;
    try {
      const {id,key}=await api("profiles",{items:ids,consent:true});
      try {localStorage.setItem("rf-profile-"+id,key);}
      catch {await api("remove",{id,key});throw Error();}
      find("consent").checked=false;management();output.textContent="Profile published.";
    } catch {output.textContent="Publication could not be confirmed. A community-enabled host is required.";}
    finally {find("publish").disabled=false;}
  };
}
