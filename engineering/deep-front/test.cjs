// Smoke-test all 20 states with the STEP-derived paths embedded in the viewer.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const page=fs.readFileSync(process.argv[2],'utf8');
const nodes={};
function node(id){return nodes[id]??={setAttribute(k,v){this[k]=v}}}
const buttons=[];
for(const [key,list] of Object.entries({pitch:[40,50],depth:[20,28,30,36,40]})){
  for(const v of list){
    assert(page.includes('value="'+v+'"'));
    buttons.push(Object.assign(node(key+v),{value:String(v),parentElement:{dataset:{key}}}));
  }
}
vm.runInNewContext(page.match(/<script>([\s\S]*?)<\/script>/)[1],{
  document:{querySelectorAll:()=>buttons,getElementById:node}
});
let count=0;
for(const h of [40,50])for(const d of [20,28,30,36,40]){
  node('pitch'+h).onclick();node('depth'+d).onclick();
  for(const plug of [false,true]){
    assert.equal(node('total').textContent,(220+d)+' mm');
    assert.equal(node('boardGap').textContent==='Interference',h===40&&d===20);
    assert.equal(node('wireGap').textContent==='Interference',d===20||(h===40&&d===28));
    assert.equal(node('p-plug').display,plug?'inline':'none');
    for(const id of ['s-skin','s-board','s-wire','s-floor','p-shell','p-wire','p-skin','p-plug']){
      assert(node(id).d.startsWith('M') && node(id).d.endsWith(' Z'));
    }
    node('toggle').onclick();
    count++;
  }
}
console.log('PASS',count,'states, board and cable clash cases, plug toggle and paths');
