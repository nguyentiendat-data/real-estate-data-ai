// Lightweight Node DOM-stub smoke; not a real browser or visual test.
const fs=require("fs"),vm=require("vm"),assert=require("assert");
const html=fs.readFileSync("dashboard/index.html","utf8");
const snapshot=html.match(/<script type="application\/json" id="snapshot">([^]*?)<\/script>/)[1];
const script=html.match(/<script>\s*("use strict";[^]*?)<\/script>/)[1];
class El{
 constructor(tag="div"){this.tag=tag;this.children=[];this.textContent="";this.value="";this.className="";this.style={};this.handlers={};this.disabled=false;}
 append(...v){this.children.push(...v)} replaceChildren(...v){this.children=v} add(v){this.children.push(v)} addEventListener(n,fn){this.handlers[n]=fn} click(){if(this.onclick)this.onclick()} requestSubmit(){return this.onsubmit({preventDefault(){}})}
}
const elements=new Map();const get=id=>{if(!elements.has(id))elements.set(id,new El());return elements.get(id)};get("snapshot").textContent=snapshot;
const document={getElementById:get,createElement:t=>new El(t),querySelectorAll:()=>[]};
const context={document,Option:function(t,v){this.textContent=t;this.value=v},location:{protocol:"file:"},console,Number,Blob,URL};
vm.createContext(context);vm.runInContext(script,context);
assert.strictEqual(get("kCount").textContent,"1.194");
get("district").value="Thủ Đức";get("district").handlers.input();assert.strictEqual(get("kCount").textContent,"398");
get("maxPrice").value="3";get("maxPrice").handlers.input();assert.strictEqual(get("kCount").textContent,"140");
get("reset").click();assert.strictEqual(get("kCount").textContent,"1.194");
assert.strictEqual(get("listingTable").children.length,8);
get("next").click();assert(get("pageInfo").textContent.includes("Trang 2/"));
get("maxPrice").value=".01";get("maxPrice").handlers.input();assert.strictEqual(get("kCount").textContent,"0");
get("reset").click();get("question").value="Atlas Garden tiện ích?";get("askForm").requestSubmit();assert(get("answer").textContent.includes("127.0.0.1"));
console.log("PASS JS DOM-stub: render, district filter, price threshold, reset, pagination, empty state, offline assistant prompt.");
