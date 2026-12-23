// Everything on the shelf is a Thing: a model and a body. Things sleep until something hits them.
import * as THREE from 'three'
import RAPIER from '@dimforge/rapier3d'
import * as glue from '@dimforge/rapier3d/rapier_wasm3d_bg.js'
import wasm from '@dimforge/rapier3d/rapier_wasm3d_bg.wasm?url'
import { model, make, scene } from './gfx'
import { clamp, rad, rnd } from './util'

export { RAPIER }
export let world: RAPIER.World
/** Which way is down, and how hard. Rooms and the chaos turn it. */
export const grav = { y: -42 }
export function gravity(y: number) { grav.y = y; world.gravity = { x: 0, y, z: 0 } as RAPIER.World['gravity']; if (y > -30) for (const t of things) if (!t.away && t.body?.isEnabled() && t.body.isDynamic()) t.body.wakeUp() }
/** Collision groups: the big duck walks through small stuff (it shoves it aside itself), everything else meets everything. */
export const BIG = 0x0001_ffff, SMALL = 0x0002_fffb, DUCK = 0x0004_fffd
/** Everything that comes by the dozen (baby ducks, users, cards of the day) joins in when something explodes. */
export const crowds = new Set<{ blast: (x: number, y: number, z: number, r: number, power: number) => void }>()
export async function initPhysics() {
  const deps = { './rapier_wasm3d_bg.js': glue as WebAssembly.ModuleImports }
  const { instance } = await WebAssembly.instantiateStreaming(fetch(wasm), deps).catch(async () => WebAssembly.instantiate(await (await fetch(wasm)).arrayBuffer(), deps))      // a host that calls it something else
  glue.__wbg_set_wasm(instance.exports)
  world = new RAPIER.World({ x: 0, y: grav.y, z: 0 })
  world.timestep = 1 / 60
  world.integrationParameters.lengthUnit = 1
}

export type Sound = 'wood' | 'metal' | 'plastic' | 'glass' | 'paper' | 'cardboard' | 'soft' | 'ceramic' | 'cookie' | 'tiny' | 'heavy' | 'none'
export type Shape = 'box' | 'hull' | 'ball' | 'cyl' | { boxes: number[][] }
export interface Opts {
  at: [number, number, number]
  turn?: number
  tilt?: [number, number, number]
  scale?: number
  shape?: Shape
  /** Duck = 1. */
  mass?: number
  kind?: 'dynamic' | 'fixed' | 'moved' | 'none'
  sound?: Sound
  bounce?: number
  slip?: number
  /** Shadow blob under it; false for flat or hanging things. */
  blob?: boolean
  /** Takes part only once woken (spawned pieces that wait in the wings). */
  hidden?: boolean
}
const v = new THREE.Vector3(), q = new THREE.Quaternion(), e = new THREE.Euler()
const box = new THREE.Box3()
/** What the game does when a thing bumps into another. */
export const events = {
  bump: (_t: Thing, _speed: number) => {},
}

export class Thing {
  group: THREE.Group
  body: RAPIER.RigidBody | null = null
  parts: Record<string, THREE.Object3D> = {}
  half = new THREE.Vector3()
  mid = new THREE.Vector3()
  home = { p: new THREE.Vector3(), q: new THREE.Quaternion() }
  mass: number
  sound: Sound
  room: string
  opts: Opts
  broken = false
  away = false
  onPoke: ((t: Thing) => boolean | void) | null = null
  onTouch: ((side: number) => void) | null = null
  onLand: ((speed: number) => void) | null = null
  onStand: (() => void) | null = null
  onQuack: ((power: number, d: number) => boolean | void) | null = null
  /** Can't be shoved: it is part of a mechanism. */
  solid = false
  /** The duck has been here. */
  userTouched = false
  a = { p: new THREE.Vector3(), q: new THREE.Quaternion() }
  b = { p: new THREE.Vector3(), q: new THREE.Quaternion() }
  vel = new THREE.Vector3()
  lastBump = 0
  blobSize = 0

