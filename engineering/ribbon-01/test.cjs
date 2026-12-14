// node test.cjs path/to/Ribbon.html
// Exercise the actual embedded script and CPU renderer on a deterministic clock.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const {createHash}=require("node:crypto");
const html=fs.readFileSync(process.argv[2],"utf8");
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length,1);
const elements=new Map();
for(const m of html.slice(0,scripts[0].index).matchAll(/\bid="([^"]+)"/g)){
  const key=m[1];
  assert(!elements.has(key),key);
  elements.set(key,{setAttribute(k,v){this[k]=String(v);}});
}
function get(id){assert(elements.has(id),id);return elements.get(id);}
let image,count=0,clock=0,serial=0;
const cues=[];
const queue=new Map(),ctx={
  createImageData(width,height){return {width,height,data:new Uint8ClampedArray(width*height*4)};},
  putImageData(p){
    ++count;image=p.data;
    assert(image.some(v=>v),"blank frame "+count);
  }
};
const canvas=Object.assign(get("canvas"),{
  clientWidth:400,clientHeight:255,getContext:k=>k==="2d"?ctx:null,setPointerCapture(){}
});
const env={document:{getElementById:get},window:{addEventListener(){}},
  performance:{now:()=>clock},requestAnimationFrame(fn){queue.set(++serial,fn);return serial;},
  cancelAnimationFrame(id){queue.delete(id);},
  Audio:class {
    constructor(url){assert(url.startsWith("data:audio/wav;base64,"));this.uri=url;}
    play(){cues.push([read().frame,scene.sound.indexOf(this.uri)]);return Promise.resolve();}
  }
};
const run=vm.compileFunction(scripts[0][1]+"\nreturn {scene,sample,read:()=>({chapter,frame,mode})};",Object.keys(env));
const {scene,sample,read}=run(...Object.values(env));
const hash=()=>createHash("sha256").update(image).digest("hex");
const click=id=>{assert(!get(id).disabled,id);get(id).onclick();};
function time(ms){
  clock+=ms;
  for(const [id,fn] of [...queue]) if(queue.delete(id)) fn(clock);
}
function finish(){
  let n=0;
  while(queue.size){assert(++n<=100,"stuck animation");time(150);}
}
function scrub(t){
  const range=get("scrub");
  assert(t>=range.min&&t<=range.max);
  range.value=t;range.oninput();
  assert.equal(read().frame,t);
  assert(!queue.size);
  return hash();
}
const poses=scene.poses;
assert.deepEqual(poses.map(k=>k.frame),[1,14,42,70,82,120,163,208,242,265,288,333,378,401,424,436]);
for(const [i,p] of poses.entries()){
  assert.deepEqual(sample(p.frame),p.offsets);
  assert.deepEqual(sample(p.frame).fixed,[0,0,0]);
  if(!i)continue;
  const prev=poses[i-1],mid=sample((prev.frame+p.frame)/2);
  for(const [g,vec] of Object.entries(p.offsets)) for(let j=0;j<3;j++)
    assert(Math.abs(mid[g][j]-(prev.offsets[g][j]+vec[j])/2)<1e-8,g);
}
assert.equal(sample(120).rail[1],5);
assert.equal(sample(163).rail[1],202);
// Only the lower right ribbon moves, always along the length of its tracks.
assert(scene.parts.length>=60);
assert(!scene.parts.some(p=>/Key$|InkArrow/.test(p.name)));
const ribbons=scene.parts.filter(p=>p.name.endsWith("Ribbon"));
assert.equal(ribbons.length,4);
const part=name=>{const p=scene.parts.find(p=>p.name===name);assert(p,name);return p;};
const center=(name,t)=>{
  const p=part(name),[lo,hi]=p.limits[1];
  return (lo+hi)/2+sample(t)[p.group][1];
};
for(const p of ribbons){
  assert(Math.abs(p.limits[1][1]-220)<.001);
  const prefix=p.name.slice(0,-6);
  assert.equal(p.group,prefix==="rightBase"?"rail":"fixed");
  for(const mark of ["Tip",..."LOCK"])
    assert.equal(part(prefix+"Ink"+mark).group,p.group);
  const shell=prefix.replace("Base","Lower").replace("Top","Middle");
  assert.equal(part(shell+"Datum").group,"fixed");
  for(const n of [shell+"Datum",prefix+"InkTip"]) assert(Math.abs(center(n,82)-31.6)<.001);
}
for(const [frame,back] of [[82,0],[101,2.5],[120,5],[163,202],[208,0]]){
  const offsets=sample(frame);
  assert.deepEqual(Object.keys(offsets).sort(),["fixed","left","nose","rail","right","tray"]);
  for(const [group,vec] of Object.entries(offsets))
    assert.deepEqual(vec,[0,group==="rail"?back:0,0]);
  const tail=part("rightBaseRibbon").limits[1][1]+offsets.rail[1];
  assert(Math.abs(tail-220-back)<.001);
  assert(Math.abs(center("rightBaseInkTip",frame)-center("rightLowerDatum",frame)-back)<.001);
  for(const ch of "LOCK"){
    const n="rightBaseInk"+ch;
    assert(Math.abs(center(n,frame)-center(n,82)-back)<.001);
  }
}
assert.equal(sample(333).tray[1],-232);
assert(sample(14).left[0]>0&&sample(14).left[0]===-sample(14).right[0]);
const home=hash(),views=new Set();
for(const id of ["stack","grille","side","marks","hook","inside"]){
  click(id);views.add(hash());assert.equal(get(id)["aria-pressed"],"true");
}
assert.equal(views.size,6);
click("reset");assert.equal(hash(),home);
click("in");assert.notEqual(hash(),home);click("fit");assert.equal(hash(),home);
canvas.onkeydown({key:"ArrowRight",preventDefault(){}});
assert.notEqual(hash(),home);click("fit");assert.equal(hash(),home);
canvas.onpointerdown({pointerId:1,clientX:10,clientY:30});
canvas.onpointermove({clientX:100,clientY:60});canvas.onlostpointercapture();
assert.notEqual(hash(),home);click("fit");assert.equal(hash(),home);
for(const [id,first,last,focus] of [["caps",1,82,"side"],["ribbon",82,208,"marks"],["caddy",208,436,"stack"]]){
  click(id);
  assert.deepEqual(read(),{chapter:id,frame:first,mode:focus});
  const closed=hash(),before=cues.length,expected=[last,id==="ribbon"?1:0];
  time(250);click("play");const paused=read().frame;
  time(500);assert.equal(read().frame,paused);
  click("play");finish();assert.equal(read().frame,last);
  assert.equal(hash(),closed);
  assert.deepEqual(cues.slice(before),[expected]);
  click("prev");assert(read().frame<last);
  click("next");assert.equal(read().frame,last);
  assert.deepEqual(cues.slice(before),[expected,expected]);
  if(id==="caps"){
    assert.notEqual(scrub(42),closed);
    click("grille");assert.notEqual(scrub(1),scrub(42));
    click("hook");assert.notEqual(scrub(1),scrub(14));
  } else if(id==="ribbon"){
    assert.notEqual(scrub(120),closed);
    assert.equal(get("distance").textContent,"5.0 mm back");
    assert.equal(scrub(82),scrub(208));
    assert.equal(hash(),closed);
    assert.notEqual(scrub(163),closed);
    click("side");assert.notEqual(scrub(163),scrub(208));
  } else {
    assert.notEqual(scrub(333),closed);
    click("inside");assert.notEqual(scrub(288),scrub(333));
  }
  assert.equal(cues.length,before+2,"scrub must be silent");
}
assert.equal(cues.length,6);
click("sound");click("ribbon");finish();assert.equal(cues.length,6);
click("caddy");time(430);click("reset");finish();assert.equal(hash(),home);
console.log("PASS",count,"frames, six cameras, three chapters, straight ribbon travel, paired tips and moving letters, midpoints, detent cue at frame 208, cap cues, mute, keyboard orbit, pause, scrub and reset");
