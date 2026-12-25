// Signed-distance sculpting: smooth unions of simple solids → surface-nets mesh → projected onto the true surface → simplified.
import {MeshoptSimplifier as S} from 'meshoptimizer'
await S.ready
const {min,max,abs,sqrt}=Math
export const hypot=(a,b,c=0)=>sqrt(a*a+b*b+c*c)   // Math.hypot is ~50x slower
export const sph=(cx,cy,cz,r)=>(x,y,z)=>hypot(x-cx,y-cy,z-cz)-r
export const ell=(cx,cy,cz,rx,ry,rz)=>(x,y,z)=>{x-=cx;y-=cy;z-=cz;const a=hypot(x/rx,y/ry,z/rz),b=hypot(x/rx/rx,y/ry/ry,z/rz/rz);return b<1e-9?-min(rx,ry,rz):a*(a-1)/b}
export const cap=(a,b,ra,rb=ra)=>(x,y,z)=>{const px=x-a[0],py=y-a[1],pz=z-a[2],bx=b[0]-a[0],by=b[1]-a[1],bz=b[2]-a[2];const h=max(0,min(1,(px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz)));return hypot(px-bx*h,py-by*h,pz-bz*h)-(ra+(rb-ra)*h)}
export const box=(cx,cy,cz,hx,hy,hz,r)=>(x,y,z)=>{const qx=abs(x-cx)-hx+r,qy=abs(y-cy)-hy+r,qz=abs(z-cz)-hz+r;return hypot(max(qx,0),max(qy,0),max(qz,0))+min(max(qx,qy,qz),0)-r}
export const cyl=(cx,cy,cz,rad,hy,r=0)=>(x,y,z)=>{const dx=hypot(x-cx,z-cz)-rad+r,dy=abs(y-cy)-hy+r;return min(max(dx,dy),0)+hypot(max(dx,0),max(dy,0))-r}
export const torus=(cx,cy,cz,R,r,sy=1,sz=1)=>(x,y,z)=>{const q=hypot(x-cx,(z-cz)*sz)-R;return hypot(q,(y-cy)*sy)-r}
export const smin=(k,...f)=>(x,y,z)=>{let d=f[0](x,y,z);for(let i=1;i<f.length;i++){const b=f[i](x,y,z),h=max(k-abs(d-b),0)/k;d=min(d,b)-h*h*k*.25}return d}
export const uni=(...f)=>(x,y,z)=>{let d=1e9;for(const g of f)d=min(d,g(x,y,z));return d}
export const sub=(a,b,k=.001)=>(x,y,z)=>{const d=a(x,y,z),e=-b(x,y,z),h=max(k-abs(d-e),0)/k;return max(d,e)+h*h*k*.25}
export const inter=(a,b,k=.001)=>sub(a,(x,y,z)=>-b(x,y,z),k)
export const plane=(nx,ny,nz,d)=>(x,y,z)=>x*nx+y*ny+z*nz-d
export const grow=(a,r)=>(x,y,z)=>a(x,y,z)-r
export const rot=(f,o,axis,ang)=>{const c=Math.cos(ang),s=Math.sin(ang);return(x,y,z)=>{let a=x-o[0],b=y-o[1],d=z-o[2];if(axis==='x')[b,d]=[b*c+d*s,-b*s+d*c];else if(axis==='y')[a,d]=[a*c-d*s,a*s+d*c];else [a,b]=[a*c+b*s,-a*s+b*c];return f(a+o[0],b+o[1],d+o[2])}}
export const flipX=f=>(x,y,z)=>f(-x,y,z)
// Mesh f inside bounds [x0,y0,z0,x1,y1,z1] at voxel size h; err = allowed deviation (m) when simplifying
export function mesh(f,[x0,y0,z0,x1,y1,z1],h,err=.0007,ratio=0,attr=null){
  const nx=Math.ceil((x1-x0)/h)+1,ny=Math.ceil((y1-y0)/h)+1,nz=Math.ceil((z1-z0)/h)+1,N=nx*ny*nz,v=new Float32Array(N).fill(9)
  const at=(i,j,k)=>i+nx*(j+ny*k),B=6,rad=h*B*.9
  for(let k=0;k<nz;k+=B)for(let j=0;j<ny;j+=B)for(let i=0;i<nx;i+=B){
    const d=f(x0+(i+B/2)*h,y0+(j+B/2)*h,z0+(k+B/2)*h)
    const far=abs(d)>rad*1.9+h*2
    for(let c=k;c<min(nz,k+B);c++)for(let b=j;b<min(ny,j+B);b++)for(let a=i;a<min(nx,i+B);a++)v[at(a,b,c)]=far?d:f(x0+a*h,y0+b*h,z0+c*h)
  }
  const id=new Int32Array(N).fill(-1),P=[],Q=[]
  const E=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]]
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
    const c=[];let m=0;for(let q=0;q<8;q++){const w=v[at(i+(q&1),j+(q>>1&1),k+(q>>2))];c.push(w);if(w<0)m|=1<<q}
    if(!m||m===255)continue
    let sx=0,sy=0,sz=0,n=0
    for(const [a,b] of E){const A=c[a],C=c[b];if((A<0)===(C<0))continue;const t=A/(A-C);sx+=(a&1)+t*((b&1)-(a&1));sy+=(a>>1&1)+t*((b>>1&1)-(a>>1&1));sz+=(a>>2)+t*((b>>2)-(a>>2));n++}
    id[at(i,j,k)]=P.length/3;P.push(x0+(i+sx/n)*h,y0+(j+sy/n)*h,z0+(k+sz/n)*h)
  }
  const quad=(a,b,c,d,fl)=>{if(a<0||b<0||c<0||d<0)return;fl?Q.push(a,b,c,a,c,d):Q.push(a,c,b,a,d,c)}
  for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){
    const s=v[at(i,j,k)]<0
    if(s!==v[at(i+1,j,k)]<0)quad(id[at(i,j-1,k-1)],id[at(i,j,k-1)],id[at(i,j,k)],id[at(i,j-1,k)],s)
    if(s!==v[at(i,j+1,k)]<0)quad(id[at(i-1,j,k-1)],id[at(i-1,j,k)],id[at(i,j,k)],id[at(i,j,k-1)],s)
    if(s!==v[at(i,j,k+1)]<0)quad(id[at(i-1,j-1,k)],id[at(i,j-1,k)],id[at(i,j,k)],id[at(i-1,j,k)],s)
  }
  let pos=new Float32Array(P);const e=h*.3
  const grad=(x,y,z)=>{const gx=f(x+e,y,z)-f(x-e,y,z),gy=f(x,y+e,z)-f(x,y-e,z),gz=f(x,y,z+e)-f(x,y,z-e),l=hypot(gx,gy,gz)||1;return[gx/l,gy/l,gz/l]}
  for(let i=0;i<pos.length;i+=3)for(let r=0;r<3;r++){const x=pos[i],y=pos[i+1],z=pos[i+2],d=max(-h,min(h,f(x,y,z))),g=grad(x,y,z);pos[i]-=g[0]*d*.8;pos[i+1]-=g[1]*d*.8;pos[i+2]-=g[2]*d*.8}
  let idx=new Uint32Array(Q)
  // absolute error: meshopt takes it relative to the mesh extent
  const scale=S.getScale(pos,3)
  // attr = painted fields: keep enough vertices for the painted edges too
  if(attr){const at=new Float32Array(pos.length/3*2);for(let i=0;i<pos.length/3;i++){const q=attr(pos[i*3],pos[i*3+1],pos[i*3+2]);at[i*2]=q[0];at[i*2+1]=q[1]}[idx]=S.simplifyWithAttributes(idx,pos,3,at,2,[.35,.35],null,0,err/scale,[])}
  else [idx]=S.simplify(idx,pos,3,Math.floor(idx.length*ratio/3)*3,err/scale,[])
  const [map,n]=S.compactMesh(idx),out=new Float32Array(n*3),nor=new Float32Array(n*3)
  for(let i=0;i<map.length;i++){const j=map[i];if(j===0xffffffff)continue;out.set(pos.subarray(i*3,i*3+3),j*3)}
  for(let i=0;i<n;i++)nor.set(grad(out[i*3],out[i*3+1],out[i*3+2]),i*3)
  return{pos:out,nor,idx,n}
}
export const ss=(a,b,x)=>{x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)}
// parts → one binary: JSON header + quantized arrays (src/animals.ts reads it)
export function pack(model){
  const chunks=[];let off=0;const put=(a)=>{const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength);const pad=(4-b.length%4)%4;chunks.push(b,Buffer.alloc(pad));const o=off;off+=b.length+pad;return o}
  const head={};
  for(const [who,m] of Object.entries(model)){
    head[who]={...m,parts:m.parts.map(p=>{
      const n=p.pos.length/3;let r=0;for(const q of p.pos)r=max(r,abs(q))
      const pos=new Int16Array(n*4),nor=new Int8Array(n*4),f=new Int16Array(n*2)
      for(let i=0;i<n;i++){for(let c=0;c<3;c++){pos[i*4+c]=Math.round(p.pos[i*3+c]/r*32767);nor[i*4+c]=Math.round(p.nor[i*3+c]*127)}
        pos[i*4+3]=Math.round((p.w?.[i*2]??0)*32767);nor[i*4+3]=Math.round((p.w?.[i*2+1]??0)*127)
        for(let c=0;c<2;c++)f[i*2+c]=Math.round(max(-1,min(1,(p.f?.[i*2+c]??-1)))*32767)}
      const ix=n>65535?new Uint32Array(p.idx):new Uint16Array(p.idx)
      const o={...p.meta,name:p.name,n,r,pos:put(pos),nor:put(nor),f:put(f),a:put(new Uint8Array(p.a)),b:put(new Uint8Array(p.b)),c:put(new Uint8Array(p.c)),idx:put(ix),ni:ix.length,i32:n>65535}
      if(p.uv){const u=new Uint16Array(n*2);for(let i=0;i<n*2;i++)u[i]=Math.round(max(0,min(1,p.uv[i]))*65535);o.uv=put(u)}
      return o})}
  }
  let j=Buffer.from(JSON.stringify(head));j=Buffer.concat([j,Buffer.alloc((4-j.length%4)%4,32)])
  const h=Buffer.alloc(4);h.writeUInt32LE(j.length);return Buffer.concat([h,j,...chunks])
}
