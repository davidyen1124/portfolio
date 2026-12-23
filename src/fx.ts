// Loose stuff: sheets of paper and cards that flutter, smoke, sparks, puddles. Not bodies: there can be a hundred.
import * as THREE from 'three'
import { camera, plain, scene } from './gfx'
import { TAU, clamp, rnd } from './util'

const m4 = new THREE.Matrix4(), v = new THREE.Vector3(), q = new THREE.Quaternion(), s1 = new THREE.Vector3(), e = new THREE.Euler()
const ZERO = new THREE.Matrix4().makeScale(0, 0, 0)

interface Leaf { p: THREE.Vector3; v: THREE.Vector3; r: THREE.Euler; w: THREE.Vector3; age: number; rest: number; floor: number }
/** Paper that falls like paper: it slides on the air, turns over, and lies down flat. */
export class Sheets {
  mesh: THREE.InstancedMesh
  a: Leaf[] = []
  next = 0
  moving = 0
  constructor(room: string, tex: THREE.Texture | null, w: number, h: number, public n: number, color = '#ffffff', public x0 = -1e9, public x1 = 1e9) {
    const g = new THREE.PlaneGeometry(w, h, 4, 1), p = g.getAttribute('position')
    for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin((p.getX(i) / w + 0.5) * Math.PI) * w * 0.07)     // never quite flat
    g.computeVertexNormals()
    if (tex) { const uv = g.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i)) }
    this.mesh = new THREE.InstancedMesh(g, plain(room, { map: tex, color, roughness: 0.8, side: THREE.DoubleSide }), n)
    this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false
    for (let i = 0; i < n; i++) { this.mesh.setMatrixAt(i, ZERO); this.a.push({ p: new THREE.Vector3(0, -99, 0), v: new THREE.Vector3(), r: new THREE.Euler(), w: new THREE.Vector3(), age: 0, rest: 1, floor: 0 }) }
    this.mesh.visible = false; scene.add(this.mesh)
  }
  emit(count: number, x: number, y: number, z: number, vx: number, vy: number, vz: number, spread = 4) {
    this.mesh.visible = true
    for (let i = 0; i < count; i++) {
      const l = this.a[this.next]; this.next = (this.next + 1) % this.n
      l.p.set(x + rnd(-0.3, 0.3), y + rnd(-0.3, 0.3), z + rnd(-0.2, 0.2)); l.v.set(vx + rnd(-spread, spread), vy + rnd(-spread, spread) * 0.7, vz + rnd(-spread, spread) * 0.5)
      l.r.set(rnd(0, TAU), rnd(0, TAU), rnd(0, TAU)); l.w.set(rnd(-9, 9), rnd(-5, 5), rnd(-9, 9)); l.age = 0; l.rest = 0; l.floor = rnd(0.008, 0.05)
    }
  }
  clear() { for (const l of this.a) l.rest = 2; for (let i = 0; i < this.n; i++) this.mesh.setMatrixAt(i, ZERO); this.mesh.instanceMatrix.needsUpdate = true; this.mesh.visible = false }
  /** A gust. */
  push(x: number, y: number, r: number, f: number) {
    for (const l of this.a) { if (l.rest === 2) continue; const dx = l.p.x - x, dy = l.p.y - y, d = Math.hypot(dx, dy, l.p.z); if (d < r) { const k = f * (1 - d / r); l.v.x += (dx / (d || 1)) * k; l.v.y += k * rnd(0.5, 1); l.v.z += rnd(-0.2, 0.5) * k; l.w.set(rnd(-9, 9), rnd(-6, 6), rnd(-9, 9)); l.rest = 0 } }
  }
  update(dt: number) {
    if (!this.mesh.visible) return
    this.moving = 0
    for (let i = 0; i < this.n; i++) {
      const l = this.a[i]
      if (l.rest) continue
      this.moving++; l.age += dt
      // drag depends on how flat it lies to the wind; lift pushes it sideways
      v.set(0, 0, 1).applyEuler(l.r)
      const flat = Math.abs(v.y)
      l.v.y += -30 * dt; const drag = Math.exp(-(1.2 + flat * 7.5) * dt), side = Math.exp(-1.7 * dt)
      l.v.y *= drag; l.v.x = l.v.x * side + v.x * v.y * l.v.y * -2.6 * dt; l.v.z = l.v.z * side + v.z * v.y * l.v.y * -1.4 * dt
      l.p.addScaledVector(l.v, dt); l.r.x += l.w.x * dt; l.r.y += l.w.y * dt; l.r.z += l.w.z * dt; l.w.multiplyScalar(Math.exp(-0.7 * dt))
      if (l.p.z < -4.8) { l.p.z = -4.8; l.v.z = Math.abs(l.v.z) * 0.2 }
      l.p.x = clamp(l.p.x, this.x0, this.x1)
      if (l.p.y < l.floor && l.p.z < 2.5 && l.p.y > -1) {
        l.p.y = l.floor; l.r.x = -Math.PI / 2 + rnd(-0.05, 0.05) + (Math.cos(l.r.x) > 0 ? 0 : Math.PI); l.r.y = 0; l.rest = 1
        e.set(l.r.x, 0, l.r.z)
      } else if (l.p.y < -9) { l.rest = 2; this.mesh.setMatrixAt(i, ZERO); continue }
      this.mesh.setMatrixAt(i, m4.compose(l.p, q.setFromEuler(l.r), s1.set(1, 1, 1)))
    }
    if (this.moving) this.mesh.instanceMatrix.needsUpdate = true
  }
}

