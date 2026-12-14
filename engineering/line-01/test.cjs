// node test.cjs path/to/Line.html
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
let image,count=0,clock=0,serial=0,clicks=0;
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
    constructor(url){assert(url.startsWith("data:audio/wav;base64,"));}
    play(){clicks++;return Promise.resolve();}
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
assert.deepEqual(poses.map(k=>k.frame),[1,14,42,70,82,100,120,163,208,220,242,265,288,333,378,401,424,436]);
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
assert(sample(208).tooth[2]<0);
assert.equal(sample(220).tooth[2],0);
assert.equal(sample(333).tray[1],-232);
assert(sample(14).left[0]>0&&sample(14).left[0]===-sample(14).right[0]);
const home=hash(),views=new Set();
for(const id of ["stack","side","hook","inside"]){
  click(id);views.add(hash());
}
assert.equal(views.size,4);
click("reset");assert.equal(hash(),home);
click("in");assert.notEqual(hash(),home);click("fit");assert.equal(hash(),home);
canvas.onpointerdown({pointerId:1,clientX:10,clientY:30});
canvas.onpointermove({clientX:100,clientY:60});canvas.onlostpointercapture();
assert.notEqual(hash(),home);click("fit");assert.equal(hash(),home);
for(const [id,first,last,focus] of [["caps",1,82,"side"],["ribbon",82,220,"side"],["caddy",220,436,"stack"]]){
  click(id);
  assert.deepEqual(read(),{chapter:id,frame:first,mode:focus});
  const closed=hash(),before=clicks;
  time(250);click("play");const paused=read().frame;
  time(500);assert.equal(read().frame,paused);
  click("play");finish();assert.equal(read().frame,last);
  assert.equal(hash(),closed);
  assert.equal(clicks,before+1);
  click("prev");assert(read().frame<last);
  click("next");assert.equal(read().frame,last);
  assert.equal(clicks,before+2);
  if(id==="caps"){
    assert.notEqual(scrub(42),closed);
    click("hook");assert.notEqual(scrub(1),scrub(14));
  } else if(id==="ribbon"){
    assert.notEqual(scrub(120),closed);
    assert.notEqual(scrub(208),closed);
    assert.notEqual(scrub(163),closed);
  } else {
    assert.notEqual(scrub(333),closed);
    click("inside");assert.notEqual(scrub(288),scrub(333));
  }
  assert.equal(clicks,before+2,"scrub must be silent");
}
click("sound");click("ribbon");finish();assert.equal(clicks,6);
click("caddy");time(430);click("reset");finish();assert.equal(hash(),home);
console.log("PASS",count,"frames, four cameras, three chapters, midpoints, audible cue events, mute, pause, scrub and reset");
