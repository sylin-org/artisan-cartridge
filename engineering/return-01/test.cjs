const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const page=fs.readFileSync(process.argv[2],"utf8");
const items={}, buttons=[];
function node(id){return items[id]??={setAttribute(k,v){this[k]=v}}}
for(const [key,opts] of Object.entries({pitch:[40,50],mode:["stock","same","trim","foot"]})){
  for(const value of opts){
    assert(page.includes('value="'+value+'"'));
    buttons.push(Object.assign(node(value),{value:String(value),parentElement:{dataset:{key}}}));
  }
}
vm.runInNewContext(page.match(/<script>([\s\S]*?)<\/script>/)[1], {
  document:{getElementById:node,querySelectorAll:()=>buttons}
});
for(const h of [40,50]){
  node(h).onclick();
  for(const mode of ["stock","trim","same","foot"]){
    node(mode).onclick();
    const x=Number.parseFloat(node("gain").textContent);
    const delta=Number.parseFloat(node("depthChange").textContent);
    assert.equal(Math.sign(x),mode==="stock"?0:mode==="trim"?-1:1);
    assert.equal(delta,mode==="foot"?8:mode==="trim"?-8*22/h:0);
    const ys=Array.from(node("skin").d.matchAll(/[ML](-?[\d.]+),/g),m=>Number(m[1]));
    assert(Math.abs(Math.min(...ys)-(-36+.4*22/h-delta))<.0001);
    assert.equal(node("reference").display,mode==="stock"?"none":"inline");
    if(mode!=="stock"){
      node("overlay").onclick();
      assert.equal(node("reference").display,"none");
      node("overlay").onclick();
    }
  }
}
console.log("PASS 8 sections, projection measurements and original outline toggles");
