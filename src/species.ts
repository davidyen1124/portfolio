// Draws any number of drawn animals of one kind in two calls (colour, ink) and one for the shadow. Every animal is one row of a small float
// picture: its bones, the bezier points of its noodles, its eyes and its mouth. src/actor.ts writes the rows.
import * as THREE from 'three'
import { HEAD, L, LIGHT, WOB, rgb } from './paint'
import { url } from './util'

export interface Def {
  bonesUsed: number[]; pal: string[][]; n: number; r: number; i32: boolean; ni: number; pos: number; nor: number; ak: number; f: number; idx: number
  at: Record<string, number[]>; eyes: number[][]; brows: number[]; arm: number[]; leg: number[]; reach: number; tail?: number[]; tailLen?: number; neck?: number[][]; height: number; mouthAt: number[]; ink: string; lid: string; asp?: number; holdY: number
}
export let DEFS: Record<string, Def>
let raw: ArrayBuffer, base = 0
/** Where a row keeps what. */
export const B = { body: 0, head: 1, eyeL: 2, eyeR: 3, handL: 4, handR: 5, footL: 6, footR: 7, earL: 8, earR: 9, jaw: 10, tail: 11, browL: 12, browR: 13, pack: 14, held: 15, top: 16, acc: 17 } as const
export const N = { armL: 0, armR: 1, legL: 2, legR: 3, back: 4, neck: 5 } as const
const BONES = 18, NOODLES = 6, NO = BONES * 3, EY = NO + NOODLES * 4, MO = EY + 4, FL = MO + 1, TI = MO + 2, JI = MO + 3
export const W = JI + 1
export async function loadCast() {
  raw = await (await fetch(url('m/cast.bin'))).arrayBuffer(); const hl = new DataView(raw).getUint32(0, true); base = 4 + hl
  DEFS = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 4, hl))).species
}

