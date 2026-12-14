// node test.cjs path/to/Live.html
// Run the embedded controls and CPU renderer with a deterministic clock.
// Browser layout, hardware rendering and audio need separate checks.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const page = fs.readFileSync(process.argv[2], 'utf8');
const scripts = [...page.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length, 1, 'expected a single inline program');

let now = 0, next = 0, frames = 0, pixels;
const pending = new Map();
const ctx = {
  createImageData(width,height){
    return {width,height,data:new Uint8ClampedArray(width*height*4)};
  },
  putImageData(image){
    pixels = image.data;
    ++frames;
    assert(pixels.some(x=>x), 'blank frame '+frames);
  }
};
const elements = new Map();
for(const match of page.slice(0,scripts[0].index).matchAll(/\bid=["']([^"']+)["']/g)){
  const id = match[1];
  assert(!elements.has(id), 'duplicate element '+id);
  elements.set(id, {id,style:{},hidden:false,disabled:false,
    setAttribute(key,val){this[key]=String(val);}});
}
function get(id){
  assert(elements.has(id), 'missing element '+id);
  return elements.get(id);
}
Object.assign(get('canvas'), {clientWidth:520,clientHeight:340,
  getContext:type=>type==='2d' ? ctx : null});
const browser = {
  document:{getElementById:get}, addEventListener(){},
  performance:{now:()=>now},
  requestAnimationFrame(fn){pending.set(++next,fn); return next;},
  cancelAnimationFrame(id){pending.delete(id);}
};
const run = vm.compileFunction(scripts[0][1]+'\nreturn {scene,read:()=>state};',
  ['window',...Object.keys(browser)]);
const {scene,read} = run(browser,...Object.values(browser));
function flush(){
  let ticks = 0;
  while(pending.size){
    assert(++ticks<=160, 'animation did not settle');
    now += 150;
    for(const [id,fn] of [...pending]) if(pending.delete(id)) fn(now);
  }
}
function click(id){
  const button = get(id);
  assert.equal(typeof button.onclick,'function','unbound button '+id);
  if(!button.disabled) button.onclick();
  flush();
}
function expect(left,right,pull=0,parked=false,empty=false){
  const {forward,park} = parked ? scene : {forward:0,park:0};
  for(const [key,value] of Object.entries({left,right,pull,forward,park,empty}))
    assert.equal(read()[key],value,key+' in '+JSON.stringify(read()));
  assert.equal(get('travel').disabled,!parked||empty);
  assert.equal(get('markL')['data-on'],left&&!empty?'yes':'no');
  assert.equal(get('markR')['data-on'],right&&!empty?'yes':'no');
}
// The renderer reuses a single image buffer. Store independent fingerprints.
const image = ()=>createHash('sha256').update(pixels).digest('hex');
function green(){
  click('witness');
  let count = 0;
  for(let i=0;i<pixels.length;i+=4){
    const g = pixels[i+1];
    // Separate the mint flags from the darker teal PCBs and grey shells.
    if(g>1.9*pixels[i] && g>1.24*pixels[i+2]){
      const side = i/4%get('canvas').width < get('canvas').width/2 ? 'left' : 'right';
      assert(read()[side] && !read().empty, 'false witness on '+side);
      ++count;
    }
  }
  return count;
}
flush();
assert.equal(scene.parts.length,38);
assert.equal(scene.poses.at(-1).frame,284);
expect(1,1);
const home = image(), views = new Set();
for(const id of ['stack','inside','rear','witness','keyway']){
  click(id);
  views.add(image());
}
assert.equal(views.size,5,'inspection views must be distinct');
click('reset');
assert.equal(image(),home);
click('pull');
expect(1,1);

for(const [first,second] of [['left','right'],['right','left']]){
  const both = green();
  click(first);
  click('front');
  expect(+(first==='right'),+(first==='left'));
  const one = green();
  click(second);
  expect(0,0);
  const neither = green();
  assert(both>one && one>neither && neither===0,
    'visible witness pixels after releasing '+first+': '+[both,one,neither]);
  click('front');
  expect(0,0,0,true);
  click('front');
  expect(0,0);
  click(first);
  expect(+(first==='left'),+(first==='right'));
  click(second);
  expect(1,1);
  assert.equal(green(),both);
}

click('short');
expect(0,0,4);
click('front');
expect(0,0,4,true);
click('front');
expect(0,0,4);
click('keyway');
for(const side of ['left','right']){
  click(side);
  expect(0,0,4);
}
click('pull');
expect(0,0);
click('front');
expect(0,0,0,true);
click('stack');
function slide(mm){
  const slider = get('travel');
  assert(!slider.disabled);
  slider.value = String(mm);
  slider.oninput();
  flush();
  expect(0,0,mm,true);
  return image();
}
const seated = slide(0), partial = slide(112), out = slide(232);
assert.equal(new Set([seated,partial,out]).size,3);
click('front');
expect(0,0,232,true);
assert.equal(slide(112),partial);
assert.equal(slide(0),seated);
click('pull');
expect(0,0,232,true);
click('pull');
expect(0,0,0,true);

click('empty');
expect(0,0,0,false,true);
click('keyway');
const clear = image();
click('left');
click('right');
expect(1,1,0,false,true);
assert.notEqual(image(),clear,'empty bay must still show the right pin moving');
assert.equal(green(),0,'an empty tray cannot show a seated flag');
click('left');
click('right');
click('front');
expect(0,0,0,true,true);
for(const id of ['stack','inside','witness','rear','keyway']) click(id);
click('reset');
expect(1,1);
assert.equal(image(),home);
for(let i=0;i<2;i++){
  const before = frames;
  click('play');
  assert(frames-before>60, 'incomplete demo');
  expect(1,1);
  assert.equal(image(),home,'demo must return to the initial pixels');
}
console.log('PASS',frames,'frames, five views, both lock orders, witnesses, short and empty tray, reversible travel and two cycles');
