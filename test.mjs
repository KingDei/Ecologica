import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

// Simula únicamente las interfaces que usa la aplicación.
const script = readFileSync(new URL('./index.html',import.meta.url),'utf8').split('<script>')[1].split('</script>')[0];
const storage = new Map();
let csv;
function start(){
  const nodes = {};
  function node(){
    return {style:{}, children:[], append(...items){this.children.push(...items)},
      set textContent(value){this.text=value; this.children=[]},
      get textContent(){return this.text}, focus(){}, click(){}};
  }
  const document = {createElement:node,getElementById:id=>nodes[id]??=node()};
  for(const id of ["meals","waste"]) document.getElementById(id);
  vm.runInNewContext(script,{document,confirm:()=>true,Blob,setTimeout:()=>{},
    URL:{createObjectURL(blob){csv=blob}},
    localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)}});
  return nodes;
}
let ui = start();
function add(date,meals,kg){
  ui.day.value=date;
  ui.meals.valueAsNumber=meals;
  ui.waste.valueAsNumber=kg;
  ui.entry.onsubmit({preventDefault(){}});
}
ui.demo.onclick();
assert.equal(ui.historyList.children.length,7);
ui.demo.onclick();
assert.equal(ui.historyList.children.length,0);
add('2025-01-02',30,0);
add('2025-01-01',10,1);
add('2025-01-01',20,2);
assert.match(ui.notice.textContent,/Ya registraste/);
ui=start();
assert.equal(ui.avg.textContent,'25');
assert.match(ui.change.textContent,/-100/);
ui.csv.onclick();
assert.equal(await csv.text(),'fecha,raciones,restos_g\r\n2025-01-01,10,1000\r\n2025-01-02,30,0');
ui.historyList.children[0].children.at(-1).onclick();
assert.equal(start().avg.textContent,'100');
console.log('OK');
