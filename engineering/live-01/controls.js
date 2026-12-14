const $=id=>document.getElementById(id);
const canvas=$("canvas"),stage=createStage(canvas,scene.parts);
const home={left:1,right:1,forward:0,park:0,pull:0,empty:false};
const views={
  stack:[.48,.38,"The side walls stay stacked. Release both catches, remove the complete front and slide out the TWIN caddy."],
  witness:[0,0,"Look straight through the two windows above the amber tabs. Each shutter reveals a mint mark carried by the tray."],
  inside:[.42,1.01,"Shell and neighbors hidden. The two boards, power leads, backplate and green flags travel on the same deck."],
  keyway:[-.41,-1.00,"Looking up through the right runner. The pin must slide across the short branch of the L before it can leave along the long slot."],
  rear:[Math.PI,0,"From behind, each group has power, Ethernet and two USB blocks. The ribbed ends are the rear push pads."]
};
let state={...home},mode="stack",yaw,pitch,zoom,anim=0,playing=false,sound=true;
const clips=typeof Audio==="undefined"?[]:scene.sound.map(url=>new Audio(url));
function strike(side){
  const audio=clips[side==="left"?0:1];
  if(!audio||!sound) return;
  audio.currentTime=0;
  audio.play().catch(()=>{notice("Audio is unavailable in this browser. The windows still work.");});
}
function notice(msg,blocked=false){
  $("notice").textContent=msg;
  $("notice").setAttribute("data-level",blocked?"stop":"ok");
}
function offsets(){
  const {left,right,park,forward,pull}=state;
  return {fixed:[0,0,0],nose:[-park,-forward,0],tray:[0,-pull,0],
    left:[-park+(1-left)*scene.throw,-forward,0],
    right:[-park-(1-right)*scene.throw,-forward,0]};
}
// Project bounding corners using the renderer's orthographic camera. This
// keeps the complete one-handed path on screen even on a phone in portrait.
for(const p of scene.parts){
  p.ends=[0,1,2].map(i=>{
    const coords=p.vertices.map(v=>v[i]);
    return [Math.min(...coords),Math.max(...coords)];
  });
}
function paint(){
  const hidden=new Set(),moves=offsets();
  const c=Math.cos(yaw),s=Math.sin(yaw),v=Math.cos(pitch),u=Math.sin(pitch);
  const aspect=canvas.clientWidth/(canvas.clientHeight||1);
  let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
  for(const p of scene.parts){
    const name=p.name,g=p.group;
    if((state.empty&&g==="tray")||
       ((mode==="inside"||mode==="keyway")&&g==="fixed")||
       ((mode==="rear"||mode==="witness")&&g==="fixed"&&name!=="housing")||
       (mode==="keyway"&&g!=="tray"&&g!=="right")){
      hidden.add(name);continue;
    }
    const [x,y,z]=moves[g];
    for(const i of p.ends[0]) for(const j of p.ends[1]) for(const k of p.ends[2]){
      const a=(i+x)*c+(j+y)*s,b=(-(i+x)*s+(j+y)*c)*u+(k+z)*v;
      x0=Math.min(x0,a);x1=Math.max(x1,a);y0=Math.min(y0,b);y1=Math.max(y1,b);
    }
  }
  const a=(x0+x1)*.5,b=(y0+y1)*.5;
  let center=[c*a-s*u*b,s*a+c*u*b,v*b],span=Math.max(x1-x0,(y1-y0)*aspect)*1.13;
  if(mode==="keyway"){
    // Follow the right pin for the first few millimetres, keeping the turn
    // in frame. Once it leaves the slot inspect the runner itself.
    center=state.empty?[86-state.park,18-state.forward,12]:[85,16-state.pull,5];
    span=55*Math.max(1,aspect*.78);
  }
  stage.draw(moves,{yaw,pitch,zoom,center,span,hidden});
}
function view(name){
  mode=name;
  [yaw,pitch,$("caption").textContent]=views[name];
  zoom=1;
  for(const k of Object.keys(views)) $(k).setAttribute("aria-pressed",k===mode);
  paint();
}
function update(){
  const {left,right,pull,forward,park,empty}=state;
  const parked=park===scene.park, moving=forward>0&&!parked;
  $("left").textContent=left===1?"Release L":left===0?"Lock L":"Sliding L";
  $("right").textContent=right===1?"Release R":right===0?"Lock R":"Sliding R";
  const show=bolt=>!forward&&!empty&&bolt*scene.throw>5;
  $("markL").setAttribute("data-on",show(left)?"yes":"no");
  $("markR").setAttribute("data-on",show(right)?"yes":"no");
  $("marks").textContent=Number(show(left))+Number(show(right))+" / 2";
  $("where").textContent=parked?"Aside":moving?"In hand":"In place";
  $("front").textContent=parked?"Replace front":"Remove front";
  $("mm").textContent=empty?"Absent":Math.round(pull)+" mm";
  $("travel").disabled=!parked||empty||Boolean(anim);
  $("travel").value=Math.round(pull);
  $("pull").textContent=empty?"Reset to TWIN":pull&&!park?"Open, seat & refit":pull?"Seat caddy":"Withdraw caddy";
  $("play").textContent=playing?"■  Stop & reset":"▶  Play cycle";
  $("play").setAttribute("aria-pressed",playing);
  paint();
}
function reset(test){
  cancelAnimationFrame(anim);anim=0;playing=false;
  state={...home};
  if(test){
    state.left=state.right=0;
    state.empty=test==="empty";
    state.pull=state.empty?0:scene.short;
  }
  view(test==="empty"?"witness":test==="short"?"keyway":"stack");
  notice(state.empty?"The caddy is missing. Try locking both sides. The windows stay dark.":
    state.pull?"The caddy is 4 mm out. Try Lock R, then seat the caddy and try again.":
    "Start with either catch. Try removing the front while the other one still holds.");
  update();
}
function sequence(steps,done){
  let start=performance.now(),from={...state},index=0;
  function tick(now){
    while(index<steps.length){
      const [duration,target,action]=steps[index];
      const fraction=Math.max(0,Math.min(1,(now-start)/duration));
      for(const key of Object.keys(target))
        state[key]=fraction===1?target[key]:from[key]+(target[key]-from[key])*fraction;
      if(fraction<1){anim=requestAnimationFrame(tick);update();return;}
      if(action) action();
      index++;from={...state};start+=duration;
    }
    anim=0;playing=false;done();update();
  }
  anim=requestAnimationFrame(tick);update();
}
function bolt(side){
  if(anim) return;
  if(state.forward) return notice("Replace the front to use its catches.",true);
  if(state.pull){
    // Briefly approach the measured 0.5 mm hard limit. Never penetrate it.
    notice("The pin meets the slot wall after 0.5 mm. Use Open, seat & refit, then try again.",true);
    return sequence([[125,{[side]:.45/scene.throw}],[160,{[side]:0}]],()=>{});
  }
  const target=1-state[side];
  sequence([[290,{[side]:target},()=>{if(target) strike(side);}]],()=>{
    if(state.empty) notice("The wall catches work without a tray. There is no mint mark to reveal.");
    else if(state.left&&state.right) notice("Both pins are across the slots. Look at Windows to inspect the two tray marks.");
    else if(!state.left&&!state.right) notice("Both catches are free. The front can now come straight off.");
    else notice("One catch still holds the fascia and caddy. Try pulling the front.");
  });
}
$("front").onclick=()=>{
  if(anim) return;
  if(state.left||state.right) return notice("Still held by "+(state.left&&state.right?"both bolts.":state.left?"the left bolt.":"the right bolt."),true);
  if(state.pull!==0&&state.pull!==scene.short) return notice("Seat the caddy before bringing the front back.",true);
  if(mode==="keyway"||mode==="rear"||mode==="witness") view("stack");
  const back=state.park>0;
  sequence(back?[[620,{park:0}],[460,{forward:0}]]:
    [[460,{forward:scene.forward}],[620,{park:scene.park}]],()=>{
    notice(back?"The front is in place. Try each lock.":state.empty?"The bay is empty. Load TWIN to start again.":
           "The ribbed pad is exposed. Drag the slider or use the caddy button.");
  });
};
$("pull").onclick=()=>{
  if(anim) return;
  if(state.empty) return reset();
  if(!state.park&&!state.pull) return notice("The front covers the grip. Remove it first.",true);
  if(!state.park){
    // A hand cannot reach through a closed fascia. Expose the grip first.
    view("inside");
    notice("Move the front clear, push the tray home and bring the front back.");
    return sequence([[460,{forward:scene.forward}],[620,{park:scene.park}],
      [500,{pull:0}],[620,{park:0}],[460,{forward:0}]],()=>{
      view("keyway");notice("Both runners are home. Try Lock R again.");
    });
  }
  const dest=state.pull?0:scene.pull;
  if(mode==="keyway"&&state.park) view("inside");
  sequence([[Math.max(250,Math.abs(dest-state.pull)*5),{pull:dest}]],()=>{
    notice(dest?"Both boards are out. The backplate came through the bay with them.":
      "The runner ends have reached the two stops. "+(state.park?"Replace the front.":"Try locking both sides."));
  });
};
$("travel").max=scene.pull;
$("travel").oninput=()=>{
  if($("travel").disabled) return;
  state.pull=Math.max(0,Math.min(scene.pull,Number($("travel").value)));
  notice(state.pull?"The neighboring cases stay put. Return the caddy to zero to close.":"Both runners are home.");
  update();
};
$("play").onclick=()=>{
  if(playing) return reset();
  reset();playing=true;
  notice("Playing one complete service cycle. You can change views as it runs.");
  const steps=scene.poses.slice(1).map((p,i)=>{
    const o=p.offsets,prev=scene.poses[i],nose=o.nose;
    const target={left:1-(o.left[0]-nose[0])/scene.throw,
      right:1+(o.right[0]-nose[0])/scene.throw,forward:-nose[1]||0,
      park:-nose[0]||0,pull:-o.tray[1]||0};
    return [(p.frame-prev.frame)*1000/scene.fps,target,()=>{
      for(const s of ["left","right"]) if(target[s]===1&&prev.offsets[s][0]!==prev.offsets.nose[0]) strike(s);
      notice(p.label+"  /  "+p.frame+" of "+scene.poses.at(-1).frame+" frames");
    }];
  });
  sequence(steps,()=>notice("The cartridge is home. Try a short caddy or an empty bay."));
};
$("left").onclick=()=>bolt("left");$("right").onclick=()=>bolt("right");
$("short").onclick=()=>reset("short");$("empty").onclick=()=>reset("empty");
$("reset").onclick=()=>reset();
$("sound").onclick=()=>{
  sound=!sound;$("sound").textContent=sound?"Sound on":"Sound off";
  $("sound").setAttribute("aria-pressed",sound);
};
for(const k of Object.keys(views)) $(k).onclick=()=>view(k);
function magnify(f){zoom=Math.min(5,Math.max(.55,zoom*f));paint();}
$("in").onclick=()=>magnify(1.2);$("out").onclick=()=>magnify(1/1.2);
$("fit").onclick=()=>view(mode);
let drag;
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch];};
canvas.onpointermove=e=>{
  if(!drag) return;
  yaw=drag[2]+(e.clientX-drag[0])*.009;
  pitch=Math.max(-1.56,Math.min(1.56,drag[3]+(e.clientY-drag[1])*.009));
  paint();
};
canvas.onlostpointercapture=()=>{drag=null;};
canvas.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.001));};
window.addEventListener("resize",paint);
reset();
