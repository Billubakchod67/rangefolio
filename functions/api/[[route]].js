const idPattern = /^[A-Za-z0-9_-]{22}$/;
const keyPattern = /^[A-Za-z0-9_-]{43}$/;
const topics = ["Catalog","Tools","Accessibility","Account integration"];
function reply(status, data) {
  return Response.json(data,{status,headers:{"Cache-Control":"no-store","X-Robots-Tag":"noindex, nofollow","X-Content-Type-Options":"nosniff","Content-Security-Policy":"default-src 'none'; frame-ancestors 'none'"}});
}
function opaque(bytes) {
  return btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(bytes)))).replaceAll("+","-").replaceAll("/","_").replace(/=+$/,"");
}
async function digest(key) {
  return [...new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(key)))].map(n=>n.toString(16).padStart(2,"0")).join("");
}
async function readBody(request) {
  const reader=request.body?.getReader();
  if(!reader) throw new TypeError();
  const pieces=[];let size=0;
  for(;;){
    const {done,value}=await reader.read();
    if(done)break;
    size+=value.byteLength;
    if(size>10000){await reader.cancel();throw new TypeError();}
    pieces.push(value);
  }
  const bytes=new Uint8Array(size);
  let at=0;
  for(const value of pieces){bytes.set(value,at);at+=value.byteLength;}
  return JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(bytes));
}
function fields(value,expected) {
  return value && !Array.isArray(value) && typeof value==="object" && Object.keys(value).sort().join(",")===expected;
}
export async function onRequest({request,env}){
  const url=new URL(request.url);
  const path=url.pathname;
  const db=env.RANGEFOLIO_DB;
  if(!db)return reply(503,{error:"Community storage unavailable"});
  try{
    if(request.method==="GET"){
      if(path==="/api/reviews"){
        const {results}=await db.prepare("SELECT topic,stars,count FROM reviews ORDER BY topic,stars").all();
        return reply(200,{ratings:results.map(r=>[r.topic,r.stars,r.count])});
      }
      const id=path.split("/").at(-1);
      if(path==="/api/profiles/"+id && idPattern.test(id)){
        const row=await db.prepare("SELECT items FROM profiles WHERE id=?").bind(id).first();
        if(row)return reply(200,{version:1,items:JSON.parse(row.items)});
      }
      return reply(404,{error:"Unavailable"});
    }
    if(request.method!=="POST")return reply(405,{error:"Method unavailable"});
    if(request.headers.get("Origin")!==url.origin || request.headers.get("Content-Type")?.split(";")[0]!=="application/json")
      return reply(403,{error:"Same-origin JSON required"});
    let body;
    try{body=await readBody(request);}catch{return reply(400,{error:"Invalid JSON request"});}
    if(path==="/api/remove"){
      if(!fields(body,"id,key")||typeof body.id!=="string"||typeof body.key!=="string"||!idPattern.test(body.id)||!keyPattern.test(body.key))
        return reply(400,{error:"Invalid request"});
      const result=await db.prepare("DELETE FROM profiles WHERE id=? AND digest=?").bind(body.id,await digest(body.key)).run();
      return result.meta.changes===1?reply(200,{deleted:true}):reply(403,{error:"Invalid management key"});
    }
    if(path==="/api/reviews"){
      if(!fields(body,"stars,topic")||!topics.includes(body.topic)||!Number.isInteger(body.stars)||body.stars<1||body.stars>5)
        return reply(400,{error:"Invalid request"});
      await db.prepare("INSERT INTO review_write(topic,stars) VALUES(?,?)").bind(body.topic,body.stars).run();
      return reply(201,{recorded:true});
    }
    if(path!=="/api/profiles")return reply(404,{error:"Unavailable"});
    if(!fields(body,"consent,items")||body.consent!==true||!Array.isArray(body.items)||body.items.length<1||body.items.length>100)
      return reply(400,{error:"Invalid request"});
    const catalog=await env.ASSETS.fetch(new Request(new URL("/catalog.json",url)));
    const known=new Set((await catalog.json()).map(s=>s.id));
    if(!body.items.every(id=>typeof id==="string"&&known.has(id)))return reply(400,{error:"Invalid request"});
    const id=opaque(16), key=opaque(32);
    await db.prepare("INSERT INTO profiles(id,digest,items) VALUES(?,?,?)").bind(id,await digest(key),JSON.stringify([...new Set(body.items)])).run();
    return reply(201,{id,key});
  }catch(err){
    if(String(err).includes("daily capacity"))return reply(429,{error:"Daily capacity reached"});
    return reply(503,{error:"Community storage unavailable"});
  }
}