import assert from "node:assert/strict";
import fs from "node:fs";
const {snapshot,SnapshotFile}=await import("data:text/javascript;base64,"+fs.readFileSync("providers.js").toString("base64"));
const known=new Set(["known"]);
const read=obj=>snapshot(new SnapshotFile(JSON.stringify(obj)),known);
assert.deepEqual(read({version:1,items:["known","known"]}),{version:1,items:["known"]});
for(const input of [null,{}, {version:2,items:[]},{version:1,items:["unknown"]},{version:1,items:[],account:"unexpected"},{version:1,items:new Array(2001).fill("known")}]) assert.throws(()=>read(input));
console.log("Snapshot allowlist and rejection tests passed.");
