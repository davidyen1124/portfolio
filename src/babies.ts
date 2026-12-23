// The baby ducks. Every one has a body: they hop after the big duck, climb onto its head, get thrown at things and come back for more.
import * as THREE from 'three'
import { LIT, RUBBER, load, roomEnv, scene, view } from './gfx'
import { RAPIER, SMALL, blast, clock, crowds, grav, world, type Thing } from './phys'
import { duck } from './duck'
import { TAU, clamp, coarse, ease, lerp, rnd } from './util'

const R = 0.25, TALL = 0.56
const M = new THREE.Matrix4(), S = new THREE.Vector3(), V = new THREE.Vector3(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'ZYX')
const NONE = new THREE.Matrix4().makeScale(0, 0, 0)
/** Rubber ducks come in colors. White means: as it was scanned, yellow. */
const TONES = ['#ffffff', '#ffffff', '#ffffff', '#ff8fbd', '#ffffff', '#79c8ff', '#ffffff', '#9be38a', '#ffffff', '#ffffff', '#c9a4ff', '#ffb066']
type State = 'off' | 'loose' | 'climb' | 'stack' | 'fly' | 'held' | 'gone'
export interface Baby {
  body: RAPIER.RigidBody; col: RAPIER.Collider; st: State; a: THREE.Vector3; b: THREE.Vector3; v: THREE.Vector3; i: number
  hop: number; side: number; z: number; yaw: number; roll: number; sq: number; sv: number; t: number; air: number; T: number; flat: number; tired: number
  hit: ((b: Baby) => void) | null; from: THREE.Vector3; size: number; tone: number
}
/** Places that throw small things back up: a sofa, a keycap, a drum. */
export interface Pad { x0: number; x1: number; y: number; z0: number; z1: number; up: number; hit?: () => void }

class Babies {
  mesh!: THREE.InstancedMesh
  list: Baby[] = []
  tower: Baby[] = []
  readonly max = coarse ? 30 : 54
  readonly high = 4
  pads = new Set<Pad>()
  /** Everybody runs after this instead of after the duck. */
  lure: { x: () => number; z: number } | null = null
  /** 1 is normal; group B is bigger. */
  big = 1; private bigNow = 1
  /** They hop on the beat. */
  dance = 0; private beatN = 0
  lean = 0; private leanV = 0; private gap = 0; private gapV = 0; private lastV = 0
  on = { squeak: (_x: number, _v: number, _b: Baby) => {}, wheee: (_x: number) => {} }

