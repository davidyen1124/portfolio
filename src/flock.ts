// Small things by the dozen: users, cookies of data, lemons, bugs. Each one is a real body; all of them are one draw call.
import * as THREE from 'three'
import { load, plain, roomEnv, scene, view } from './gfx'
import { RAPIER, SMALL, crowds, world } from './phys'
import { coarse, rnd } from './util'

const M = new THREE.Matrix4(), S = new THREE.Vector3(), V = new THREE.Vector3(), Q = new THREE.Quaternion(), E = new THREE.Euler()
const NONE = new THREE.Matrix4().makeScale(0, 0, 0)
export interface FlockOpts { scale?: number; /** Ball radius, or half height + radius for something that stands. */ r: number; h?: number; mass?: number; bounce?: number; slip?: number; life?: number; shadow?: boolean; tones?: string[]; /** The part of the model to use. */ part?: string }
interface One { body: RAPIER.RigidBody; on: boolean; a: THREE.Vector3; b: THREE.Vector3; qa: THREE.Quaternion; qb: THREE.Quaternion; t: number; s: number }

export const flocks = new Set<Flock>()
export class Flock {
  meshes: THREE.InstancedMesh[] = []
  all: One[] = []
  private next = 0
  live = 0
  scale: number
  constructor(src: THREE.Object3D, public room: string, public n: number, public o: FlockOpts) {
    this.scale = o.scale ?? 1
    src.updateMatrixWorld(true)
    const box = new THREE.Box3().setFromObject(src, true), mid = box.getCenter(new THREE.Vector3())
    src.traverse((c) => {
      const m = c as THREE.Mesh
      if (!m.isMesh) return
      const g = m.geometry.clone().applyMatrix4(m.matrixWorld).translate(-mid.x, -mid.y, -mid.z), mat = (m.material as THREE.MeshStandardMaterial).clone()
      mat.envMap = roomEnv(room); if (mat.aoMapIntensity) mat.aoMapIntensity = 0.6
      const i = new THREE.InstancedMesh(g, mat, n); i.castShadow = o.shadow !== false; i.receiveShadow = true; i.frustumCulled = false; i.count = n; i.visible = false
      for (let k = 0; k < n; k++) { i.setMatrixAt(k, NONE); if (o.tones) i.setColorAt(k, new THREE.Color(o.tones[k % o.tones.length])) }
      this.meshes.push(i); scene.add(i)
    })
    flocks.add(this); crowds.add(this)
  }
  static async of(model: string, room: string, n: number, o: FlockOpts) {
    const g = await load(model), src = o.part ? g.getObjectByName(o.part)!.clone(true) : g.clone(true)
    if (o.part) src.position.set(0, 0, 0)
    return new Flock(src, room, n, o)
  }
  private make(): One {
    const o = this.o, k = this.scale
    const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, -50, 0).setLinearDamping(0.1).setAngularDamping(0.6).setCcdEnabled(o.r * k < 0.16))
    world.createCollider((o.h ? RAPIER.ColliderDesc.capsule(o.h * k, o.r * k) : RAPIER.ColliderDesc.ball(o.r * k)).setMass(o.mass ?? 0.1).setFriction(o.slip ?? 0.6).setRestitution(o.bounce ?? 0.4).setCollisionGroups(SMALL), body)
    return { body, on: false, a: new THREE.Vector3(), b: new THREE.Vector3(), qa: new THREE.Quaternion(), qb: new THREE.Quaternion(), t: 0, s: 1 }
  }
  drop(x: number, y: number, z: number, vx = 0, vy = 0, vz = 0) {
    if (this.all.length < this.n && this.all.every((o) => o.on)) this.all.push(this.make())
    let i = this.all.findIndex((o) => !o.on); if (i < 0) { i = this.next; this.next = (this.next + 1) % this.n }
    const o = this.all[i]; if (!o.on) this.live++
    o.on = true; o.t = 0; o.s = 0.2; Q.setFromEuler(E.set(rnd(-3, 3), rnd(-3, 3), rnd(-3, 3)))
    o.body.setEnabled(true); o.body.setTranslation({ x, y, z }, true); o.body.setRotation(Q, true); o.body.setLinvel({ x: vx, y: vy, z: vz }, true); o.body.setAngvel({ x: rnd(-8, 8), y: rnd(-8, 8), z: rnd(-8, 8) }, true)
    o.a.set(x, y, z); o.b.copy(o.a); o.qa.copy(Q); o.qb.copy(Q)
    for (const m of this.meshes) m.visible = true
    return o.body
  }
  private off(i: number) { const o = this.all[i]; if (!o.on) return; o.on = false; this.live--; o.body.setEnabled(false); for (const m of this.meshes) { m.setMatrixAt(i, NONE); m.instanceMatrix.needsUpdate = true; if (!this.live) m.visible = false } }
  clear() { for (let i = 0; i < this.all.length; i++) this.off(i) }
  each(f: (b: RAPIER.RigidBody, p: THREE.Vector3) => void) { for (const o of this.all) if (o.on) f(o.body, o.b) }
  blast(x: number, y: number, z: number, r: number, power: number) {
    if (!this.live) return
    for (const o of this.all) {
      if (!o.on) continue
      const dx = o.b.x - x, dy = o.b.y - y, dz = o.b.z - z, d = Math.hypot(dx, dy, dz); if (d > r) continue
      const w = power * 1.35 * (1 - d / r), l = Math.hypot(dx, dz) || 1, v = o.body.linvel()
      o.body.setLinvel({ x: v.x + (dx / l) * w, y: v.y + w * rnd(0.5, 0.95), z: v.z + (dz / l) * w * 0.5 + rnd(-0.2, 0.3) * w }, true); o.body.setAngvel({ x: rnd(-9, 9), y: rnd(-9, 9), z: rnd(-9, 9) }, true)
    }
  }
  /** Before each physics step: the duck ploughs through; what was left far behind is put away. */
  step(h: number, x: number, y: number, vx: number, size: number) {
    if (!this.live) return
    for (let i = 0; i < this.all.length; i++) {
      const o = this.all[i]; if (!o.on) continue
      o.a.copy(o.b); o.qa.copy(o.qb); o.t += h
      const p = o.b, dx = p.x - x, r = 0.62 * size
      if (p.y < -6 || Math.abs(p.x - x) > 30 || (this.o.life && o.t > this.o.life)) { this.off(i); continue }
      if (Math.abs(dx) < r && Math.abs(p.z) < r * 1.1 && p.y < y + r && p.y > y - r * 1.4 && !o.body.isSleeping() || (Math.abs(vx) > 2 && Math.abs(dx) < r && Math.abs(p.z) < r)) {
        const f = Math.max(2.5, Math.abs(vx)) * (0.8 + size * 0.4)
        o.body.setLinvel({ x: vx * 0.9 + Math.sign(dx || 1) * f * 0.4, y: rnd(0.35, 0.9) * f, z: (Math.sign(p.z) || (Math.random() < 0.5 ? -1 : 1)) * f * rnd(0.3, 0.8) }, true); o.body.setAngvel({ x: rnd(-9, 9), y: rnd(-9, 9), z: rnd(-9, 9) }, true)
      }
    }
  }
  after() { for (const o of this.all) if (o.on && !o.body.isSleeping()) { const p = o.body.translation(), r = o.body.rotation(); o.b.set(p.x, p.y, p.z); o.qb.set(r.x, r.y, r.z, r.w) } }
  draw(k: number, dt: number) {
    if (!this.live) return
    const far = view.vw / 2 + 2
    for (let i = 0; i < this.all.length; i++) {
      const o = this.all[i]; if (!o.on) continue
      if (o.s < 1) o.s = Math.min(1, o.s + dt * 6)
      if (Math.abs(o.b.x - view.x) > far) { for (const m of this.meshes) m.setMatrixAt(i, NONE); continue }
      V.lerpVectors(o.a, o.b, k); Q.slerpQuaternions(o.qa, o.qb, k); M.compose(V, Q, S.setScalar(this.scale * o.s)); for (const m of this.meshes) m.setMatrixAt(i, M)
    }
    for (const m of this.meshes) m.instanceMatrix.needsUpdate = true
  }
  /** Follows the light of the room it is in. */
  light(room: string) { if (room === this.room) return; this.room = room; const e = roomEnv(room); if (e) for (const m of this.meshes) (m.material as THREE.MeshStandardMaterial).envMap = e }
}
/** Something round and plain (foam, bubbles, boba). */
export function balls(room: string, n: number, color: string, o: FlockOpts & { rough?: number; clear?: number }) {
  const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.IcosahedronGeometry(o.r, 2), plain(room, { color, roughness: o.rough ?? 0.2, transparent: !!o.clear, opacity: o.clear ?? 1 })))
  return new Flock(g, room, n, o)
}
/** Users. Every company had some, and they all share these. */
let crowd: Promise<Flock> | null = null
export async function people(room: string) { const f = await (crowd ??= Flock.of('pawn', room, coarse ? 60 : 130, { r: 0.2, h: 0.22, mass: 0.08, bounce: 0.35, slip: 0.25, shadow: !coarse, life: 26, tones: ['#ffffff', '#ff9c8f', '#ffffff', '#8fd0ff', '#ffe08a', '#ffffff', '#a8f0a0', '#e0a8ff'] })); f.light(room); return f }