  constructor(public name: string, room: string, x0: number, o: Opts, group?: THREE.Group) {
    this.opts = o; this.room = room
    const g = (this.group = group ?? make(name, room))
    if (o.scale) g.scale.setScalar(o.scale)
    g.position.set(x0 + o.at[0], o.at[1], o.at[2])
    g.quaternion.setFromEuler(e.set(rad(o.tilt?.[0] ?? 0), rad((o.turn ?? 0) + (o.tilt?.[1] ?? 0)), rad(o.tilt?.[2] ?? 0), 'YXZ'))
    g.userData.thing = this
    for (const c of g.children) this.parts[c.name] = c
    g.traverse((c) => { if (c.name && !/_mesh$/.test(c.name)) this.parts[c.name] ??= c })
    this.mass = o.mass ?? 1; this.sound = o.sound ?? 'wood'
    this.home.p.copy(g.position); this.home.q.copy(g.quaternion)
    // its own size, untransformed
    const p = g.position.clone(), r = g.quaternion.clone(), k = o.scale ?? 1, own = group ? null : measure(name)
    g.position.set(0, 0, 0); g.quaternion.identity(); g.updateMatrixWorld(true)
    if (own) { this.half.copy(own.half).multiplyScalar(k); this.mid.copy(own.mid).multiplyScalar(k) } else { box.setFromObject(g, true); box.getSize(this.half).multiplyScalar(0.5); box.getCenter(this.mid) }
    if (o.kind !== 'none') this.makeBody(p, r, own ? () => own.points.map((q) => q * k) : () => points(g))
    g.position.copy(p); g.quaternion.copy(r); g.updateMatrixWorld(true)
    this.a.p.copy(p); this.a.q.copy(r); this.b.p.copy(p); this.b.q.copy(r)
    this.blobSize = o.blob === false ? 0 : Math.max(this.half.x, this.half.z)
    if (o.hidden) { this.away = true; g.visible = false; this.body?.setEnabled(false) }
    scene.add(g)
  }

  private makeBody(p: THREE.Vector3, r: THREE.Quaternion, outline: () => Float32Array) {
    const o = this.opts, k = o.kind ?? 'dynamic'
    const d = k === 'fixed' ? RAPIER.RigidBodyDesc.fixed() : k === 'moved' ? RAPIER.RigidBodyDesc.kinematicPositionBased() : RAPIER.RigidBodyDesc.dynamic()
    d.setTranslation(p.x, p.y, p.z).setRotation(r).setSleeping(true).setLinearDamping(0.15).setAngularDamping(0.5).setCanSleep(true)
    this.body = world.createRigidBody(d)
    this.body.userData = this
    if (this.half.x < 0.2 || this.half.y < 0.2 || this.half.z < 0.2) this.body.enableCcd(true)
    const list: RAPIER.ColliderDesc[] = [], s = o.shape ?? 'box', h = this.half, m = this.mid
    if (typeof s === 'object') for (const [cx, cy, cz, hx, hy, hz, rz] of s.boxes) list.push(RAPIER.ColliderDesc.cuboid(hx, hy, hz).setTranslation(cx, cy, cz).setRotation(q.setFromEuler(e.set(0, 0, rad(rz ?? 0)))))
    else if (s === 'ball') list.push(RAPIER.ColliderDesc.ball((h.x + h.y + h.z) / 3).setTranslation(m.x, m.y, m.z))
    else if (s === 'cyl') list.push(RAPIER.ColliderDesc.cylinder(h.y, (h.x + h.z) / 2).setTranslation(m.x, m.y, m.z))
    else if (s === 'hull') {
      const pts = outline(), c = RAPIER.ColliderDesc.convexHull(pts)
      list.push(c ?? RAPIER.ColliderDesc.cuboid(h.x, h.y, h.z).setTranslation(m.x, m.y, m.z))
    } else list.push(RAPIER.ColliderDesc.cuboid(Math.max(h.x, 0.015), Math.max(h.y, 0.015), Math.max(h.z, 0.015)).setTranslation(m.x, m.y, m.z))
    for (const c of list) { c.setMass(this.mass / list.length).setFriction(o.slip ?? 0.6).setRestitution(o.bounce ?? 0.12).setCollisionGroups(BIG); world.createCollider(c, this.body!) }
  }

  get pos() { return this.b.p }
  get x() { return this.b.p.x }
  get awake() { return !!this.body && this.body.isEnabled() && !this.body.isSleeping() && !this.body.isFixed() }

