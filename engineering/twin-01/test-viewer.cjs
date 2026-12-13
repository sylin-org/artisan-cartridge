// Run the generated review in Node with a small substitute for the browser.
// Exercises the real rasterizer and controls. CSS and font layout need a browser.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const page = fs.readFileSync(process.argv[2], 'utf8');
const js = page.match(/<script>([\s\S]*?)<\/script>/)[1];
let labels = [], frames = 0, pixels;
const context = {
  createImageData: (w,h) => ({data:new Uint8ClampedArray(w*h*4)}),
  putImageData(p) {pixels=p.data; labels=[]; frames++; assert(pixels.some(v=>v));},
  fillText(value,x,y) {labels.push({value,x,y});},
  save(){}, restore(){}, beginPath(){}, moveTo(){}, lineTo(){}, stroke(){}
};
function element() {
  return {style:{}, children:[], clientWidth:450, clientHeight:290,
    getContext:()=>context, append(...kids){this.children.push(...kids);},
    setAttribute(k,v){this[k]=v;}, replaceChildren(){this.children=[];}};
}
const dom = new Map();
function get(key) {
  if (!dom.has(key)) dom.set(key,element());
  return dom.get(key);
}
get('travel').max = Number(page.match(/type="range"[^>]+max="(\d+)"/)[1]);
assert.equal(get('travel').max,232);
vm.runInNewContext(js, {
  document:{querySelector:get, getElementById:get, createElement:element},
  window:{addEventListener(){}}, requestAnimationFrame:fn=>fn()
});
const choose = i => get('scenes').children[i].onclick();
assert(get('angled')['aria-pressed']);
const loaded = pixels;
choose(1);
assert.notDeepEqual(pixels,loaded);
choose(2);
assert(get('rear')['aria-pressed']);
const sorted = labels.sort((a,b)=>a.x-b.x);
assert.deepEqual(sorted.filter(p=>p.value.startsWith('BOARD')).map(p=>p.value),
                 ['BOARD B','BOARD A']);
assert.deepEqual(sorted.filter(p=>!p.value.startsWith('BOARD')).map(p=>p.value),
                 ['PWR','LAN','USB3','USB2','PWR','LAN','USB3','USB2']);
for(const {x,y} of labels) {
  assert(x>0 && y>0 && x<get('canvas').width && y<get('canvas').height);
}
choose(3);
assert.equal(get('motion').hidden,false);
for(const view of ['front','top','side']) get(view).onclick();
function position(mm) {
  get('travel').value=mm;
  get('travel').oninput();
  assert.equal(get('travelOut').textContent,mm+' mm');
  return pixels;
}
const seated = position(0), out = position(232);
assert.notDeepEqual(seated,out);
// In side view, the rear half of the fixed shell must be pixel-stable.
const w=get('canvas').width, h=get('canvas').height;
let opaque=0;
for(let y=0;y<h;y++) for(let x=Math.floor(.76*w);x<w;x++) {
  const i=(y*w+x)*4;
  if(!seated[i+3]) continue;
  opaque++;
  for(let k=0;k<4;k++) assert.equal(out[i+k],seated[i+k]);
}
assert(opaque>500);
assert.deepEqual(position(0),seated);
choose(0);
assert.deepEqual(pixels,loaded);
console.log('PASS',frames,'frames, rear groups, camera controls, fixed shell and reversible pull');
