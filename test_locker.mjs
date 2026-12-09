import assert from "node:assert/strict";
import {buildSlots,normalize,priceOf,readShare,shareHash} from "./locker-model.js";
const rows=[
 {id:"one",weapon:"Vandal",price:1775,themes:["Red"],tier:"Premium Edition",collection:"Oni"},
 {id:"two",weapon:"Vandal",price:875,themes:["Minimal"],tier:"Select Edition",collection:"Prism"},
 {id:"three",weapon:"Shorty",price:1775,themes:["Red"],tier:"Premium Edition",collection:"Oni"},
 {id:"four",weapon:"Melee",price:null,themes:["Red"],tier:"Premium Edition",collection:"Oni"},
];
const index=new Map(rows.map(r=>[r.id,r]));
const groups={Rifles:[{name:"Vandal",buddy:true}],Sidearms:[{name:"Shorty",buddy:true}],Melee:[{name:"Melee",buddy:false}]};
const buddies=new Set(["buddy"]);
const loadout=normalize({name:"  Oni 夜  ",slots:{Vandal:{id:"one",variant:1,buddy:"buddy"},Shorty:{id:"one"},Melee:{id:"four",buddy:"buddy"}}},index,groups,buddies);
assert.equal(loadout.name,"Oni 夜");
assert.equal(loadout.slots.Vandal.variant,1);
assert.equal(loadout.slots.Melee.buddy,"");
assert(!loadout.slots.Shorty);
assert.deepEqual(readShare(shareHash(loadout)),loadout);
assert.throws(()=>readShare("<script>"));
assert.deepEqual(priceOf(loadout.slots,index),{vp:1775,known:1,total:2});
const opts={weapons:["Vandal","Shorty","Melee"],existing:{},rows,index,criteria:{budget:3000},random:()=>0};
const budget=buildSlots(opts).slots;
assert.deepEqual(Object.values(budget).map(slot=>slot.id),["two","three"]);
assert.equal(priceOf(budget,index).vp,2650);
assert.match(buildSlots({...opts,existing:{Melee:loadout.slots.Melee}}).reason,/cannot be verified/);
const filtered=buildSlots({...opts,criteria:{budget:null,theme:"Red",family:"oni",favorites:new Set(["one","three"])}}).slots;
assert.deepEqual(Object.values(filtered).map(slot=>slot.id),["one","three"]);
console.log("Locker normalization, sharing, known-price aggregation, budget and theme filters passed.");
