import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import {spawn} from "node:child_process";
import assert from "node:assert/strict";
import puppeteer from "./tools/audit-next/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js";
const origin="http://127.0.0.1:8874";
const temp=fs.mkdtempSync(path.join(process.cwd(),"tools","beta-test-"));
const server=spawn(process.env.PYTHON||"tools/runtime/python.exe",["server.py"],{env:{...process.env,RF_DB:path.join(temp,"community.sqlite"),SITE_ORIGIN:origin,PORT:"8874"},stdio:"inherit"});
let browser;
try{
 for(let i=0;i<40;i++){try{if((await fetch(origin+"/api/reviews")).ok)break;}catch{}await new Promise(r=>setTimeout(r,150));}
 browser=await puppeteer.launch({executablePath:process.env.BROWSER_PATH||"C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe",userDataDir:path.join(temp,"browser"),headless:true});
 const page=await browser.newPage();const go=p=>page.goto(origin+p,{waitUntil:"domcontentloaded"});
 const client=await page.createCDPSession();await client.send("Page.setDownloadBehavior",{behavior:"allow",downloadPath:temp});
 await go("/skins/");await page.type("#global-search","Oni Phantom");await page.waitForSelector("#global-results a");assert.match(await page.$eval("#global-results",n=>n.textContent),/Oni Phantom/);
 await page.$eval(".filter-advanced",el=>{el.open=true;});await page.type("#collection","Oni");await page.select("#cost-filter","1775");await page.select("#animation","1");
 await page.waitForFunction(()=>document.querySelector("#count").textContent.includes("matching skins"));
 assert((await page.$$eval("#skin-results strong",nodes=>nodes.map(n=>n.textContent))).includes("Oni Phantom"));
 await go("/dashboard/");await page.waitForSelector("#pick option");await page.$eval("#pick",n=>{n.closest("details").open=true;});
 const ids=[];
 for(const name of ["Oni Phantom","Prime Vandal"]){
   await page.$eval("#search",(n,name)=>{n.value=name;n.dispatchEvent(new Event("input"));},name);
   ids.push(await page.$eval("#pick",n=>n.value));await page.click("#compare");
 }
 assert.equal((await page.$$("#comparison video")).length,2);
 const playback=await page.$eval("#comparison video",async v=>{v.muted=true;try{await Promise.race([v.play(),new Promise((_,reject)=>setTimeout(reject,15000))]);v.pause();return true;}catch{return false;}});
 console.log("First video played:",playback);
 await page.evaluate(ids=>{const dt=new DataTransfer();dt.items.add(new File([JSON.stringify({version:1,items:ids})],"collection.json"));const f=document.querySelector("#file");f.files=dt.files;f.dispatchEvent(new Event("change"));},ids);
 await page.waitForFunction(()=>document.querySelector("#valuation").textContent.includes("3,550"));
 fs.mkdirSync("release/screens",{recursive:true}); await page.$eval("#comparison",n=>n.scrollIntoView()); await page.screenshot({path:"release/screens/demo-comparison.webp",quality:80}); await page.type("#card-name","Preview collection");await page.click("#download-card");
 await page.click("#consent");await page.click("#publish");await page.waitForSelector("#managed a");
 const link=await page.$eval("#managed a",a=>a.href);
 await page.click("#managed button:last-child");
 let backup;
 for(let i=0;i<40;i++){backup=fs.readdirSync(temp).find(f=>/^rangefolio-private-.*\.json$/.test(f));if(backup)break;await new Promise(r=>setTimeout(r,100));}
 assert(backup);assert(fs.existsSync(path.join(temp,"rangefolio-showcase.png")));
 await page.goto(link);await page.waitForSelector("#profileItems li");assert.equal((await page.$$("#profileItems li")).length,2); await page.screenshot({path:"release/screens/demo-self-reported-profile.webp",quality:80});
 await page.evaluate(()=>localStorage.clear());await go("/dashboard/");
 await (await page.$("#restore")).uploadFile(path.join(temp,backup));await page.waitForSelector("#managed button");await page.evaluate(()=>[...document.querySelectorAll("#managed button")].find(b=>b.textContent==="Delete public profile").click());
 await page.waitForFunction(()=>document.querySelector("#publishStatus").textContent==="Profile deleted.");
 assert.equal((await fetch(origin+"/api/profiles/"+new URL(link).hash.slice(1))).status,404);
 await go("/tools/");
 for(const preset of ["Compact cyan","Open green","White cross"]){await page.select("#preset",preset);assert.match(await page.$eval("#code",n=>n.value),/^0;P;c;[015];h;0;0l;\d+;0t;1;0o;\d+;0a;1;0m;0;0f;0;1b;0$/);}
 const formats=await page.evaluate(()=>{let count=0;for(const preset of document.querySelector("#preset").options){const select=document.querySelector("#preset");select.value=preset.value;select.dispatchEvent(new Event("change"));for(let length=1;length<=10;length++)for(let gap=0;gap<=10;gap++){document.querySelector("#length").value=length;const g=document.querySelector("#gap");g.value=gap;g.dispatchEvent(new Event("input",{bubbles:true}));const code=document.querySelector("#code").value;if(!code.includes(";0l;"+length+";0t;1;0o;"+gap+";"))throw Error("Crosshair range mismatch");count++;}}return count;});assert.equal(formats,330);
 console.log("Passed search, combined filters, source pricing, comparison players, PNG export, private-file recovery, deletion and crosshair format checks.");
}finally{if(browser)await browser.close();server.kill();}
