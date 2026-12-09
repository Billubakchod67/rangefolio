import puppeteer from "./tools/audit-next/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js";
import lighthouse from "./tools/audit-next/node_modules/lighthouse/core/index.js";
import fs from "node:fs";
const base=process.env.TEST_ORIGIN||"http://127.0.0.1:8766";
const browser=await puppeteer.launch({executablePath:process.env.BROWSER_PATH||"C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe",userDataDir:process.cwd()+"/tools/release-browser",headless:true});
const only=(process.env.AUDIT_PATHS||"").split(",").filter(Boolean);
const results=only.length?JSON.parse(fs.readFileSync("release/audit.json","utf8")):{layout:[],lighthouse:{},findings:{}};
fs.mkdirSync("release/screens",{recursive:true});
const pages=fs.readdirSync("public",{withFileTypes:true}).filter(d=>d.isDirectory()&&fs.existsSync("public/"+d.name+"/index.html")).map(d=>d.name+"/");
const paths=["",...pages,"skins/"+fs.readdirSync("public/skins").find(x=>x!=="index.html")+"/","weapons/"+fs.readdirSync("public/weapons")[0]+"/"];
try{
 const page=await browser.newPage();
 for(const width of [390,768,1440]){
  await page.setViewport({width,height:900});
  for(const path of paths.filter(p=>!only.length||only.includes(p))){
    await page.goto(base+"/"+path,{waitUntil:"domcontentloaded",timeout:60000});
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
    const name=(path.replaceAll("/","-")||"home")+width;
    await page.screenshot({path:"release/screens/"+name+".webp",type:"webp",quality:65});
    results.layout=results.layout.filter(r=>r.path!==path||r.width!==width);results.layout.push({path,width,overflow});
  }
 }
 for(const path of paths.filter(p=>(!only.length||only.includes(p))&&!["404/","profile/","showcase/"].includes(p))){
   const result=await lighthouse(base+"/"+path,{port:Number(new URL(browser.wsEndpoint()).port),output:"json",onlyCategories:["performance","accessibility","best-practices","seo"],logLevel:"error",maxWaitForLoad:16000});
   results.lighthouse[path||"/"]=Object.fromEntries(Object.entries(result.lhr.categories).map(([k,c])=>[k,c.score]));
   results.findings[path||"/"]=Object.values(result.lhr.audits).filter(a=>a.score!==null && a.score<1 && a.scoreDisplayMode==="binary").map(a=>a.id); fs.writeFileSync("release/audit.json",JSON.stringify(results,null,2));console.log(path,results.lighthouse[path||"/"]);
 }
}finally{fs.writeFileSync("release/audit.json",JSON.stringify(results,null,2));await browser.close();}
