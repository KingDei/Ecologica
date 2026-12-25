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
assert.equal(ui.historyList.children.length,14);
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
storage.clear();
ui=start();
assert.match(ui.prediction.textContent,/7 jornadas/);
for(let i=1;i<=4;i++) add('2025-02-0'+i,12,0);
assert.equal(ui.consent.disabled,true);
add('2025-02-05',1,0);
assert.equal(ui.consent.disabled,true);
add('2025-02-06',12,1.6);
assert.match(ui.comparison.textContent,/64 g\/ración de diferencia/);
assert.equal(ui.consent.disabled,false);
csv=null;
ui.aggregate.onclick();
assert.equal(csv,null);
ui.consent.checked=true;
ui.consent.onchange();
ui.aggregate.onclick();
assert.equal(await csv.text(),'mes,raciones_aprox,restos_kg_aprox\r\n2025-02,60,2');
assert.equal(ui.aggregate.disabled,true);
ui.demo.onclick();
assert.equal(ui.consent.disabled,true);
assert.match(ui.prediction.textContent,/7 predicciones/);
ui.demo.onclick();
for(let i=7;i<=12;i++) add('2025-02-'+String(i).padStart(2,'0'),20,1);
assert.match(ui.prediction.textContent,/20 raciones estimadas \(última jornada\)/);
ui.target.value='2025-02-12';
ui.target.onchange();
assert.match(ui.prediction.textContent,/posterior/);
ui.windowSize.value='7';
ui.windowSize.onchange();
assert.match(ui.comparison.textContent,/Faltan 2/);
console.log('OK');
