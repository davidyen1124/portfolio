// The photographed places. Their light was worked out in Blender: colour × lightmap, and a second small picture says how much of that light
// comes straight from the sun, so that the animals can stand in its way.
import * as THREE from 'three'
import { aniso, gltf, hdr, picture, renderer, scene, sun, aim, key as keyDir } from './gfx'
import { mood, type Mood } from './paint'
import { max, min, mod, url } from './util'

export type WorldId = 'office' | 'zoom' | 'typeface' | 'houzz' | 'yahoo' | 'chocolabs' | 'dcard' | 'sparks' | 'desk'
export interface Info {
  key: { dir: number[]; color: number[]; k: number }; sky: number[]; exposure: number; lm: Record<'strip' | 'kit', { range: number }>; back: { range: number; hfov: number; vfov: number; eye: number[] }
  mid: { file: string; range: number; z: number; y0: number; w: number; h: number }[]; strip: { len: number }; kit: Record<string, { size: number[]; min: number[]; top?: number; points?: Record<string, number[]> }>
}
const V = THREE.Vector3
/** Colour × baked light, dimmed where something moving stands in the sun; a little relief from the normal map; reflections on what shines. */
export function baked(src: THREE.MeshStandardMaterial, lm: THREE.Texture | null, share: THREE.Texture | null, range: number, env: THREE.Texture | null, o: { inst?: boolean } = {}) {
  const n = src.name, glass = n.startsWith('glass'), glow = n.startsWith('glow'), leaf = n.startsWith('leaf') || src.alphaTest > 0, shiny = !!src.metalnessMap || src.roughness < 0.5 || src.metalness > 0.3 || glass
  for (const t of [src.map, src.normalMap, src.roughnessMap]) if (t) t.anisotropy = aniso
  const m = new THREE.ShaderMaterial({
    name: n, lights: true, side: leaf || glass || src.side === THREE.DoubleSide ? THREE.DoubleSide : THREE.FrontSide, transparent: glass, depthWrite: !glass,
    defines: { ...(src.map ? { MAP: 1 } : {}), ...(src.normalMap ? { NRM: 1 } : {}), ...(src.roughnessMap ? { ORM: 1 } : {}), ...(shiny && env ? { SHINY: 1 } : {}), ...(leaf ? { LEAF: 1 } : {}), ...(glow ? { GLOW: 1 } : {}), ...(glass ? { GLASS: 1 } : {}), ...(lm ? { LM: 1 } : {}) },
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.lights, { uCol: { value: src.color.clone() }, uRange: { value: range }, uGain: { value: 1 }, uRough: { value: src.roughness }, uMetal: { value: src.metalness }, uKey: { value: keyDir }, uFade: { value: 0 } }]),
    vertexShader: /* glsl */ `
#include <common>
#include <shadowmap_pars_vertex>
in vec2 uv1; out vec2 vU,vL; out vec3 vN,vP;
void main(){ vU=uv; vL=uv1; vec3 q=position,n=normal;
#ifdef USE_INSTANCING
 q=(instanceMatrix*vec4(q,1.)).xyz; n=mat3(instanceMatrix)*n;
#endif
 vec4 worldPosition=modelMatrix*vec4(q,1.); vP=worldPosition.xyz; vN=normalize(mat3(modelMatrix)*n); vec3 transformedNormal=normalMatrix*n;
 #include <shadowmap_vertex>
 gl_Position=projectionMatrix*viewMatrix*worldPosition; }`,
    fragmentShader: /* glsl */ `
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
in vec2 vU,vL; in vec3 vN,vP; uniform sampler2D tMap,tNrm,tOrm,tLm,tKey,tEnv; uniform vec3 uCol,uKey; uniform float uRange,uGain,uRough,uMetal,uFade;
vec3 envAt(vec3 d,float r){ vec2 u=vec2(atan(d.z,d.x)*.15915494+.5,asin(clamp(d.y,-1.,1.))*.31830989+.5); return textureLod(tEnv,u,r*6.5).rgb; }
void main(){ vec4 a=vec4(uCol,1.);
#ifdef MAP
 a*=texture(tMap,vU);
#endif
#ifdef LEAF
 if(a.a<.45) discard;
#endif
 vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; vec3 V=normalize(cameraPosition-vP);
#ifdef GLOW
 gl_FragColor=vec4(a.rgb*2.2*uGain,1.);
#else
 vec3 L=vec3(1.); float k=.55;
 #ifdef LM
 L=texture(tLm,vL).rgb*uRange; k=texture(tKey,vL).r;
 #endif
 float sh=getShadowMask(); vec3 Nd=N;
 #ifdef NRM
 { vec3 q=texture(tNrm,vU).xyz*2.-1.; vec3 e1=dFdx(vP),e2=dFdy(vP); vec2 d1=dFdx(vU),d2=dFdy(vU); vec3 p1=cross(e2,N),p2=cross(N,e1); vec3 T=p1*d1.x+p2*d2.x,B=p1*d1.y+p2*d2.y; float s=inversesqrt(max(dot(T,T),dot(B,B))+1e-12); Nd=normalize(mat3(T*s,B*s,N)*q); }
 L*=1.+clamp((dot(Nd,uKey)-dot(N,uKey))*(.35+1.1*k),-.7,.9);
 #endif
 L*=1.-k*(1.-sh)*.94; vec3 c=a.rgb*L;
 #ifdef SHINY
  float r=uRough,me=uMetal;
  #ifdef ORM
  vec4 q=texture(tOrm,vU); r*=q.g; me*=q.b;
  #endif
  vec3 f0=mix(vec3(.04),a.rgb,me),F=f0+(max(vec3(1.-r),f0)-f0)*pow(1.-max(dot(Nd,V),0.),5.); float lum=clamp(dot(L,vec3(.33))*.9,.12,1.3);
  c=c*(1.-me)+envAt(reflect(-V,normalize(mix(N,Nd,me))),r)*F*lum; // what is polished mirrors with its surface: the grain (a compressed picture) would break the light into blocks
 #endif
 #ifdef GLASS
  float fr=pow(1.-abs(dot(N,V)),3.); gl_FragColor=vec4(envAt(reflect(-V,N),.05)*(.12+.9*fr)+vec3(.02),clamp(.1+.6*fr,0.,.9));
 #else
  gl_FragColor=vec4(c*uGain,1.);
 #endif
#endif
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`,
  })
  const u = m.uniforms; u.uKey.value = keyDir; u.tMap = { value: src.map }; u.tNrm = { value: src.normalMap }; u.tOrm = { value: src.roughnessMap }; u.tLm = { value: lm }; u.tKey = { value: share }; u.tEnv = { value: env }
  void o; return m
}
/** White paper that takes the animals' shadows. */
export const paper = (hex: string) => baked(new THREE.MeshStandardMaterial({ color: hex, name: 'paper', roughness: 1 }), null, null, 1, null)
/** A face the page puts a picture on: screens shine, prints lie in the room's light. */
export function printed(tex: THREE.Texture, glow = 1) {
  return new THREE.ShaderMaterial({ uniforms: { t: { value: tex }, g: { value: glow } }, vertexShader: 'varying vec2 u; void main(){ u=uv; vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\n p=instanceMatrix*p;\n#endif\n gl_Position=projectionMatrix*modelViewMatrix*p; }', fragmentShader: 'varying vec2 u; uniform sampler2D t; uniform float g; void main(){ gl_FragColor=vec4(texture2D(t,u).rgb*g,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })
}
const backMat = (t: THREE.Texture, range: number, clear: boolean) => new THREE.ShaderMaterial({ transparent: clear, depthWrite: false, depthTest: clear, uniforms: { t: { value: t }, g: { value: range } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec2 u; uniform sampler2D t; uniform float g; void main(){ vec4 c=texture2D(t,u); gl_FragColor=vec4(c.rgb*g,${clear ? 'c.a' : '1.'});\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })

/** How high somebody stands on things that are round, rough or soft: measured in the middle, not at the highest corner. */
const TOPS: Record<string, number> = { drum: 1.13, boulder_c: 1.15, rock_a: 0.94, rock_b: 1.12, box_a: 0.84, hydrant: 1.24, vs_s: 2.1, sofa: 0.71, bed: 0.71 }
export class World {
  info!: Info; root = new THREE.Group(); private kit = new Map<string, THREE.Object3D>(); private strips: THREE.Object3D[] = []; private back?: THREE.Mesh; private mids: { m: THREE.Mesh; z: number; w: number }[] = []
  env: THREE.Texture | null = null; ready = false; mood: Mood
  constructor(public id: WorldId, m: Mood) { this.mood = m; this.root.visible = false; this.root.name = 'world ' + id }
  private loading?: Promise<this>
  load() { return (this.loading ??= this.get()) }
  private async get() {
    const p = `w/${this.id}`; this.info = await (await fetch(url(p + '.json'))).json(); const I = this.info
    const none = () => null, small = (t: THREE.Texture | null) => { if (t) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter } return t }
    const [g, ls, ks, lk, kk, env, back, ...mids] = await Promise.all([gltf.loadAsync(url(p + '.glb')), picture(p + '_strip.webp').catch(none), picture(p + '_strip_key.webp', false).catch(none), picture(p + '_kit.webp').catch(none), picture(p + '_kit_key.webp', false).catch(none), hdr.loadAsync(url(p + '_env.hdr')).catch(none), picture(p + '_back.webp', true, true).catch(none), ...I.mid.map((m) => picture('w/' + m.file, true, true))])
    for (const t of [ls, ks, lk, kk]) small(t)
    if (env) { env.wrapS = THREE.RepeatWrapping; env.generateMipmaps = true; env.minFilter = THREE.LinearMipmapLinearFilter; env.needsUpdate = true; this.env = env }
    const made = new Map<string, THREE.Material>()
    const dress = (o: THREE.Object3D, strip: boolean) => o.traverse((c) => {
      const m = c as THREE.Mesh; if (!m.isMesh) return; const s = m.material as THREE.MeshStandardMaterial
      if (!m.geometry.attributes.uv1) m.geometry.setAttribute('uv1', m.geometry.attributes.uv ?? new THREE.BufferAttribute(new Float32Array(m.geometry.attributes.position.count * 2), 2))
      if (!m.geometry.attributes.uv) m.geometry.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(m.geometry.attributes.position.count * 2), 2))
      m.userData.mat = s.name; if (/^(screen|print)/.test(s.name)) { const g = m.geometry, uv = g.attributes.uv; if (!g.userData.up) { g.userData.up = true; const n = new Float32Array(uv.count * 2); for (let i = 0; i < uv.count; i++) { n[i * 2] = uv.getX(i); n[i * 2 + 1] = 1 - uv.getY(i) } g.setAttribute('uv', new THREE.BufferAttribute(n, 2)) } } // our own pictures stand the other way up
      const k = s.uuid + strip; let q = made.get(k)
      if (!q) { q = /^(screen|print)/.test(s.name) ? new THREE.MeshBasicMaterial({ color: '#0a0b0d', name: s.name }) : baked(s, strip ? ls : lk, strip ? ks : kk, I.lm[strip ? 'strip' : 'kit']?.range ?? 1, env); q.name = s.name; made.set(k, q) }
      m.material = q; m.receiveShadow = true; m.castShadow = !strip && !/^(glass|print|screen|glow)/.test(s.name); if (s.name.startsWith('glass')) m.renderOrder = 4
    })
    for (const o of [...g.scene.children]) { const strip = o.name.startsWith('strip_'); dress(o, strip); if (strip) this.strips.push(o); else this.kit.set(o.name, o) }
    this.strips.sort((a, b) => a.name.localeCompare(b.name))
    for (const k in TOPS) if (I.kit[k]) I.kit[k].top = TOPS[k]
    if (back) { const d = 200, w = 2 * d * Math.tan((I.back.hfov * Math.PI) / 360), h = 2 * d * Math.tan((I.back.vfov * Math.PI) / 360); const pg = new THREE.PlaneGeometry(w, h * 1.8), pu = pg.attributes.uv; for (let i = 0; i < 4; i++) pu.setY(i, (pu.getY(i) - 0.5) * 1.8 + 0.5); /* a tall phone sees above and below it: the last row of the blurred picture goes on */ const b = (this.back = new THREE.Mesh(pg, backMat(back, I.back.range, false))); b.renderOrder = -10; b.position.z = 13.5 - d; b.frustumCulled = false; this.root.add(b) }
    mids.forEach((t, i) => { const m = I.mid[i]; if (!t) return; t.wrapS = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = aniso; const n = 5, geo = new THREE.PlaneGeometry(m.w * n, m.h); const uv = geo.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setX(k, uv.getX(k) * n); const q = new THREE.Mesh(geo, backMat(t, m.range, true)); q.position.set(0, m.y0 + m.h / 2, m.z); q.renderOrder = -9 + i; q.frustumCulled = false; this.root.add(q); this.mids.push({ m: q, z: m.z, w: m.w }) })
    this.ready = true; return this
  }
  /** Lays the strips from x0 to x1. */
  lay(x0: number, x1: number) {
    if (!this.strips.length) return
    const len = this.info.strip.len; let i = 0
    for (let x = x0; x < x1; x += len, i++) { const s = this.strips[i % this.strips.length], c = s.clone(); c.position.x = x; c.updateMatrix(); this.root.add(c); this.laid.push({ o: c, x, len }) }
  }
  /** Where the big page stands, nothing of the street may stand: it is cut off at the page's edges, and only what is behind it stays. */
  clear(x0: number, x1: number, z = -3.4) {
    const v = new V(); this.root.updateMatrixWorld(true); const all: THREE.Mesh[] = []
    for (const s of this.laid) if (s.x < x1 && s.x + s.len > x0) s.o.traverse((c) => { if ((c as THREE.Mesh).isMesh && (c as THREE.Mesh).geometry.index) all.push(c as THREE.Mesh) })
    type P3 = [number, number, number] // a corner of a cut piece, as shares of the triangle's three corners
    for (const h of all) {
      const g = h.geometry, I = g.index!, P = g.attributes.position, X = new Float32Array(P.count), Z = new Float32Array(P.count), keep: number[] = [], bits: { t: P3; w: P3 }[] = []
      for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(h.matrixWorld); X[i] = v.x; Z[i] = v.z }
      const cut = (p: P3[], f: (w: P3) => number) => { const o: P3[] = []; p.forEach((a, i) => { const b = p[(i + 1) % p.length], fa = f(a), fb = f(b); if (fa >= 0) o.push(a); if (fa * fb < 0) { const k = fa / (fa - fb); o.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]) } }); return o }
      for (let i = 0; i < I.count; i += 3) {
        const a = I.getX(i), b = I.getX(i + 1), d = I.getX(i + 2), lo = min(X[a], X[b], X[d]), hi = max(X[a], X[b], X[d]), far = min(Z[a], Z[b], Z[d])
        if (hi <= x0 || lo >= x1 || max(Z[a], Z[b], Z[d]) <= z) { keep.push(a, b, d); continue }
        if (lo >= x0 && hi <= x1 && far >= z) continue
        const x = (w: P3) => X[a] * w[0] + X[b] * w[1] + X[d] * w[2], t: P3[] = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], mid = cut(cut(t, (w) => x(w) - x0), (w) => x1 - x(w))
        for (const p of [cut(t, (w) => x0 - x(w)), cut(t, (w) => x(w) - x1), cut(mid, (w) => z - Z[a] * w[0] - Z[b] * w[1] - Z[d] * w[2])]) for (let k = 2; k < p.length; k++) for (const w of [p[0], p[k - 1], p[k]]) bits.push({ t: [a, b, d], w })
      }
      if (keep.length === I.count) continue
      const n = new THREE.BufferGeometry(); for (const [k, q] of Object.entries(g.attributes)) n.setAttribute(k, q); n.setIndex(keep); n.boundingSphere = g.boundingSphere; h.geometry = n
      if (!bits.length) continue
      const e = new THREE.BufferGeometry(); for (const [k, q] of Object.entries(g.attributes)) { const o = new Float32Array(bits.length * q.itemSize); bits.forEach(({ t, w }, i) => { for (let c = 0; c < q.itemSize; c++) o[i * q.itemSize + c] = q.getComponent(t[0], c) * w[0] + q.getComponent(t[1], c) * w[1] + q.getComponent(t[2], c) * w[2] }); e.setAttribute(k, new THREE.BufferAttribute(o, q.itemSize)) }
      const m = new THREE.Mesh(e, h.material); m.receiveShadow = h.receiveShadow; m.renderOrder = h.renderOrder; m.userData = h.userData; h.add(m)
    }
  }
  /** The hills move behind the big white wall of the next place, and look as big as before. */
  behind(z = -27.6) { for (const m of this.mids) if (m.z > z) { const k = (13.5 - z) / (13.5 - m.z); m.m.scale.setScalar(k); m.m.position.y = 3.2 + (m.m.position.y - 3.2) * k; m.m.position.z = m.z = z; m.w *= k } }
  /** Off the graphics chip. */
  drop() { this.show(false); scene.remove(this.root); this.gone = true; const seen = new Set<THREE.Material>(); const wipe = (o: THREE.Object3D) => o.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh) return; m.geometry.dispose(); const k = m.material as THREE.ShaderMaterial; if (seen.has(k)) return; seen.add(k); for (const u of Object.values(k.uniforms ?? {})) { const t = u?.value as THREE.Texture | null; if (t?.isTexture) { t.dispose(); (t.image as ImageBitmap | null)?.close?.() } } k.dispose() }); wipe(this.root); for (const k of this.kit.values()) wipe(k); for (const s of this.strips) wipe(s); this.env?.dispose() }
  gone = false
  laid: { o: THREE.Object3D; x: number; len: number }[] = []
  /** What the camera sees of it. */
  see(x: number, y: number, half: number) {
    if (this.back) this.back.position.set(x, 3.2 + y, 13.5 - 200)
    for (const m of this.mids) m.m.position.x = x - mod(x, m.w)
    for (const s of this.laid) s.o.visible = s.x + s.len > x - half * 2.1 - 2 && s.x < x + half * 2.1 + 2
  }
  /** Seen from another place, in that place's light. */
  peek() { this.root.visible = true; if (!this.root.parent) scene.add(this.root) }
  show(on: boolean) { this.root.visible = on; if (on) { if (!this.root.parent) scene.add(this.root); this.setMood(); sun.intensity = 1 } }
  setMood() { mood(this.mood); aim.set(...(this.info.key.dir as [number, number, number])).normalize() }
  has(name: string) { return this.kit.has(name) }
  /** One thing of it brighter than the rest of its kind. The same program and the same pictures. */
  bright(o: THREE.Object3D, k: number) { o.traverse((c) => { const h = c as THREE.Mesh, m = h.material as THREE.ShaderMaterial | undefined; if (!m?.uniforms?.uGain) return; const q = m.clone(), u = m.uniforms; q.uniforms = { ...u, uGain: { value: k } }; h.material = q }) }
  /** More light everywhere in it. */
  gain(k: number) { const seen = new Set<THREE.Material>(); for (const o of [...this.laid.map((l) => l.o), ...this.kit.values()]) o.traverse((c) => { const m = (c as THREE.Mesh).material as THREE.ShaderMaterial | undefined; if (m?.uniforms?.uGain && !seen.has(m)) { seen.add(m); m.uniforms.uGain.value = k } }) }
  /** A copy of a kit piece. */
  piece(name: string): THREE.Object3D { const k = this.kit.get(name); if (!k) throw new Error(`${this.id} has no ${name}`); const c = k.clone(true); c.position.set(0, 0, 0); c.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.userData = { ...o.userData } }); return c }
  size(name: string) { return this.info.kit[name] }
}
/** All faces of a piece with this material name. */
export function faces(o: THREE.Object3D, name: string | RegExp) { const a: THREE.Mesh[] = []; o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh && (typeof name === 'string' ? (m.userData.mat as string)?.startsWith(name) : name.test(m.userData.mat ?? ''))) a.push(m) }); return a }
void V; void renderer
