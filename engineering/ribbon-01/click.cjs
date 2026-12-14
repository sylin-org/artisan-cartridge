// node click.cjs RUN_DIR/Ribbon.html RUN_DIR/Click.mp4
// The camera uses the shipped viewer meshes. The lower drawing follows
// the prescribed tip lift at the lower shoe's centre, in mm (Y right, X up).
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
const canvas={clientWidth:640,clientHeight:228,getContext:id=>id==="2d"?ctx:null};
globalThis.devicePixelRatio=2;
const {scene,sample,stage}=vm.compileFunction(program+"\nreturn {scene,sample,stage};",
    ["document"])({getElementById:()=>canvas});
const cam={yaw:1.49,pitch:.06,center:[110,41,-3.7],span:83};
const cue=path.join(folder,"strike.wav");
const ease=(i,a,b)=>{
  const u=Math.max(0,Math.min(1,(i-a)/(b-a)));
  return u*u*(3-2*u);
};
const strike=90;
const sequence=Array.from({length:120},(_,i)=>{
  // Slow the final millimetres so the small deflection is visible.
  const back=17-12.55*ease(i,9,47)-3.60*ease(i,47,78)-.85*ease(i,78,strike);
  const o=sample(208-Math.max(0,back)*45/202);
  assert(Math.abs(o.rail[1]-back)<1e-6);
  return o;
});
assert.equal(sequence[strike].rail[1],0);

// Supersample the cutaway independently of the 3D renderer. No system
// fonts are shipped. A scalable Pillow fallback works without Windows.
const section=String.raw`
from PIL import Image, ImageDraw, ImageFont
import sys, json
S=2
def font(name,size):
    try: return ImageFont.truetype(name,size*S)
    except OSError: return ImageFont.load_default(size=size*S)
label=font("arialbd.ttf",20)
value=font("consolab.ttf",39)
state=font("consolab.ttf",23)
paper,red,ivory="#111b23","#eb462e","#fff1cf"
for b in json.load(sys.stdin):
    lift=max(0,min(.70,b-.15,4.45-b))
    img=Image.new("RGB",(1280*S,264*S),paper)
    d=ImageDraw.Draw(img)
    def p(y,x):
        return (round((258+22*(y-193))*S),round((58+22*(110-x))*S))
    def slide(y,x):
        return p(y+b,x)
    def beam(y,x):
        u=max(0,min(1,(y-200)/15.2))
        return slide(y,x+lift*u*u*(3-2*u))
    def line(a,b,c,w=1):
        d.line((a,b),fill=c,width=w*S)
    # The casing and its shallow pocket stay still.
    wall=[p(192,104.7),p(215.4,104.7),p(215.4,103.8),p(217.6,103.8),
          p(217.6,104.7),p(220,104.7),p(220,100),p(192,100)]
    d.polygon(wall,fill="#3c4c57")
    d.line(wall[:7],fill="#8899a1",width=S)
    d.line(wall[1:5],fill=ivory,width=2*S)
    # Continuous web, finger grooves and the full-depth lead into the leaf.
    web=[p(192,110)]
    for i in range(6):
        y=205+i*2.2
        web += [slide(y,110),slide(y,109.5),slide(y+1,109.5),slide(y+1,110)]
    web += [slide(220,110),slide(220,108.25),slide(200,108.25),
            slide(200,105.05),p(192,105.05)]
    d.polygon(web,fill=red)
    ys=[200+i*15.2/48 for i in range(49)]
    arm=[beam(y,106.65) for y in ys]+[beam(218.5,106.65),beam(218.5,105.05)]
    bump=[beam(y,x) for y,x in [(217.8,105.05),(216.75,104),(216.25,104),(215.2,105.05)]]
    d.polygon(arm+bump+[beam(y,105.05) for y in ys[::-1]],fill=red)
    d.line(bump,fill=ivory,width=2*S)
    # A stationary sight mark points to the pocket.
    d.polygon([p(216.5,102.9),p(215.95,102.3),p(217.05,102.3)],fill=ivory)
    d.rectangle([0,0,252*S,264*S],fill=paper)
    line((252*S,25*S),(252*S,239*S),"#46565e")
    line((0,0),(1280*S,0),"#65717a")
    def text(x,y,s,f,c):
        d.text((x*S,y*S),s,font=f,fill=c,anchor="lm")
    text(28,48,"REAR DETENT",label,ivory)
    text(27,113,format(b,"5.2f")+" mm",value,"#ffffff")
    text(28,151,"TO STOP",label,"#a0b2bb")
    word="SEATED" if b<1e-6 else "FLEXING" if lift>1e-6 else "SLIDING"
    d.rectangle((29*S,206*S,40*S,217*S),fill=ivory if b<1e-6 else red)
    text(52,212,word,state,ivory)
    out=img.resize((1280,264),Image.Resampling.LANCZOS).convert("RGBA")
    sys.stdout.buffer.write(out.tobytes())
`;

async function film(){
  const python=path.resolve(__dirname,"../../.venv",process.platform==="win32"?"Scripts/python.exe":"bin/python");
  const bytes=1280*264*4;
  const strip=spawnSync(fs.existsSync(python)?python:"python",["-B","-c",section],{
    input:JSON.stringify(sequence.map(o=>o.rail[1])),maxBuffer:bytes*(sequence.length+1)});
  if(strip.error) throw strip.error;
  assert.equal(strip.status,0,strip.stderr.toString());
  assert.equal(strip.stdout.length,bytes*sequence.length);
  fs.writeFileSync(cue,Buffer.from(scene.sound[1].split(",")[1],"base64"));
  const proc=spawn("ffmpeg",["-v","error","-y","-f","rawvideo","-pixel_format","rgba",
    "-video_size","1280x720","-framerate","30","-i","pipe:0","-i",cue,
    "-af","adelay="+(strike*1600-432)+"S:all=1,apad=whole_len=192000","-vf","format=yuv420p",
    "-c:v","libx264","-crf","14","-threads","4","-c:a","aac","-b:a","128k",
    "-movflags","+faststart",output],{stdio:["pipe","ignore","inherit"]});
  const done=once(proc,"close");
  try { for(let i=0;i<sequence.length;i++){
    stage.draw(sequence[i],cam);
    assert.equal(pixels.length,1280*456*4);
    for(const b of [Buffer.from(pixels),strip.stdout.subarray(i*bytes,(i+1)*bytes)]){
      if(!proc.stdin.write(b)) await once(proc.stdin,"drain");
    }
  }} finally { proc.stdin.end(); }
  assert.equal((await done)[0],0);
  const v=spawnSync("ffmpeg",["-xerror","-v","error","-i",output,"-f","null","-"]);
  assert.equal(v.status,0);
  const p=spawnSync("ffprobe",["-v","error","-show_streams","-of","json",output]);
  const [video,audio]=JSON.parse(p.stdout).streams;
  assert.equal(+video.nb_frames,120);
  assert.equal(audio.codec_name,"aac");
  assert.equal(audio.channels,2);
  for(const s of [video,audio]) assert(Math.abs(+s.duration-4)<.002);
  console.log("PASS 120 frames, synchronized section, home at frame index 90, stereo cue, full decode");
}
film().catch(e=>{ console.error(e);process.exitCode=1; });