const PLACE = /* glsl */ `
uniform sampler2D tPose; uniform float uR; uniform mat4 viewMatrix,projectionMatrix; uniform vec3 cameraPosition;
in vec4 position,normal,ak; in vec2 af; in vec4 ai; in vec2 aj;
vec4 tx(int c){ return texelFetch(tPose,ivec2(c,int(ai.x+.5)),0); }
void place(out vec3 p,out vec3 n){ int k=int(ak.x+.5),b=int(ak.y+.5); vec3 q=position.xyz*uR,m=normalize(normal.xyz);
  if(k==1){ int c=${NO}+b*4; vec4 A=tx(c),D=tx(c+3); vec3 P1=tx(c+1).xyz,P2=tx(c+2).xyz; float t=q.z,s=1.-t; vec3 a=A.xyz,d=D.xyz;
    vec3 T=normalize((P1-a)*s*s+2.*(P2-P1)*s*t+(d-P2)*t*t+vec3(1e-5)); vec3 X=normalize(cross(T,vec3(.05,.08,1.))),Y=cross(X,T); float w=mix(A.w,D.w,t);
    p=a*s*s*s+P1*3.*s*s*t+P2*3.*s*t*t+d*t*t*t+(X*q.x+Y*q.y)*w; n=X*m.x+Y*m.y; }
  else { int c=b*3; vec4 r0=tx(c),r1=tx(c+1),r2=tx(c+2); vec4 h=vec4(q,1.); p=vec3(dot(r0,h),dot(r1,h),dot(r2,h)); vec3 e=vec3(dot(r0.xyz,r0.xyz),dot(r1.xyz,r1.xyz),dot(r2.xyz,r2.xyz)); n=vec3(dot(r0.xyz,m),dot(r1.xyz,m),dot(r2.xyz,m));
    if(k==2) n=p-vec3(r0.w,r1.w,r2.w); p+=tx(${JI}).xyz*position.w; }
  n=normalize(n+vec3(1e-6)); p=p*aj.x+ai.yzw; }
`
const FRAG = /* glsl */ `${HEAD} ${LIGHT}
uniform vec3 uPal[PALN]; uniform vec3 uInk,uLidC; uniform float uAsp; uniform vec3 cameraPosition;
in vec3 vR,vN,vP,vQ; in vec2 vF; flat in ivec2 vK; flat in vec4 vA,vB,vC,vFl,vTi; out vec4 o;
void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vP); vec3 c;
  if(vK.x<2){ vec2 g=grain(vR,normalize(vQ)); float e=(g.x-.55)*.05; float w=fwidth(vF.x)+.015,w2=fwidth(vF.y)+.015; int k=vK.y*3;
    c=mix(uPal[k],uPal[k+1],smoothstep(-w,w,vF.x+e)); c=mix(c,uPal[k+2],smoothstep(-w2,w2,vF.y+e)); if(vTi.a>0.&&vK.y==int(vTi.a+.5)) c=vTi.rgb*(c/max(uPal[k],vec3(.05)));
    c=lightUp(c,N,V,g); }
  else if(vK.x==2){ // the eyeball: vQ is the direction on the ball, z straight ahead
    vec3 q=normalize(vQ); float b=uBoil*2.1; q=normalize(q+.03*vec3(sin(q.y*7.+b),cos(q.x*6.+b*1.3),0.)); float g=texture(tPaint,q.xy*.4+uBoil*.13).r;
    c=vec3(1.,.985,.95)*(.92+.1*g)*mix(uDark*1.12,uLit*.97,smoothstep(-.75,.1,dot(N,uKey)+(g-.5)*.5)); float w=fwidth(q.x)+fwidth(q.y)+.004;
    vec3 l=normalize(vec3(vA.xy,sqrt(max(.05,1.-dot(vA.xy,vA.xy))))); float d=acos(clamp(dot(q,l),-1.,1.));
    if(vA.w>.5){ float a=atan(q.y,q.x)-uTime*7.; float s=abs(fract(length(q.xy)*2.1-a/6.2832)-.5); c=mix(uInk,c,smoothstep(.12,.2,s)); }
    else { c=mix(vec3(.07,.05,.08),c,smoothstep(vA.z-w,vA.z+w,d)); vec3 h=normalize(l+vec3(-.45,.55,.2)*vA.z); c=mix(vec3(1.),c,smoothstep(vA.z*.24,vA.z*.38,acos(clamp(dot(q,h),-1.,1.)))); }
    float el=atan(q.y,max(.02,q.z)), top=vB.x+vB.y*q.x, bot=vB.z+vB.w*q.x; vec3 skin=uLidC*mix(uDark,uLit,.75)*(.82+.22*g);
    c=mix(c,skin,max(smoothstep(-.03,.03,el-top),smoothstep(-.03,.03,bot-el))); c=mix(uInk,c,smoothstep(.05,.085,min(abs(el-top),abs(el-bot))));
    c=mix(uInk,c,smoothstep(-.34,-.28,q.z)); }
  else { // the mouth, drawn on a patch
    vec2 p=vF*vec2(uAsp,1.); p+=.045*vec2(sin(p.y*6.+uBoil*2.),sin(p.x*5.+uBoil*1.7)); float Wd=uAsp*.82*vC.z,t=clamp(p.x/Wd,-1.,1.);
    float cy=vC.x*(t*t-.5)*.75,h=vC.y*.66*sqrt(max(0.,1.-t*t)),yc=cy-(vC.x>0.?h*.45*vC.x:0.); float over=max(0.,abs(p.x)-Wd),inside=step(abs(p.y-yc),h)*step(abs(p.x),Wd),edge=length(vec2(over,abs(abs(p.y-yc)-h)));
    float w=fwidth(p.y)*1.3; c=vec3(.42,.08,.12); c=mix(c,vec3(.95,.44,.47),smoothstep(-.03,.03,(yc-h*.25)-p.y-.12*cos(p.x*2.2/Wd)));
    if(vC.w>.5) c=mix(c,vec3(1.,.98,.92),smoothstep(-.02,.02,p.y-(yc+h-(.3*h+.03)))); float ink=1.-smoothstep(.085-w,.085+w,edge),a=max(ink,inside); if(a<.35) discard;
    c=mix(c*mix(uDark,uLit,.7),uInk,ink); o=vec4(c,1.); return; }
  o=vec4(mix(c,vFl.rgb,vFl.a),1.); }`