  /** Push: velocity change in u/s, with a bit of spin. */
  kick(x: number, y: number, z: number, spin = 1) {
    const b = this.body
    if (!b || !b.isDynamic() || this.away) return
    b.applyImpulse({ x: x * this.mass, y: y * this.mass, z: z * this.mass }, true)
    if (spin) { const l = Math.hypot(x, y, z) * spin * 0.5; const w = b.angvel(); b.setAngvel({ x: w.x + rnd(-l, l), y: w.y + rnd(-l, l) * 0.6, z: w.z + rnd(-l, l) - x * 0.25 * spin }, true) }
  }
  /** Put it somewhere else, awake, with a speed. */
  drop(x: number, y: number, z: number, vx = 0, vy = 0, vz = 0) {
    this.away = false; this.group.visible = true
    q.setFromEuler(e.set(rnd(-3, 3), rnd(-3, 3), rnd(-3, 3)))
    this.place(x, y, z, this.opts.tilt || this.half.y > 0.25 ? q : this.home.q)
    this.body!.setEnabled(true); this.body!.setLinvel({ x: vx, y: vy, z: vz }, true); this.body!.setAngvel({ x: rnd(-4, 4), y: rnd(-4, 4), z: rnd(-4, 4) }, true)
  }
  place(x: number, y: number, z: number, r?: THREE.Quaternion) {
    this.b.p.set(x, y, z); if (r) this.b.q.copy(r)
    this.a.p.copy(this.b.p); this.a.q.copy(this.b.q); this.group.position.copy(this.b.p); this.group.quaternion.copy(this.b.q)
    if (this.body) { this.body.setTranslation(this.b.p, true); this.body.setRotation(this.b.q, true) }
  }
  /** Kinematic things: where to be next step. */
  move(x: number, y: number, z: number, r?: THREE.Quaternion) {
    if (this.body?.isKinematic()) { this.body.setNextKinematicTranslation({ x, y, z }); if (r) this.body.setNextKinematicRotation(r); this.body.wakeUp() } else this.place(x, y, z, r)
  }
  hide() { this.away = true; this.group.visible = false; this.body?.setEnabled(false) }
  reset() {
    this.broken = false; if (this.body && this.keep) this.pin()
    if (this.opts.hidden) { this.hide(); return }
    this.away = false; this.group.visible = true
    if (this.body) { this.body.setEnabled(true); this.body.setLinvel({ x: 0, y: 0, z: 0 }, false); this.body.setAngvel({ x: 0, y: 0, z: 0 }, false) }
    this.place(this.home.p.x, this.home.p.y, this.home.p.z, this.home.q)
    this.body?.sleep()
  }
  /** Holds on until something big enough lets go of it. */
  pin() { this.body?.setBodyType(RAPIER.RigidBodyType.Fixed, false); this.pinned = true; return this }
  loose(x = 0, y = 0, z = 0, spin = 1) { if (this.pinned && this.body) { this.pinned = false; this.body.setBodyType(RAPIER.RigidBodyType.Dynamic, true) } if (x || y || z) this.kick(x, y, z, spin) }
  pinned = false
  /** Bolted down, but it still shakes when something hits it. */
  private jig = 0; private jigT = 0
  jiggle(v = 1) { if (this.body?.isDynamic() || this.body?.isKinematic()) return; this.jig = Math.min(1.2, this.jig * 0.4 + v); this.jigT = 0; shaking.add(this) }
  shake(dt: number) {
    this.jigT += dt; this.jig *= Math.exp(-4.5 * dt)
    if (this.jig < 0.02 || this.body?.isDynamic()) { shaking.delete(this); if (!this.body?.isDynamic()) this.group.quaternion.copy(this.b.q); return }
    this.group.quaternion.copy(this.b.q).multiply(q.setFromEuler(e.set(Math.sin(this.jigT * 31) * 0.05 * this.jig, 0, Math.sin(this.jigT * 38) * 0.075 * this.jig)))
  }
  /** Pinned again after a tidy. */
  keep = false
  free() { if (this.body) world.removeRigidBody(this.body); this.body = null; scene.remove(this.group) }
}

/** A model's size and outline: worked out once, however many of it there are. */
const sizes = new Map<string, { half: THREE.Vector3; mid: THREE.Vector3; points: Float32Array }>()
export function measure(name: string) {
  let s = sizes.get(name)
  if (!s) {
    const g = model(name); g.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(g, true)
    s = { half: b.getSize(new THREE.Vector3()).multiplyScalar(0.5), mid: b.getCenter(new THREE.Vector3()), points: points(g) }; sizes.set(name, s)
  }
  return s
}
const RING = Array.from({ length: 12 }, (_, k) => [Math.cos(k * 0.5236 + 0.26), Math.sin(k * 0.5236 + 0.26)])
/** A few hundred points of the model, enough for its hull. */
function points(g: THREE.Group) {
  const all: number[] = []
  let n = 0
  g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) n += m.geometry.getAttribute('position').count })
  const step = Math.max(1, Math.floor(n / 320))
  g.traverse((o) => {
    const m = o as THREE.Mesh
    if (!m.isMesh) return
    const a = m.geometry.getAttribute('position'), lo = new THREE.Vector3(9e9, 9e9, 9e9), hi = lo.clone().negate(), ends = Array.from({ length: 6 }, () => new THREE.Vector3())
    for (let i = 0; i < a.count; i++) {
      v.fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld)
      if (v.x < lo.x) { lo.x = v.x; ends[0].copy(v) } if (v.y < lo.y) { lo.y = v.y; ends[1].copy(v) } if (v.z < lo.z) { lo.z = v.z; ends[2].copy(v) }
      if (v.x > hi.x) { hi.x = v.x; ends[3].copy(v) } if (v.y > hi.y) { hi.y = v.y; ends[4].copy(v) } if (v.z > hi.z) { hi.z = v.z; ends[5].copy(v) }
      if (i % step === 0) all.push(v.x, v.y, v.z)
    }
    for (const p of ends) all.push(p.x, p.y, p.z)
    // what it stands on, whole: a foot with a corner missing falls over
    const foot = lo.y + (hi.y - lo.y) * 0.03, far = Array.from({ length: 12 }, () => new THREE.Vector3()), best = far.map(() => -9e9)
    for (let i = 0; i < a.count; i++) {
      v.fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld)
      if (v.y <= foot) for (let k = 0; k < 12; k++) { const d = v.x * RING[k][0] + v.z * RING[k][1]; if (d > best[k]) { best[k] = d; far[k].copy(v) } }
    }
    for (const p of far) all.push(p.x, lo.y, p.z)
  })
  return new Float32Array(all)
}

