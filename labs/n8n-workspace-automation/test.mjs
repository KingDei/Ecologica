import {readFileSync} from "node:fs";
import test from "node:test";
import assert from "node:assert/strict";
const load=p=>JSON.parse(readFileSync(new URL(p,import.meta.url)));
const wf=load('./workflow.json'), wh=load('./webhook.json');
const code=wf.nodes.find(n=>n.name==='Validate and route').parameters.jsCode;
const execute=(items)=>new Function('$input',code)({all:()=>items.map(json=>({json}))})[0].json;
test('same transform in both flows',()=>assert.equal(wh.nodes.find(n=>n.name==='Validate and route').parameters.jsCode,code));
test('routes fixture and deduplicates',()=>{
 const fixture=new Function(wf.nodes.find(n=>n.name==='Synthetic event batch').parameters.jsCode)().map(x=>x.json);
 const result=execute(fixture);
 assert.equal(result.rows.length,2);assert.equal(result.drafts.length,1);
 assert.deepEqual(result.errors.map(x=>x.code),['duplicate','conflict','invalid_item']);
});
test('invalid data fail closed',()=>assert.deepEqual(execute([{id:'bad id',subject:'x',priority:'urgent'}]).rows,[]));
test('normal requests have no draft',()=>assert.equal(execute([{id:'x',subject:'x',priority:'normal'}]).drafts.length,0));
