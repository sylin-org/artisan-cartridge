// Check the generated page's controls against its actual STEP sections.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const page=fs.readFileSync(process.argv[2],'utf8');
const nodes={};
function node(id){return nodes[id]??={style:{},setAttribute(k,v){this[k]=v}}}
const choices={mode:['on','off','pull'],deck:['202','216'],pitch:['40','50'],depth:['6','10']};
const buttons=Object.entries(choices).flatMap(([key,values])=>values.map(value=>{
  assert(page.includes('value="'+value+'"'));
  return Object.assign(node(key+value),{value,parentElement:{dataset:{key}}});
}));
vm.runInNewContext(page.match(/<script>([\s\S]*?)<\/script>/)[1],{
  document:{getElementById:node,querySelectorAll:()=>buttons}
});
let count=0;
for(const length of choices.deck)for(const pitch of choices.pitch)for(const depth of choices.depth){
  node('modeon').onclick();
  node('deck'+length).onclick();node('pitch'+pitch).onclick();node('depth'+depth).onclick();
  for(const mode of choices.mode){
    node('mode'+mode).onclick();
    const clash=length==='216'&&pitch==='40'&&depth==='10'&&mode==='on';
    assert.equal(node('warning').display,clash?'inline':'none');
    assert.equal(node('cover').display,mode==='on'?'inline':'none');
    assert.equal(node('finger').display,mode==='on'?'none':'inline');
    assert.equal(node('width').textContent,(length-182+(mode==='pull'?12:0))+' mm to roof');
    for(const id of ['floor','board','pack','lower','shell','finger','fascia']){
      const path=node(id).d;
      assert(path.startsWith('M') && path.endsWith(' Z') && !path.includes('NaN'));
    }
    const stations=Array.from(node('floor').d.matchAll(/[ML](-?[\d.]+),/g),m=>Number(m[1]));
    assert.equal(Math.min(...stations),204-length);
    assert.equal(Math.max(...stations),220);
    count++;
  }
}
console.log('PASS',count,'states, projected grip, sections, clearance warning and movement');
