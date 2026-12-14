// The viewer's CPU renderer, with two camera angles and a warm paper backdrop.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {once} = require('node:events');
const {poses,parts} = JSON.parse(fs.readFileSync(0,'utf8'));
const engine = fs.readFileSync(path.join(__dirname,'engine.js'),'utf8');
const createStage = vm.runInThisContext(engine+'\ncreateStage');
const w = 1280, h = 800, aspect = w/h;
globalThis.devicePixelRatio = 2;
let pixels;
const context = {
  createImageData(width,height){
    if(width!==w || height!==h) throw Error('Canvas scaling changed');
    return {width,height,data:new Uint8ClampedArray(4*w*h)};
  },
  putImageData(image){ pixels=image.data; }
};
const stage = createStage({
  clientWidth:w/2, clientHeight:h/2,
  getContext:type=>type==='2d' ? context : null
},parts);

const lerp = (a,b,t)=>a+(b-a)*t;
const deg = Math.PI/180;
const first = poses[0].frame, last = poses.at(-1).frame;
const timing = Object.fromEntries(poses.map(p=>[p.label,p.frame]));
const start = timing['Both clear'], end = timing['Front seated'];
const groupBounds = {};
for(const {group,vertices} of parts){
  const b = groupBounds[group] ??= [Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity];
  for(const v of vertices) for(let i=0;i<3;i++){
    b[i]=Math.min(b[i],v[i]);
    b[i+3]=Math.max(b[i+3],v[i]);
  }
}

// Evaluate the same piecewise linear translations as the Blender timeline.
// Only the lens and the point of interest are smoothed below.
function exposure(frame){
  const b = poses.findIndex(p=>p.frame>=frame);
  const left = poses[Math.max(0,b-1)], right = poses[b];
  const t = b ? (frame-left.frame)/(right.frame-left.frame) : 0;
  const offsets = {};
  for(const [k,v] of Object.entries(left.offsets))
    offsets[k]=v.map((x,i)=>lerp(x,right.offsets[k][i],t));
  const front = frame<=start || frame>=end;
  const progress = Math.max(0,Math.min(1,(frame-start)/(timing['Fully withdrawn']-start),
                                    (end-frame)/(end-timing.Bench)));
  const tilt = progress*progress*(3-2*progress);
  const yaw = front ? 0 : (29-6*tilt)*deg;
  const pitch = front ? 2*deg : (19+18*tilt)*deg;
  const c=Math.cos(yaw),s=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
  let x0=Infinity,y0=Infinity,x1=-Infinity,y1=-Infinity;
  for(const {group,vertices} of parts){
    const [dx,dy,dz]=offsets[group];
    for(const v of vertices){
      const x=v[0]+dx, y=v[1]+dy, z=v[2]+dz;
      const a=x*c+y*s, b=(y*c-x*s)*sp+z*cp;
      x0=Math.min(x0,a); x1=Math.max(x1,a);
      y0=Math.min(y0,b); y1=Math.max(y1,b);
    }
  }
  return {offsets,front,yaw,pitch,c,s,cp,sp,
          x0,x1,y0,y1,x:(x0+x1)/2, y:(y0+y1)/2,
          width:Math.max(x1-x0,aspect*(y1-y0))};
}

const shots = Array.from({length:last-first+1},(_,i)=>exposure(first+i));
function camera(i){
  const p=shots[i];
  let x=0,y=0,span=0,weights=0;
  for(let j=-15;j<=15;j++){
    const q=shots[i+j];
    if(!q || q.front!==p.front) continue;
    const k=Math.exp(-j*j/68);
    x+=k*q.x; y+=k*q.y; span+=k*q.width; weights+=k;
  }
  x/=weights; y/=weights; span*=1.15/weights;
  y-=.009*span;
  // Keep an explicit clear margin even at the fastest corner in the path.
  const distance=Math.max(x-p.x0,p.x1-x,aspect*(y-p.y0),aspect*(p.y1-y));
  span=Math.max(span,2.16*distance);
  const center=[x*p.c-y*p.sp*p.s,x*p.s+y*p.sp*p.c,y*p.cp];
  return {yaw:p.yaw,pitch:p.pitch,center,span,x,y};
}

// Project a soft contact shadow from each moving group's actual footprint.
// This is a background treatment only. Never touch an opaque mesh pixel.
function paper(p,lens){
  const scale=lens.span/w;
  const floor=groupBounds.fixed[2];
  const forms=['fixed','tray','nose'].map(group=>{
    const [x,y,z,a,b]=groupBounds[group];
    const [dx,dy]=p.offsets[group];
    return {u:(x+a)/2+dx, v:(y+b)/2+dy, rx:(a-x)/2, ry:(b-y)/2,
            radius:group==='fixed' ? 10 : 13+(z-floor)*.24,
            dark:group==='fixed' ? .30 : .19};
  });
  for(let row=0;row<h;row++){
    const t=row/h, tone=248-11*t;
    const b=(lens.y+(h/2-row-.5)*scale-floor*p.cp)/p.sp;
    for(let col=0;col<w;col++){
      const i=4*(row*w+col);
      if(pixels[i+3]) continue;
      const a=lens.x+(col+.5-w/2)*scale;
      const x=a*p.c-b*p.s, y=a*p.s+b*p.c;
      let shade=0;
      if(p.front){
        const u=Math.max(0,Math.abs(x)-87)/14, v=(b+32)*p.sp/2.8;
        shade=.23*Math.exp(-.5*(u*u+v*v));
      }else for(const f of forms){
        const dx=Math.max(0,Math.abs(x-f.u)-f.rx+f.radius*.3);
        const dy=Math.max(0,Math.abs(y-f.v)-f.ry+f.radius*.3);
        const r=(dx*dx+dy*dy)/(f.radius*f.radius);
        if(r<14) shade=Math.max(shade,f.dark*Math.exp(-.5*r));
      }
      const value=tone*(1-shade);
      pixels[i]=value; pixels[i+1]=value-3; pixels[i+2]=value-9; pixels[i+3]=255;
    }
  }
}

async function render(){
  for(let i=0;i<shots.length;i++){
    const lens=camera(i), shot=shots[i];
    stage.draw(shot.offsets,lens);
    paper(shot,lens);
    // Copy the reused canvas buffer before asynchronous output.
    if(!process.stdout.write(Buffer.from(pixels))) await once(process.stdout,'drain');
  }
}
render().catch(err=>{console.error(err);process.exitCode=1;});
