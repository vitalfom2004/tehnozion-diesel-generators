"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const {test}=require("node:test");
if(!process.argv[2])throw Error("Укажите путь к HTML первым аргументом");
const html=fs.readFileSync(process.argv[2],"utf8");
const nodes=Object.fromEntries([...html.matchAll(/\sid="([^"]+)"/g)].map(m=>[m[1],{value:"",checked:false}]));
const get=id=>nodes[id];
const {estimate,phase}=vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1]+";({estimate,phase})",{
 document:{getElementById:get},window:{addEventListener(){},print(){}}
});
test("Верхние границы по типу и мощности",()=>{
 for(const [type,rows] of Object.entries({
  home:[[0,0],[1,70000],[15,70000],[16,0]],
  firm:[[14,0],[15,200000],[49,200000],[50,420000],[149,420000],[150,1200000],[299,1200000],[300,3200000],[1000,3200000],[1001,0]]
 }))for(const [kw,cap] of rows){
   const r=estimate(type,kw,20000000,5000,true);
   assert.equal(r.limit,cap,type+" "+kw);
   assert.equal(r.after,20005000-cap);
 }
});
test("Предел по доле цены без учёта доставки и монтажа",()=>{
 assert.equal(estimate("home",10,"100 001",50000,true).limit,50000.5);
 assert.equal(estimate("firm",50,"100001","10000",true).after,80000.7);
 assert.equal(estimate("home",15,140000,0,true).limit,70000);
});
test("Нет подтверждения, дробная мощность или пропуск",()=>{
 assert.equal(estimate("home",10,180000,20000,false).limit,undefined);
 for(const k of ["","15,5","10.5","3e2","-10","1 0"]){
  const r=estimate("home",k,180000,20000,true);
  assert.equal(r.full,200000);assert.equal(r.limit,undefined);
 }
 for(const v of ["","-2","12.5","1e5","10 0"])assert.equal(estimate("firm",50,450000,v,true).full,null);
 assert.equal(estimate("firm",50,"0",0,true).full,null);
});
test("Оба примера, смена параметров и очистка",()=>{
 const digits=id=>Number(get(id).textContent.replace(/\D/g,""));
 assert.equal(get("confirmed").checked,false);
 for(const [kind,total,limit,net] of [["home",200000,70000,130000],["firm",2100000,420000,1680000]]){
  get(kind).onclick();
  assert.equal(digits("full"),total);
  assert.equal(get("confirmed").checked,false);assert.equal(get("result").hidden,true);
  get("confirmed").checked=true;get("confirmed").onchange();
  assert.equal(get("result").hidden,false);
  assert.equal(digits("limit"),limit);assert.equal(digits("after"),net);
  get("price").oninput();assert.equal(get("result").hidden,true);assert.equal(get("limit").textContent,"");
 }
 get("clear").onclick();assert.equal(get("full").textContent,"—");
});
test("Местные даты Севастополя и исторический режим",()=>{
 assert.match(phase(Date.parse("2026-11-15T20:59:59Z")),/до начала/);
 for(const d of ["2026-11-15T21:00:00Z","2026-12-16T00:00:00Z","2027-03-31T20:59:59Z"])assert.equal(phase(Date.parse(d)),"");
 assert.match(phase(Date.parse("2027-03-31T21:00:00Z")),/Исторический/);
 assert.match(phase(Date.parse("2027-04-01T21:00:00Z")),/Исторический/);
});
test("Самостоятельный HTML с двумя статическими переходами",()=>{
 assert.match(html,/default-src 'none'/);
 assert.doesNotMatch(html,/\b(fetch|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|WebSocket)\b|\ssrc=/);
 const links=[...html.matchAll(/href="([^"]+)"/g)].map(x=>x[1]).sort();
 assert.deepEqual(links,["https://tehnozion.com/contacts?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=dgu_guide&amp;utm_content=limit_contacts","https://tz-krd.ru/post/kak-rasschitat-moshchnost-dizelnogo-generatora-dlya-predpriyatiya?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=dgu_guide&amp;utm_content=limit_load"]);
});
