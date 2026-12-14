// node click.cjs RUN_DIR/Line.html RUN_DIR/Click.mp4
// Re-time the last 17 mm of the tested path. Camera and lighting use the
// viewer itself and the only audio is the synthetic right-hand strike.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const {spawnSync,spawn}=require("node:child_process");
const {once}=require("node:events");
const path=require("node:path");
const script=fs.readFileSync(process.argv[2],"utf8").match(/<script>([\s\S]*?)<\/script>/)[1];
const output=process.argv[3], folder=path.dirname(output);
const program=script.slice(0,script.indexOf("function draw(){"));
let pixels;
const ctx={
  createImageData(width,height){return {width,height,data:new Uint8ClampedArray(width*height*4)};},
  putImageData(image){pixels=image.data;}
};
const canvas={clientWidth:640,clientHeight:360,getContext:id=>id==="2d"?ctx:null};
globalThis.devicePixelRatio=2;
const {scene,sample,stage}=vm.compileFunction(program+"\nreturn {scene,sample,stage};",
    ["document"])({getElementById:()=>canvas});
const cam={yaw:1.38,pitch:.105,center:[110,48,0],span:108};
const cue=path.join(folder,"strike.wav");
const easing=(i,a,b)=>{
  const u=Math.max(0,Math.min(1,(i-a)/(b-a)));
  return u*u*(3-2*u);
};
async function film(){
  stage.draw(sample(220),cam);
  assert.equal(pixels.length,1280*720*4);
  fs.writeFileSync(cue,Buffer.from(scene.sound[1].split(",")[1],"base64"));
  const proc=spawn("ffmpeg",["-v","error","-y","-f","rawvideo","-pixel_format","rgba",
    "-video_size","1280x720","-framerate","30","-i","pipe:0","-i",cue,
    "-af","adelay=143568S:all=1,apad=whole_len=192000","-vf","format=yuv420p",
    "-c:v","libx264","-crf","14","-threads","4","-c:a","aac","-b:a","128k",
    "-movflags","+faststart",output],{stdio:["pipe","ignore","inherit"]});
  const done=once(proc,"close");
  try { for(let i=0;i<120;i++){
    const remaining=17-12*easing(i,12,35)-5*easing(i,50,72);
    const frame=i<=84 ? 208-remaining*45/202 : 208+12*easing(i,84,90);
    const o=sample(frame);
    if(i===35) assert(Math.abs(o.rail[1]-5)<1e-6);
    if(i===72) assert(o.rail[1]===0&&o.tooth[2]===-2);
    if(i===90) assert(o.rail[1]===0&&o.tooth[2]===0);
    stage.draw(o,cam);
    assert.equal(pixels.length,1280*720*4);
    if(!proc.stdin.write(Buffer.from(pixels))) await once(proc.stdin,"drain");
  }} finally { proc.stdin.end(); }
  assert.equal((await done)[0],0);
  const v=spawnSync("ffmpeg",["-xerror","-v","error","-i",output,"-f","null","-"]);
  assert.equal(v.status,0);
  const p=spawnSync("ffprobe",["-v","error","-show_streams","-of","json",output]);
  const [video,audio]=JSON.parse(p.stdout).streams;
  assert.equal(+video.nb_frames,120);
  assert.equal(audio.codec_name,"aac");
  for(const s of [video,audio]) assert(Math.abs(+s.duration-4)<.002);
  console.log("PASS 120 frames, aligned at frame index 72, latch at 90, stereo cue, full decode");
}
film().catch(e=>{ console.error(e);process.exitCode=1; });
