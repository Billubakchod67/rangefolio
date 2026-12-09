import puppeteer from "./tools/audit-next/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js";
import assert from "node:assert/strict";
import fs from "node:fs";
import lighthouse from "./tools/audit-next/node_modules/lighthouse/core/index.js";
const origin=process.env.TEST_ORIGIN || "http://127.0.0.1:8765";
const browser=await puppeteer.launch({executablePath:process.env.BROWSER_PATH || "C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe",headless:true,userDataDir:process.cwd()+"/tools/browser-tests",args:["--disable-extensions","--no-first-run"]});
const page=await browser.newPage();
const failures=[];
page.on("pageerror",err=>failures.push(err.message));
try {
  await page.setViewport({width:390,height:844});
  const go=path=>page.goto(origin+path,{waitUntil:"domcontentloaded"});
  for(const path of ["/tools/","/dashboard/","/","/skins/","/agents/","/maps/"]) {
    await go(path);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),path+" overflows mobile viewport");
    await page.evaluate(fs.readFileSync("tools/audit-next/node_modules/axe-core/axe.min.js","utf8"));
    const violations=await page.evaluate(async()=> (await axe.run(document,{runOnly:["wcag2a","wcag2aa","wcag21aa"]})).violations.map(v=>v.id));
    assert.deepEqual(violations,[],path); console.log(path,"axe",JSON.stringify(violations));
  }
  await go("/dashboard/");
  await page.waitForSelector("#pick option");await page.$eval("#pick",n=>{n.closest("details").open=true;});
  const id=await page.$eval("#pick",n=>n.value);
  const file=await page.$("#file");
  await file.uploadFile();
  await page.evaluate(id=>{
    const dt=new DataTransfer();
    dt.items.add(new File([JSON.stringify({version:1,items:[id]})],"snapshot.json",{type:"application/json"}));
    const input=document.querySelector("#file");input.files=dt.files;input.dispatchEvent(new Event("change"));
  },id);
  await page.waitForSelector("#inventory input");await page.$eval("#inventory input",input=>{input.value="";});await page.type("#inventory input","875");
  assert.match(await page.$eval("#valuation",n=>n.textContent),/875 VP/);
  assert.equal(await page.$eval("#export",n=>n.disabled),false);
  await page.click("#wish"); await page.click("#dream"); await page.click("#compare");
  await page.click("#roll"); assert(await page.$$eval("#loadout li",x=>x.length>10));
  await page.click("#share"); const link=await page.$eval("#url a",a=>a.href);
  await page.goto(link);await page.waitForSelector("#shared li");
  await go("/dashboard/");await page.waitForSelector("#wishes li");await page.$eval("#erase",n=>{n.closest("details").open=true;});await page.click("#erase");
  assert.equal(await page.$$eval("#dreams [data-item]",x=>x.length),0);
  await go("/tools/");assert.match(await page.$eval("#mouse",n=>n.textContent),/320.00 eDPI/);
  await page.type("#xp","1000");await page.type("#days","3");assert.match(await page.$eval("#pace",n=>n.textContent),/334 XP/);
  await page.type("#needed","1500");await page.type("#pack","1000");await page.type("#cost","10");assert.match(await page.$eval("#purchase",n=>n.textContent),/2 pack/);
  await page.select("#preset","Open green");assert.match(await page.$eval("#code",n=>n.value),/0;P;c;1/);
  await page.evaluate(()=>navigator.serviceWorker.ready);
  await page.reload();await page.setOfflineMode(true);await page.reload();assert.equal(await page.title(),"Player tools | Rangefolio");await page.setOfflineMode(false);
  assert.deepEqual(failures,[]);console.log("Browser interactions passed");
  const port=Number(new URL(browser.wsEndpoint()).port);
  const result=await lighthouse(origin+"/tools/",{port,output:"json",onlyCategories:["performance","accessibility","best-practices","seo"],logLevel:"error"});
  fs.writeFileSync("tools/lighthouse-tools.json",result.report);
  console.log("Tools mobile Lighthouse",Object.fromEntries(Object.entries(result.lhr.categories).map(([k,v])=>[k,v.score])));
} finally { await browser.close(); }
