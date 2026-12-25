// How the drawn things look: gouache colour, crayon grain, soft coloured shadow, an ink line that is redrawn seven times a second.
// Everything here works in display colour, like mixing paint; the photographed worlds are tone-mapped, the drawn things are not.
import { BackSide, Color, DoubleSide, FrontSide, GLSL3, RawShaderMaterial, RepeatWrapping, TextureLoader, Vector3, type IUniform, type Texture } from 'three'
import { url } from './util'

const paper = new TextureLoader().load(url('art/paint.webp'))
paper.wrapS = paper.wrapT = RepeatWrapping; paper.anisotropy = 4
export const paint = paper

/** The light of the place on everything drawn: colour in the light, colour in the shade, where the light is, a rim from behind. */
export const L = {
  uTime: { value: 0 }, uBoil: { value: 0 }, tPaint: { value: paper }, uKey: { value: new Vector3(-0.35, 0.85, 0.55).normalize() },
  uLit: { value: new Vector3(1.1, 1.08, 1.04) }, uDark: { value: new Vector3(0.66, 0.56, 0.76) }, uRim: { value: new Vector3(0, 0, 0) }, uInkK: { value: 1 },
} satisfies Record<string, IUniform>
export interface Mood { key: [number, number, number]; lit: [number, number, number]; dark: [number, number, number]; rim?: [number, number, number] }
const goal = { key: L.uKey.value.clone(), lit: L.uLit.value.clone(), dark: L.uDark.value.clone(), rim: L.uRim.value.clone() }
/** The light changes to this (now: at once). */
export function mood(m: Mood, now = false) { goal.key.set(...m.key).normalize(); goal.lit.set(...m.lit); goal.dark.set(...m.dark); goal.rim.set(...(m.rim ?? [0, 0, 0])); if (now) { L.uKey.value.copy(goal.key); L.uLit.value.copy(goal.lit); L.uDark.value.copy(goal.dark); L.uRim.value.copy(goal.rim) } }
let at = 0
export function tickPaint(t: number, dt = 0.016) { L.uTime.value = t; const k = 1 - Math.exp(-4 * dt); L.uKey.value.lerp(goal.key, k).normalize(); L.uLit.value.lerp(goal.lit, k); L.uDark.value.lerp(goal.dark, k); L.uRim.value.lerp(goal.rim, k); if (t - at > 0.14 || t < at) { at = t; L.uBoil.value = (L.uBoil.value + 1 + Math.floor(Math.random() * 3)) % 12 } }
/** A colour as it looks on screen. */
export const rgb = (hex: string) => new Color().setStyle(hex).convertLinearToSRGB()

export const HEAD = /* glsl */ `precision highp float; precision highp int; precision highp sampler2D;
uniform float uTime,uBoil;`
export const LIGHT = /* glsl */ `uniform sampler2D tPaint; uniform vec3 uKey,uLit,uDark,uRim;
vec2 grain(vec3 p,vec3 n){ vec3 w=pow(abs(n)+1e-3,vec3(4.)); w/=w.x+w.y+w.z; vec2 o=vec2(mod(uBoil,3.)*.31,mod(uBoil,3.)*.17);
  return texture(tPaint,p.zy*1.35+o).rg*w.x+texture(tPaint,p.xz*1.35+o).rg*w.y+texture(tPaint,p.xy*1.35+o).rg*w.z; }
vec3 lightUp(vec3 col,vec3 N,vec3 V,vec2 g){
  float key=dot(N,uKey)+(g.x-.5)*1.1, s=smoothstep(-.42,-.05,key), hi=smoothstep(.8,1.15,key);
  vec3 lit=col*mix(uDark,uLit,s); lit=mix(lit,min(vec3(1.),lit*1.06+.07),hi*.85);
  lit*=.84+.28*g.y; lit=mix(lit,lit*(.72+.5*g.x),.55);
  float rim=smoothstep(.45,.95,1.-abs(dot(N,V))+(g.x-.5)*.35)*max(0.,.35+.65*N.y); return lit+uRim*rim*(.4+col); }
`
export const WOB = /* glsl */ `vec3 wob(vec3 p){ return sin(p.yzx*vec3(23.,31.,27.)+uBoil*vec3(2.1,1.3,2.9))+.6*sin(p.zxy*vec3(61.,47.,53.)+uBoil*vec3(1.7,2.3,1.1)); }`

/** One painted colour for a simple thing (a banana, a card, a sheet of paper): works for plain, instanced and picture-carrying meshes. */
export function flat(hex: string, o: { ink?: boolean; both?: boolean; /** For an InstancedMesh. three.js doesn't tell a raw shader so: without this every copy lies at the start of the world. */ many?: boolean; map?: Texture; edge?: number } = {}) {
  return new RawShaderMaterial({
    glslVersion: GLSL3, defines: o.many ? { USE_INSTANCING: '' } : {}, side: o.ink ? BackSide : o.both ? DoubleSide : FrontSide, uniforms: { ...L, uC: { value: rgb(hex) }, ...(o.map ? { tMap: { value: o.map } } : {}) },
    vertexShader: `${HEAD} uniform mat4 modelMatrix,viewMatrix,projectionMatrix; uniform vec3 cameraPosition; in vec3 position,normal; in vec2 uv;
#ifdef USE_INSTANCING
in mat4 instanceMatrix;
#endif
out vec3 vR,vRn,vN,vP; out vec2 vU; ${WOB}
void main(){ vec3 p=position,n=normal; vR=position; vRn=normal; vU=uv;
#ifdef USE_INSTANCING
 p=(instanceMatrix*vec4(p,1.)).xyz; n=mat3(instanceMatrix)*n; vR+=instanceMatrix[3].xyz*.37;
#endif
 vec4 w=modelMatrix*vec4(p,1.); vec3 N=normalize(mat3(modelMatrix)*n+1e-6); ${o.ink ? `float D=length(cameraPosition-w.xyz); w.xyz+=N*(.0011+.0016*D)*(.8+.28*wob(position).x);` : ''} vN=N; vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `${HEAD} ${o.ink ? '' : LIGHT} uniform vec3 uC; ${o.map ? 'uniform sampler2D tMap;' : ''} uniform vec3 cameraPosition; in vec3 vR,vRn,vN,vP; in vec2 vU; out vec4 o; void main(){ ${o.ink ? 'o=vec4(uC,1.);' : `vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; vec3 c=uC; ${o.map ? 'vec4 m=texture(tMap,vU); if(m.a<.5) discard; c*=m.rgb;' : ''} o=vec4(lightUp(c,N,normalize(cameraPosition-vP),grain(vR,normalize(vRn+1e-4))),1.);`} }`,
  })
}
