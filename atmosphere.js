const root=document.documentElement;
const preset=document.getElementById("scene-preset");
const intensity=document.getElementById("scene-intensity");
const motion=document.getElementById("scene-motion");
const reduced=matchMedia("(prefers-reduced-motion: reduce)");
const pointer=matchMedia("(hover:hover) and (pointer:fine) and (min-width:900px)");
const low=(navigator.hardwareConcurrency||8)<=4 || (navigator.deviceMemory||8)<=4 || !!navigator.connection?.saveData;
const options=new Set([...preset.options].map(o=>o.value));
const defaults={preset:"auto",intensity:72,motion:true};
let preferences=defaults;
try{preferences={...defaults,...JSON.parse(localStorage.getItem("rf-atmosphere"))};}catch{}
preset.value=options.has(preferences.preset)?preferences.preset:defaults.preset;
intensity.value=Number.isFinite(preferences.intensity)?preferences.intensity:defaults.intensity;
motion.checked=preferences.motion!==false;
root.dataset.adaptive=low?"low":"full";
function apply(save=false){
 if(preset.value==="auto")delete root.dataset.atmospherePreference;
 else root.dataset.atmospherePreference=preset.value;
 root.style.setProperty("--atmosphere-strength",String(Number(intensity.value)/100));
 const stopped=document.hidden||reduced.matches||!motion.checked||preset.value==="minimal";
 root.dataset.atmospherePaused=String(stopped);
 if(stopped){root.style.removeProperty("--parallax-x");root.style.removeProperty("--parallax-y");}
 if(save)try{localStorage.setItem("rf-atmosphere",JSON.stringify({preset:preset.value,intensity:Number(intensity.value),motion:motion.checked}));}catch{}
}
for(const field of [preset,intensity,motion])field.addEventListener("input",()=>apply(true));
document.addEventListener("visibilitychange",()=>apply());
reduced.addEventListener("change",()=>apply());
let frame=0;
document.addEventListener("pointermove",event=>{
 if(frame||low||!pointer.matches||root.dataset.atmospherePaused==="true")return;
 frame=requestAnimationFrame(()=>{
  frame=0;
  root.style.setProperty("--parallax-x",((event.clientX/innerWidth-.5)*17).toFixed(1)+"px");
  root.style.setProperty("--parallax-y",((event.clientY/innerHeight-.5)*12).toFixed(1)+"px");
 });
},{passive:true});
apply();