// ——— smoke and sparks: camera-facing quads, one draw call each
const round = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64
  const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32)
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.35, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64)
  return new THREE.CanvasTexture(c)
})()
interface Bit { p: THREE.Vector3; v: THREE.Vector3; life: number; max: number; size: number; grow: number; g: number; c: THREE.Color; o: number }
class Bits {
  mesh: THREE.InstancedMesh; a: Bit[] = []; next = 0; col: THREE.InstancedBufferAttribute; live = false
  constructor(public n: number, add: boolean, public drag: number) {
    const g = new THREE.PlaneGeometry(1, 1)
    this.col = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('tone', this.col)
    const m = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { t: { value: round } },
      vertexShader: 'attribute vec4 tone; varying vec4 c; varying vec2 u; void main(){ c=tone; u=uv; gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.); }',
      fragmentShader: 'uniform sampler2D t; varying vec4 c; varying vec2 u; void main(){ float a=texture2D(t,u).a*c.a; if(a<.004) discard; gl_FragColor=vec4(c.rgb,a); \n#include <colorspace_fragment>\n }',
    })
    this.mesh = new THREE.InstancedMesh(g, m, n); this.mesh.frustumCulled = false; this.mesh.renderOrder = 20; this.mesh.visible = false
    for (let i = 0; i < n; i++) { this.mesh.setMatrixAt(i, ZERO); this.a.push({ p: new THREE.Vector3(), v: new THREE.Vector3(), life: 0, max: 1, size: 1, grow: 0, g: 0, c: new THREE.Color(), o: 1 }) }
    scene.add(this.mesh)
  }
  add(x: number, y: number, z: number, vx: number, vy: number, vz: number, life: number, size: number, color: string, o: { grow?: number; g?: number; a?: number } = {}) {
    const b = this.a[this.next]; this.next = (this.next + 1) % this.n
    b.p.set(x, y, z); b.v.set(vx, vy, vz); b.life = b.max = life; b.size = size; b.grow = o.grow ?? 0; b.g = o.g ?? 0; b.o = o.a ?? 1; b.c.set(color); this.live = true; this.mesh.visible = true
  }
  update(dt: number) {
    if (!this.live) return
    let any = false; const k = Math.exp(-this.drag * dt)
    for (let i = 0; i < this.n; i++) {
      const b = this.a[i]
      if (b.life <= 0) { if (b.max) { b.max = 0; this.mesh.setMatrixAt(i, ZERO) } continue }
      any = true; b.life -= dt; b.v.multiplyScalar(k); b.v.y += b.g * dt; b.p.addScaledVector(b.v, dt); b.size += b.grow * dt
      const t = clamp(b.life / b.max)
      this.mesh.setMatrixAt(i, m4.compose(b.p, camera.quaternion, s1.setScalar(b.size)))
      this.col.setXYZW(i, b.c.r, b.c.g, b.c.b, b.o * (t < 0.6 ? t / 0.6 : 1))
    }
    this.mesh.instanceMatrix.needsUpdate = this.col.needsUpdate = true
    if (!any) { this.live = false; this.mesh.visible = false }
  }
}
export const smoke = new Bits(160, false, 1.6)
export const sparks = new Bits(420, true, 1.1)
export function puff(x: number, y: number, z: number, n: number, size: number, color = '#cfc8bd', speed = 2, a = 0.4) {
  for (let i = 0; i < n; i++) { const t = rnd(0, TAU), r = rnd(0.2, 1) * speed; smoke.add(x, y, z + rnd(-0.2, 0.3), Math.cos(t) * r, Math.sin(t) * r * 0.7 + speed * 0.4, rnd(-0.3, 0.6) * speed, rnd(0.6, 1.5), size * rnd(0.6, 1.2), color, { grow: size * 1.1, g: 0.8, a: a * rnd(0.5, 1) }) }
}
export function burst(x: number, y: number, z: number, n: number, speed: number, colors: string[], life = 1.2, size = 0.16, g = -7) {
  for (let i = 0; i < n; i++) { const t = rnd(0, TAU), u = rnd(-1, 1), r = Math.sqrt(1 - u * u), f = speed * rnd(0.55, 1); sparks.add(x, y, z, Math.cos(t) * r * f, u * f, Math.sin(t) * r * f, life * rnd(0.6, 1.1), size * rnd(0.6, 1.3), colors[(Math.random() * colors.length) | 0], { g }) }
}

/** Something wet that spreads on the shelf. */
export function puddle(room: string, color: string, size: number, opacity = 0.82) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256
  const g = c.getContext('2d')!; g.fillStyle = '#fff'; g.filter = 'blur(5px)'
  for (let k = 0; k < 26; k++) { const a = rnd(0, TAU), r = Math.sqrt(Math.random()); g.beginPath(); g.ellipse(256 + Math.cos(a) * r * 170, 128 + Math.sin(a) * r * 74, rnd(26, 74), rnd(16, 40), 0, 0, TAU); g.fill() }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size * 0.5), plain(room, { color, alphaMap: new THREE.CanvasTexture(c), transparent: true, opacity, roughness: 0.08, polygonOffset: true, polygonOffsetFactor: -3, depthWrite: false }))
  m.rotation.x = -Math.PI / 2; m.position.y = 0.012; m.receiveShadow = true; m.visible = false; m.scale.setScalar(0.01); m.renderOrder = 2
  return m
}
export const sheets: Sheets[] = []
export function updateFx(dt: number) { smoke.update(dt); sparks.update(dt); for (const s of sheets) s.update(dt) }