  async init() {
    const g = await load('baby'); let src!: THREE.Mesh
    g.updateMatrixWorld(true); g.traverse((o) => { if ((o as THREE.Mesh).isMesh) src = o as THREE.Mesh })
    const geo = src.geometry.clone().applyMatrix4(src.matrixWorld), mat = (src.material as THREE.MeshStandardMaterial).clone()
    mat.envMap = roomEnv('now'); mat.aoMapIntensity = 0.6
    // the dye goes on the yellow only; bill and eyes keep their colors
    mat.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `
      { vec3 c0 = diffuseColor.rgb; float top = max(c0.r, .001), dye = smoothstep(.12, .26, (c0.g - c0.b) / top) * step(.001, 2.99 - dot(vColor.rgb, vec3(1.)));
        
        if (dot(vColor.rgb, vec3(1.)) > 2.98) ${RUBBER} else diffuseColor.rgb = mix(c0, vColor.rgb * top * 1.08, dye); }`)
      .replace('#include <emissivemap_fragment>', LIT) }
    mat.customProgramCacheKey = () => 'baby'
    const m = (this.mesh = new THREE.InstancedMesh(geo, mat, this.max)); m.castShadow = m.receiveShadow = true; m.frustumCulled = false
    for (let i = 0; i < this.max; i++) { m.setMatrixAt(i, NONE); m.setColorAt(i, new THREE.Color(TONES[i % TONES.length])) }
    scene.add(m); crowds.add(this)
  }
  get count() { return this.list.reduce((n, b) => n + (b.st === 'off' ? 0 : 1), 0) }
  private make(): Baby {
    const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, -50, 0).lockRotations().setLinearDamping(0.15).setCanSleep(false).setCcdEnabled(true))
    const col = world.createCollider(RAPIER.ColliderDesc.ball(R).setMass(0.3).setFriction(0.35).setRestitution(0.35).setCollisionGroups(SMALL), body)
    const i = this.list.length, b: Baby = { body, col, st: 'off', a: new THREE.Vector3(), b: new THREE.Vector3(), v: new THREE.Vector3(), i, hop: rnd(0, 0.5), side: rnd(-1, 1), z: rnd(-1.25, 1.15), yaw: 1, roll: 0, sq: 0, sv: 0, t: 0, air: 0, T: 0, flat: 0, tired: 0, hit: null, from: new THREE.Vector3(), size: rnd(0.86, 1.14), tone: i % TONES.length }
    this.list.push(b); return b
  }
  private put(b: Baby, x: number, y: number, z: number, vx = 0, vy = 0, vz = 0) {
    b.body.setEnabled(true); b.body.setTranslation({ x, y, z }, true); b.body.setLinvel({ x: vx, y: vy, z: vz }, true); b.a.set(x, y, z); b.b.copy(b.a); b.v.set(vx, vy, vz); b.t = b.air = 0
  }
  private leave(b: Baby) { const i = this.tower.indexOf(b); if (i >= 0) this.tower.splice(i, 1) }
  /** New ducks out of something: a letter, a fact, a cannon. */
  burst(n: number, x: number, y: number, z: number, power = 8) {
    for (let k = 0; k < n; k++) {
      let b = this.list.find((q) => q.st === 'off'); if (!b && this.list.length < this.max) b = this.make()
      if (!b) { b = this.list.filter((q) => q.st === 'loose').sort((p, q) => Math.abs(q.b.x - duck.x) - Math.abs(p.b.x - duck.x))[0]; if (!b) return }
      const a = rnd(0, TAU); b.st = 'loose'; b.tired = rnd(1, 3); b.sv = 6
      this.put(b, x + Math.cos(a) * 0.2, y + rnd(0, 0.3), z + Math.sin(a) * 0.2, Math.cos(a) * power * rnd(0.3, 0.8), power * rnd(0.8, 1.35), Math.sin(a) * power * 0.35 + 1)
    }
    this.on.wheee(x)
  }
  /** The nearest free one leaves the duck's bill towards a point, and does something when it gets there. */
  throwAt(p: THREE.Vector3, hit: (b: Baby) => void) {
    let b = this.tower[this.tower.length - 1]
    if (!b) b = this.list.filter((q) => q.st === 'loose').sort((q, r) => q.b.distanceToSquared(duck.root.position) - r.b.distanceToSquared(duck.root.position))[0]
    if (!b) return false
    this.leave(b)
    const s = duck.size, x = duck.root.position.x + Math.sign(p.x - duck.x || 1) * 0.5 * s, y = duck.root.position.y + 0.95 * s, z = 0.35
    const d = V.set(p.x - x, p.y - y, p.z - z), T = clamp(d.length() / 30, 0.1, 0.55)
    this.put(b, x, y, z, d.x / T, d.y / T - 0.5 * grav.y * T, d.z / T)
    b.st = 'fly'; b.T = T; b.hit = hit; b.sv = -7
    return true
  }
  /** Out of the pile, into somebody's fingers. */
  drop(b: Baby) { if (this.tower.includes(b)) { this.leave(b); this.put(b, b.b.x, b.b.y + R, b.b.z) } }
  /** The pile on its head comes down. */
  scatter(power = 6) {
    for (const b of this.tower.splice(0)) { b.st = 'loose'; b.tired = rnd(1.2, 2.6); this.put(b, b.b.x, b.b.y + R, b.b.z, duck.vx * 0.6 + rnd(-1, 1) * power, rnd(0.6, 1.3) * power, rnd(-0.3, 0.7) * power) }
  }
  blast(x: number, y: number, z: number, r: number, power: number) {
    if (power > 10.5) this.scatter(power * 0.6)
    for (const b of this.list) {
      if (b.st !== 'loose') continue
      const dx = b.b.x - x, dy = b.b.y - y, dz = b.b.z - z, d = Math.hypot(dx, dy, dz); if (d > r) continue
      const w = power * 1.1 * (1 - d / r), l = Math.hypot(dx, dz) || 1
      b.body.setLinvel({ x: b.v.x + (dx / l) * w * 0.8, y: Math.max(b.v.y, 0) + w * rnd(0.6, 1), z: b.v.z + (dz / l) * w * 0.35 }, true); b.hop = rnd(0.4, 1); b.sv = 5
    }
  }
  /** Squashed flat for a moment (the stamp). */
  press(x: number, r: number) { let n = 0; for (const b of this.list) if (b.st === 'loose' && Math.abs(b.b.x - x) < r && b.b.y < 1) { b.flat = 1.4; n++ } return n }
  near(x: number, y: number, r: number) { return this.list.filter((b) => (b.st === 'loose' || b.st === 'stack') && Math.hypot(b.b.x - x, b.b.y - y) < r) }

  step(h: number) {
    const D = duck, dx0 = D.x, floaty = grav.y > -12
    this.dance = Math.max(0, this.dance - h)
    const beat = this.dance > 0 ? Math.floor(clock.t / 0.42) : 0, onBeat = beat !== this.beatN; this.beatN = beat
    // the tower sways with the duck
    const ax = (D.vx - this.lastV) / h; this.lastV = D.vx
    this.leanV += (-this.lean * 70 - this.leanV * 6 - clamp(ax, -160, 160) * 0.09) * h; this.lean = clamp(this.lean + this.leanV * h, -1.3, 1.3)
    this.gapV += (-this.gap * 150 - this.gapV * 9 - (D.grounded ? 0 : D.vy) * 2.2) * h; this.gap = clamp(this.gap + this.gapV * h, -0.16, 0.9)
    for (const b of this.list) {
      if (b.st === 'off') continue
      b.a.copy(b.b)
      if (b.st === 'gone') { b.t += h; if (b.t > b.T) { b.st = 'loose'; b.tired = 1.5; this.put(b, dx0 + rnd(-2.6, 2.6) + D.vx * 0.3, rnd(7.5, 10), rnd(-1.4, 1.1), rnd(-1, 1), -3, 0) } continue }
      if (b.st === 'stack') {
        const n = this.tower.indexOf(b), s = D.size, k = n + 1, lean = this.lean * Math.pow(k, 1.5) * 0.085
        b.b.set(D.b.x + lean - D.face * 0.02, D.b.y - 0.58 * s + 1.1 * s * (1 + D.squash * 0.7) + n * (TALL * 0.8 + Math.max(0, this.gap) * 0.28), D.z - 0.02)
        b.roll = -lean * 0.28; b.yaw = D.yaw + Math.sin(k * 2.1) * 0.3; b.t += h; if (Math.random() < h * 0.5) b.sv = 4
        continue
      }
      if (b.st === 'climb') {
        b.t += h; const k = clamp(b.t / 0.3), n = this.tower.indexOf(b), s = D.size
        b.b.set(lerp(b.from.x, D.b.x, k), lerp(b.from.y, D.b.y - 0.58 * s + 1.1 * s + n * TALL * 0.8, k) + Math.sin(k * Math.PI) * 1.1, lerp(b.from.z, 0, k)); b.roll = -k * TAU * D.face
        if (k === 1) { b.st = 'stack'; b.sv = -6; b.roll = 0; this.on.squeak(b.b.x, 0.25, b) }
        continue
      }
      const p = b.body.translation(), v = b.body.linvel(), was = b.v.y
      b.b.set(p.x, p.y, p.z); b.t += h; b.flat = Math.max(0, b.flat - h); b.tired -= h
      const jolt = Math.hypot(v.x - b.v.x, v.y - b.v.y - grav.y * h, v.z - b.v.z); if (jolt > 7) { b.sv = -clamp(jolt, 5, 14); this.on.squeak(p.x, clamp((jolt - 5) / 18), b) }
      b.v.set(v.x, v.y, v.z)
      if (b.st === 'held') continue
      if (b.st === 'fly') { if (b.t >= b.T) { b.st = 'loose'; b.tired = 1.4; const f = b.hit; b.hit = null; f?.(b) } continue }
      if (p.y < -5 || p.y > 26 || Math.abs(p.x - dx0) > 15) { b.st = 'gone'; b.t = 0; b.T = rnd(0.2, 1.3); b.body.setEnabled(false); b.b.y = -50; b.a.y = -50; continue }
      const ground = Math.abs(v.y) < 1.1 && Math.abs(was) < 1.4; b.air = ground ? 0 : b.air + h
      if (ground) for (const q of this.pads) if (p.x > q.x0 && p.x < q.x1 && p.z > q.z0 && p.z < q.z1 && Math.abs(p.y - q.y - R) < 0.3) { b.body.setLinvel({ x: v.x + rnd(-2, 2), y: q.up * rnd(0.75, 1.1), z: v.z + rnd(-1, 1) }, true); b.sv = 7; q.hit?.() }
      if (floaty) { b.body.applyImpulse({ x: clamp(dx0 - p.x, -3, 3) * h * 0.5, y: 0, z: -p.z * h * 0.3 }, true); b.roll += h * b.side * 3; continue }
      // the big one comes through
      const s = D.size, ox = p.x - D.x, r = 0.6 * s + 0.12
      if (Math.abs(ox) < r && Math.abs(p.z - D.z) < r && Math.abs(p.y - D.y) < r && Math.abs(D.vx) > 3.5) { const f = Math.abs(D.vx); b.body.setLinvel({ x: D.vx * 1.15, y: rnd(0.4, 1) * f, z: (Math.sign(p.z) || 1) * f * rnd(0.2, 0.6) }, true); this.on.squeak(p.x, 0.3, b); b.hop = 0.3; b.tired = 0.8; continue }
      if (b.flat > 0) continue
      const L = this.lure, tx = L ? L.x() + b.side * 0.8 : dx0 - D.face * (0.9 + (b.side + 1) * 1.15) * (Math.abs(D.vx) > 1 ? 1 : 0.8) + (Math.abs(D.vx) > 1 ? 0 : b.side * 1.2), tz = L ? L.z + b.z * 0.3 : b.z, gx = tx - p.x, far = Math.abs(gx)
      if (this.dance > 0) { if (onBeat && ground) { b.body.setLinvel({ x: clamp(gx * 1.5, -3, 3), y: rnd(6.5, 8.5), z: clamp(tz - p.z, -1, 1) * 1.5 }, true); b.sv = 6; b.yaw = -b.yaw } continue }
      if (!L && b.tired <= 0 && ground && this.tower.length < this.high && Math.abs(ox) < 1.7 && D.grounded && !D.carried && p.y < D.y + 0.4) { b.st = 'climb'; b.t = 0; b.from.copy(b.b); b.body.setEnabled(false); this.tower.push(b); continue }
      b.hop -= h
      if (ground && b.hop <= 0) {
        const hurry = clamp(far / 4), stuck = far > 2 && Math.abs(v.x) < 0.3 && b.t > 1
        if (far < 0.9 && Math.random() < 0.72) { b.hop = rnd(0.4, 2.2); b.yaw += rnd(-0.8, 0.8); if (Math.random() < 0.3) b.sv = 5 } else {
          b.hop = lerp(rnd(0.15, 0.5), 0.02, hurry); b.sv = 6
          b.body.setLinvel({ x: clamp(gx * 2.4, -5, 5) * (1 + hurry * 1.1) + rnd(-0.6, 0.6), y: stuck ? rnd(10, 14) : rnd(4.4, 6.4) + hurry * 2.5, z: clamp((tz - p.z) * 2, -3, 3) }, true)
        }
      }
    }
  }
  draw(k: number, dt: number, room: string) {
    const m = this.mesh, far = view.vw / 2 + 2; this.bigNow += (this.big - this.bigNow) * ease(9, dt)
    if (m.userData.room !== room) { m.userData.room = room; const e = roomEnv(room); if (e) (m.material as THREE.MeshStandardMaterial).envMap = e }
    m.count = this.list.length
    for (const b of this.list) {
      if (b.st === 'off' || b.st === 'gone' || Math.abs(b.b.x - view.x) > far) { m.setMatrixAt(b.i, NONE); continue }
      b.sv += (-b.sq * 230 - b.sv * 12) * dt; b.sq = clamp(b.sq + b.sv * dt, -0.5, 0.5)
      const piled = b.st === 'stack' || b.st === 'climb', fast = b.air > 0.14 && Math.hypot(b.v.x, b.v.y) > 7
      if (!piled) {
        const dir = Math.abs(b.v.x) > 0.6 ? (b.v.x > 0 ? 1.1 : -1.1) : b.yaw
        b.yaw += (dir - b.yaw) * ease(10, dt)
        if (fast || b.st === 'held') b.roll -= dt * clamp(b.v.x, -14, 14) * 1.1; else { const up = Math.round(b.roll / TAU) * TAU; b.roll += (up - b.roll) * ease(12, dt) }
      }
      const s = b.size * (piled ? 1 : this.bigNow), sy = b.flat > 0 ? 0.18 + (b.flat < 0.25 ? (0.25 - b.flat) * 3.2 : 0) : 1 + b.sq * 0.9, sx = 1 / Math.sqrt(Math.max(0.2, sy))
      V.lerpVectors(b.a, b.b, k); if (!piled) V.y -= R; 
      Q.setFromEuler(E.set(0, b.yaw, b.roll))
      // it turns over about its middle, not its foot
      if (!piled && b.roll) { V.x += Math.sin(b.roll) * TALL * 0.5; V.y += (1 - Math.cos(b.roll)) * TALL * 0.5 }
      m.setMatrixAt(b.i, M.compose(V, Q, S.set(s * sx, s * sy, s * sx)))
    }
    m.instanceMatrix.needsUpdate = true
  }
  /** Shadows under them, for the shared blob mesh. */
  each(f: (x: number, y: number, z: number, s: number) => void) { for (const b of this.list) if (b.st === 'loose' || b.st === 'fly' || b.st === 'held') f(b.b.x, b.b.y - R, b.b.z, this.bigNow * b.size) }
}
export const babies = new Babies()
export type Target = Thing | null
void blast
