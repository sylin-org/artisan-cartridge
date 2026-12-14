// Orthographic inspection of the exported solids. Positions and translations
// are in millimetres. The caller controls framing, visibility and motion.
function createStage(canvas, parts) {
  const zero = [0,0,0];
  const solids = parts.map(part => ({
    ...part, rgb: part.color.slice(1).match(/../g).map(x => parseInt(x,16))
  }));
  let gl;
  try { gl = canvas.getContext('webgl',{alpha:true,antialias:true,depth:true}); }
  catch (_) { /* Some offline viewers provide only a 2D context. */ }
  let paint = gl && gl.createShader ? gpu() : software();
  let last;
  if(gl && gl.createShader && canvas.addEventListener){
    canvas.addEventListener('webglcontextlost', e => e.preventDefault());
    canvas.addEventListener('webglcontextrestored', () => {
      paint = gpu();
      if(last) draw(...last);
    });
  }

  function draw(offsets, view){
    last = [offsets,view];
    const width=canvas.clientWidth, height=canvas.clientHeight;
    if(!width || !height) return;
    const limit = gl && gl.createShader ? 2600 : 1300;
    const ratio = Math.min(limit/Math.max(width,height),
      Math.max(1.5, Math.min(2, globalThis.devicePixelRatio || 1)));
    const w=Math.max(1,Math.round(width*ratio)), h=Math.max(1,Math.round(height*ratio));
    if(canvas.width!==w) canvas.width=w;
    if(canvas.height!==h) canvas.height=h;
    const {yaw,pitch,center=zero,span,zoom=1,hidden}=view;
    const c=Math.cos(yaw),s=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
    // Column-major world to camera matrix. Positive depth points at the eye.
    const basis=[c,-s*sp,s*cp, s,c*sp,-c*cp, 0,cp,sp];
    const scale=w*zoom/span;
    paint(w,h,scale,basis,visit=>{
      for(const p of solids){
        if(hidden && hidden.has(p.name)) continue;
        const a=offsets[p.group] || zero;
        visit(p,a[0]-center[0],a[1]-center[1],a[2]-center[2]);
      }
    });
  }

  function gpu(){
    const program=gl.createProgram();
    function shader(type,code){
      const sh=gl.createShader(type);
      gl.shaderSource(sh,code);
      gl.compileShader(sh);
      if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh));
      gl.attachShader(program,sh);
      gl.deleteShader(sh);
    }
    shader(gl.VERTEX_SHADER,`
      attribute vec3 position,normal;
      uniform vec3 shift;
      uniform mat3 basis;
      uniform vec2 scale;
      varying mediump vec3 facing;
      void main(){
        vec3 p=basis*(position+shift);
        gl_Position=vec4(p.xy*scale,-p.z/2048.,1.);
        facing=basis*normal;
      }`);
    shader(gl.FRAGMENT_SHADER,`
      precision mediump float;
      varying mediump vec3 facing;
      uniform vec3 color;
      void main(){
        vec3 n=normalize(facing);
        if(n.z<0.) n=-n;
        float key=max(0.,dot(n,vec3(-.46,.68,.57)));
        float fill=max(0.,dot(n,vec3(.83,.24,.50)));
        float sheen=pow(max(0.,dot(n,vec3(-.26,.38,.887))),22.);
        float edge=pow(max(0.,1.-n.z),4.);
        vec3 lit=color*(.56+.10*n.y+.54*key+.11*fill);
        lit+=.13*sheen*vec3(1.,.955,.89)+.075*edge;
        gl_FragColor=vec4(lit,1.);
      }`);
    gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    const pos=gl.getAttribLocation(program,'position'),normal=gl.getAttribLocation(program,'normal');
    const uniform=name=>gl.getUniformLocation(program,name);
    const basis=uniform('basis'),scale=uniform('scale'),shift=uniform('shift'),color=uniform('color');
    gl.enableVertexAttribArray(pos);
    gl.enableVertexAttribArray(normal);
    gl.enable(gl.DEPTH_TEST);
    gl.clearColor(0,0,0,0);
    for(const p of solids){
      // One normal per facet preserves the machined edges and tiny steps.
      const data=new Float32Array(p.faces.length*18);
      let k=0;
      for(const f of p.faces){
        const a=p.vertices[f[0]], b=p.vertices[f[1]], c=p.vertices[f[2]];
        const u=b[0]-a[0],v=b[1]-a[1],w=b[2]-a[2];
        const x=c[0]-a[0],y=c[1]-a[1],z=c[2]-a[2];
        const nx=v*z-w*y,ny=w*x-u*z,nz=u*y-v*x;
        const r=1/(Math.hypot(nx,ny,nz)||1);
        for(const vertex of [a,b,c]){
          data.set(vertex,k);
          data[k+3]=nx*r; data[k+4]=ny*r; data[k+5]=nz*r;
          k+=6;
        }
      }
      p.buffer=gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER,p.buffer);
      gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
    }
    return (w,h,k,m,each)=>{
      gl.viewport(0,0,w,h);
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      gl.uniformMatrix3fv(basis,false,m);
      gl.uniform2f(scale,2*k/w,2*k/h);
      each((p,x,y,z)=>{
        gl.bindBuffer(gl.ARRAY_BUFFER,p.buffer);
        gl.vertexAttribPointer(pos,3,gl.FLOAT,false,24,0);
        gl.vertexAttribPointer(normal,3,gl.FLOAT,false,24,12);
        gl.uniform3f(shift,x,y,z);
        gl.uniform3f(color,p.rgb[0]/255,p.rgb[1]/255,p.rgb[2]/255);
        gl.drawArrays(gl.TRIANGLES,0,p.faces.length*3);
      });
    };
  }

  // CPU z-buffer for browsers with hardware acceleration disabled. Reuse
  // allocations during animation and use the same projection and light rig.
  function software(){
    const ctx=canvas.getContext('2d');
    let pixels,zbuf;
    for(const p of solids) p.points=new Float64Array(3*p.vertices.length);
    return (w,h,scale,m,each)=>{
      if(!pixels || pixels.width!==w || pixels.height!==h){
        pixels=ctx.createImageData(w,h);
        zbuf=new Float32Array(w*h);
      }
      const dst=pixels.data;
      dst.fill(0); zbuf.fill(-Infinity);
      each((p,tx,ty,tz)=>{
        const t=p.points;
        let n=0;
        for(const v of p.vertices){
          const x=v[0]+tx,y=v[1]+ty,z=v[2]+tz;
          t[n++]=w*.5+(x*m[0]+y*m[3])*scale;
          t[n++]=h*.5-(x*m[1]+y*m[4]+z*m[7])*scale;
          t[n++]=(x*m[2]+y*m[5]+z*m[8])*scale;
        }
        for(const f of p.faces){
          const a=3*f[0],b=3*f[1],c=3*f[2],x=t[a],y=t[a+1],z=t[a+2];
          const u=t[b]-x,v=t[b+1]-y,q=t[b+2]-z;
          const i=t[c]-x,j=t[c+1]-y,k=t[c+2]-z,area=u*j-v*i;
          if(Math.abs(area)<1e-8) continue;
          const l=Math.max(0,Math.ceil(Math.min(x,t[b],t[c])-.5));
          const r=Math.min(w-1,Math.floor(Math.max(x,t[b],t[c])-.5));
          const top=Math.max(0,Math.ceil(Math.min(y,t[b+1],t[c+1])-.5));
          const bot=Math.min(h-1,Math.floor(Math.max(y,t[b+1],t[c+1])-.5));
          if(l>r || top>bot) continue;
          const ax=(v*k-q*j)/area,ay=(u*k-q*i)/area,inv=1/Math.hypot(ax,ay,1);
          const nx=ax*inv,ny=ay*inv,nz=inv;
          const key=Math.max(0,-.46*nx+.68*ny+.57*nz);
          const fill=Math.max(0,.83*nx+.24*ny+.50*nz);
          const light=.56+.10*ny+.54*key+.11*fill;
          const sheen=33.15*Math.pow(Math.max(0,-.26*nx+.38*ny+.887*nz),22);
          const edge=19.125*Math.pow(1-nz,4);
          const red=light*p.rgb[0]+sheen+edge,green=light*p.rgb[1]+.955*sheen+edge;
          const blue=light*p.rgb[2]+.89*sheen+edge;
          // Scan the actual span. Vent slots generate long, narrow triangles
          // whose bounding rectangles overlap most of the roof.
          const uv=u/v, ij=i/j, bc=(i-u)/(j-v);
          for(let row=top;row<=bot;row++){
            const dy=row+.5-y;
            let lo=Infinity,hi=-Infinity;
            if(v && dy*(dy-v)<=0) lo=hi=dy*uv;
            if(j && dy*(dy-j)<=0){
              const d=dy*ij;lo=Math.min(lo,d);hi=Math.max(hi,d);
            }
            if(j!==v && (dy-v)*(dy-j)<=0){
              const d=u+(dy-v)*bc;lo=Math.min(lo,d);hi=Math.max(hi,d);
            }
            const first=Math.max(l,Math.ceil(x+lo-.5000001));
            const end=Math.min(r,Math.floor(x+hi-.4999999));
            let d=z+dy*ay-(first+.5-x)*ax;
            for(let col=first;col<=end;col++,d-=ax){
              const pos=row*w+col;
              if(d<=zbuf[pos]) continue;
              zbuf[pos]=d;
              const idx=pos*4;
              dst[idx]=red; dst[idx+1]=green; dst[idx+2]=blue; dst[idx+3]=255;
            }
          }
        }
      });
      ctx.putImageData(pixels,0,0);
    };
  }
  return {draw};
}