/** The same for every species, so that all of them share one program. */
const PALS = 60
export class Herd {
  data: Float32Array; tex: THREE.DataTexture; geo = new THREE.InstancedBufferGeometry(); group = new THREE.Group(); count = 0
  ai: THREE.InstancedBufferAttribute; aj: THREE.InstancedBufferAttribute; def: Def
  /** rows: how many different poses; copies: how many animals are drawn (more than rows = a crowd that shares poses). */
  constructor(public kind: string, public rows: number, public copies = rows) {
    const d = (this.def = DEFS[kind]), g = this.geo, i16 = (o: number, n: number, k: number) => new THREE.BufferAttribute(new Int16Array(raw, base + o, n * k), k, true)
    g.setAttribute('position', i16(d.pos, d.n, 4)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(raw, base + d.nor, d.n * 4), 4, true)); g.setAttribute('ak', new THREE.BufferAttribute(new Uint8Array(raw, base + d.ak, d.n * 4), 4)); g.setAttribute('af', i16(d.f, d.n, 2))
    g.setIndex(new THREE.BufferAttribute(d.i32 ? new Uint32Array(raw, base + d.idx, d.ni) : new Uint16Array(raw, base + d.idx, d.ni), 1))
    this.ai = new THREE.InstancedBufferAttribute(new Float32Array(copies * 4), 4); this.aj = new THREE.InstancedBufferAttribute(new Float32Array(copies * 2).fill(1), 2)
    for (let i = 0; i < copies; i++) this.ai.array[i * 4] = i % rows
    g.setAttribute('ai', this.ai); g.setAttribute('aj', this.aj); g.instanceCount = 0; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5)
    this.data = new Float32Array(W * rows * 4); this.tex = new THREE.DataTexture(this.data, W, rows, THREE.RGBAFormat, THREE.FloatType); this.tex.needsUpdate = true
    const u = { ...L, tPose: { value: this.tex }, uR: { value: d.r }, uPal: { value: Array.from({ length: PALS }, (_, i) => { const c = rgb(d.pal.flat()[i] ?? '#000000'); return new THREE.Vector3(c.r, c.g, c.b) }) }, uInk: { value: rgb(d.ink) }, uLidC: { value: rgb(d.lid) }, uAsp: { value: d.asp ?? 2 } }
    const body = new THREE.RawShaderMaterial({
      glslVersion: THREE.GLSL3, uniforms: u, defines: { PALN: PALS },
      vertexShader: `${HEAD} ${PLACE} out vec3 vR,vN,vP,vQ; out vec2 vF; flat out ivec2 vK; flat out vec4 vA,vB,vC,vFl,vTi;
void main(){ vec3 p,n; place(p,n); int k=int(ak.x+.5),b=int(ak.y+.5); vK=ivec2(k,int(ak.z+.5)); vR=k==1?vec3(position.xy*uR,position.z*uR*.8+ak.y*.37):position.xyz*uR; vQ=k==2?position.xyz:normal.xyz; vN=n; vP=p; vF=af; int e=b==3?2:0; vA=tx(${EY}+e); vB=tx(${EY}+1+e); vC=tx(${MO}); vFl=tx(${FL}); vTi=tx(${TI});
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); if(k==3) gl_Position.z-=.0006*gl_Position.w; }`,
      fragmentShader: FRAG,
    })
    const ink = new THREE.RawShaderMaterial({
      glslVersion: THREE.GLSL3, uniforms: u, side: THREE.BackSide,
      vertexShader: `${HEAD} uniform float uInkK; ${PLACE} ${WOB} void main(){ vec3 p,n; place(p,n); if(ak.x>2.5){ gl_Position=vec4(2.,2.,2.,1.); return; } float D=length(cameraPosition-p); p+=n*(.0011+.0016*D)*uInkK*(.8+.28*wob(position.xyz*uR+ak.y).x); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
      fragmentShader: `${HEAD} uniform vec3 uInk; out vec4 o; void main(){ o=vec4(uInk,1.); }`,
    })
    const dep = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: `${HEAD} ${PLACE} void main(){ vec3 p,n; place(p,n); if(ak.x>2.5){ gl_Position=vec4(2.,2.,2.,1.); return; } gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`, fragmentShader: `${HEAD} out vec4 o; void main(){ o=vec4(1.); }` })
    for (const m of [body, ink]) { const x = new THREE.Mesh(g, m); x.frustumCulled = false; if (m === body) { x.castShadow = true; x.customDepthMaterial = dep } this.group.add(x) }
    this.group.name = 'herd ' + kind
  }
  begin() { this.count = 0 }
  /** The next free row, cleared. −1: full. */
  row() { if (this.count >= this.rows) return -1; const r = this.count++; this.data.fill(0, r * W * 4, (r + 1) * W * 4); return r }
  bone(r: number, b: number, m: THREE.Matrix4) { const e = m.elements, d = this.data; let o = (r * W + b * 3) * 4; for (let k = 0; k < 3; k++) { d[o++] = e[k]; d[o++] = e[k + 4]; d[o++] = e[k + 8]; d[o++] = e[k + 12] } }
  noodle(r: number, n: number, p: THREE.Vector3[], w0 = 1, w1 = 1) { const d = this.data; let o = (r * W + NO + n * 4) * 4; for (let i = 0; i < 4; i++) { d[o++] = p[i].x; d[o++] = p[i].y; d[o++] = p[i].z; d[o++] = i === 0 ? w0 : i === 3 ? w1 : 1 } }
  private put(r: number, c: number, a: number, b: number, e: number, f: number) { const o = (r * W + c) * 4, d = this.data; d[o] = a; d[o + 1] = b; d[o + 2] = e; d[o + 3] = f }
  eye(r: number, i: number, x: number, y: number, pupil: number, swirl: number, top: number, slant: number, bot: number) { this.put(r, EY + i * 2, x, y, pupil, swirl); this.put(r, EY + i * 2 + 1, top, slant, bot, 0) }
  mouth(r: number, a: number, b: number, c: number, d: number) { this.put(r, MO, a, b, c, d) }
  flash(r: number, c: THREE.Color, k: number) { this.put(r, FL, c.r, c.g, c.b, k) }
  /** Another colour for one of the species' palettes (the tie, the backpack). */
  tint(r: number, pal: number, c: THREE.Color) { this.put(r, TI, c.r, c.g, c.b, pal) }
  jiggle(r: number, x: number, y: number, z: number) { this.put(r, JI, x, y, z, 0) }
  /** Sends the rows to the chip. copies: a crowd draws more animals than it has rows. */
  end(copies = this.count) { this.geo.instanceCount = copies; this.group.visible = copies > 0; if (this.count) this.tex.needsUpdate = true }
}