export const things = new Set<Thing>()
const shaking = new Set<Thing>()
/** Something the world is built of: never moves. */
export function solid(x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, friction = 0.7) {
  const b = world.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
  world.createCollider(RAPIER.ColliderDesc.cuboid((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2).setFriction(friction), b)
  return b
}

const FLOOR = -7
let acc = 0
export const clock = { t: 0, steps: 0 }
const before = new THREE.Vector3(), up = new THREE.Vector3()
/** Steps the world at 60 Hz and leaves every awake thing between its last two places. */
export function step(dt: number, each: (h: number) => void) {
  acc = Math.min(acc + dt, 0.1)
  while (acc >= 1 / 60) {
    acc -= 1 / 60; clock.t += 1 / 60; clock.steps++
    each(1 / 60)
    for (const t of things) if (t.awake) { t.a.p.copy(t.b.p); t.a.q.copy(t.b.q); const l = t.body!.linvel(); t.vel.set(l.x, l.y, l.z) }
    world.step()
    for (const t of things) {
      if (!t.awake) continue
      const b = t.body!, p = b.translation(), r = b.rotation(), l = b.linvel()
      t.b.p.set(p.x, p.y, p.z); t.b.q.set(r.x, r.y, r.z, r.w)
      if (!b.isDynamic()) continue
      before.set(l.x - t.vel.x, l.y - t.vel.y - grav.y / 60, l.z - t.vel.z)
      const d = before.length()
      if (d > 2.2 && clock.t - t.lastBump > 0.09) { t.lastBump = clock.t; events.bump(t, d) }
      if (!t.broken && !t.solid) {
        up.set(0, 1, 0).applyQuaternion(t.b.q)
        const u0 = v.set(0, 1, 0).applyQuaternion(t.home.q)
        if (t.b.p.distanceToSquared(t.home.p) > 0.2 || up.dot(u0) < 0.88) t.broken = true
      }
      if (p.y < FLOOR || p.y > 40) t.hide()
    }
  }
  const k = clamp(acc * 60)
  for (const t of shaking) t.shake(dt)
  for (const t of things) {
    if (!t.awake || t.away) continue
    t.group.position.lerpVectors(t.a.p, t.b.p, k); t.group.quaternion.slerpQuaternions(t.a.q, t.b.q, k)
  }
  return k
}

/** A push on everything near a point: the quack, the gong, the cannon. */
export function blast(x: number, y: number, z: number, r: number, power: number, skip?: Thing, dumb = false) {
  for (const c of crowds) c.blast(x, y, z, r, power)
  for (const t of things) {
    if (t === skip || t.away || !t.body?.isEnabled()) continue
    const c = v.copy(t.mid).applyQuaternion(t.b.q).add(t.b.p), dx = c.x - x, dy = c.y - y, dz = c.z - z
    const reach = Math.max(0, Math.hypot(dx, dy, dz) - Math.max(t.half.x, t.half.z) * 0.7)
    if (reach > r) continue
    const f = power * (1 - reach / r)
    if ((!dumb && t.onQuack?.(f, reach) === false) || !t.body?.isDynamic()) { t.jiggle(f / 12); continue }
    const l = Math.hypot(dx, dz) || 1, w = f / Math.pow(Math.max(t.mass, 0.25), 0.45)
    t.kick((dx / l) * w, w * 0.62, (dz / l) * w * 0.55 + rnd(0, 0.25) * w, 0.9)
  }
}
