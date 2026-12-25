// Real tumbling for loose things: boxes, letters, phones, boulders. The runner and the first ostriches kick them about; nothing here can stop him.
import * as THREE from 'three'
import RAPIER from '@dimforge/rapier3d'
import * as glue from '@dimforge/rapier3d/rapier_wasm3d_bg.js'
import wasm from '@dimforge/rapier3d/rapier_wasm3d_bg.wasm?url'
import { view } from './gfx'
import { abs, clamp, rand } from './util'

let W: RAPIER.World | null = null, ground: RAPIER.RigidBody | null = null
const feet: { b: RAPIER.RigidBody; x: number }[] = [], KICK = 0x0002_0001, LOOSE = 0x0001_0003
export async function initPhysics() {
  const deps = { './rapier_wasm3d_bg.js': glue as WebAssembly.ModuleImports }
  const { instance } = await WebAssembly.instantiateStreaming(fetch(wasm), deps).catch(async () => WebAssembly.instantiate(await (await fetch(wasm)).arrayBuffer(), deps))
  glue.__wbg_set_wasm(instance.exports); W = new RAPIER.World({ x: 0, y: -30, z: 0 }); W.timestep = 1 / 60
  ground = W.createRigidBody(RAPIER.RigidBodyDesc.fixed()); W.createCollider(RAPIER.ColliderDesc.cuboid(4000, 1, 30).setTranslation(0, -1, 0).setFriction(0.8), ground)
  for (let i = 0; i < 9; i++) { const b = W.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(0, -50, 0)); W.createCollider(RAPIER.ColliderDesc.capsule(i ? 0.6 : 0.34, i ? 0.4 : 0.32).setTranslation(0, i ? 1 : 0.68, 0).setCollisionGroups(KICK).setRestitution(0.4), b); feet.push({ b, x: 0 }) }
  // the browser finishes building it when it is used for the first time (40 ms): that happens now, with two boxes that fall on each other, and not when the first one is kicked
  const two = [0.4, 1.3].map((y) => { const b = W!.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0.2, y, 0)); W!.createCollider(RAPIER.ColliderDesc.cuboid(0.4, 0.4, 0.4).setCollisionGroups(LOOSE), b); return b }); feet[0].b.setNextKinematicTranslation({ x: 0, y: 0, z: 0 }); for (let i = 0; i < 40; i++) W.step(); two.forEach((b) => W!.removeRigidBody(b)); feet[0].b.setTranslation({ x: 0, y: -60, z: 0 }, false)
}
export class Loose {
  b: RAPIER.RigidBody; private c: RAPIER.Collider; private from: number; private v = 0; hit?: (v: number) => void; dead = false
  constructor(public o: THREE.Object3D, half: number[], k: { mass?: number; ball?: boolean; asleep?: boolean; bounce?: number; slip?: number; lift?: number } = {}) {
    const p = o.position, q = o.quaternion; this.b = W!.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(p.x, p.y, p.z).setRotation({ x: q.x, y: q.y, z: q.z, w: q.w }).setLinearDamping(0.12).setAngularDamping(0.4))
    const c = (k.ball ? RAPIER.ColliderDesc.ball(half[0]) : RAPIER.ColliderDesc.cuboid(half[0], half[1], half[2])).setTranslation(0, k.lift ?? half[1], 0).setCollisionGroups(LOOSE).setDensity(k.mass ?? 1).setRestitution(k.bounce ?? 0.25).setFriction(k.slip ?? 0.6); this.c = W!.createCollider(c, this.b); this.from = p.x; if (k.asleep !== false) this.b.sleep(); all.add(this)
  }
  push(x: number, y: number, z = 0, spin = 3) { this.b.wakeUp(); this.b.setLinvel({ x, y, z }, true); this.b.setAngvel({ x: rand(-spin, spin), y: rand(-spin, spin), z: rand(-spin, spin) }, true) }
  sync() { if (this.b.isSleeping()) return; const p = this.b.translation(), q = this.b.rotation(), l = this.b.linvel(), v = Math.hypot(l.x, l.y, l.z); this.o.position.set(p.x, p.y, p.z); this.o.quaternion.set(q.x, q.y, q.z, q.w); if (p.x - this.from > 9) { this.from = 1e9; this.c.setCollisionGroups(0x0001_0001) } /* kicked far enough: nobody pushes it to the end of the world */ if (this.v - v > 2.5) this.hit?.(this.v); this.v = v; if (p.y < -25 || abs(p.x - view.x) > 45) this.drop() }
  drop() { if (this.dead) return; this.dead = true; all.delete(this); W?.removeRigidBody(this.b) }
}
const all = new Set<Loose>(); let acc = 0
export const phys = {
  get ready() { return !!W }, all,
  /** Is there a floor at y = 0? */
  floor(on: boolean) { ground?.setTranslation({ x: 0, y: on ? 0 : -400, z: 0 }, true) },
  /** Something that stands still and can be hit. */
  solid(x: number, y: number, z: number, hx: number, hy: number, hz: number) { if (!W) return null; const b = W.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(x, y, z)); W.createCollider(RAPIER.ColliderDesc.cuboid(hx, hy, hz), b); return b },
  gone(b: RAPIER.RigidBody | null) { if (b) W?.removeRigidBody(b) },
  step(dt: number, who: { x: number; y: number; on: boolean }[]) {
    if (!W || !all.size) return
    for (let i = 0; i < feet.length; i++) { const w = who[i], f = feet[i]; if (w?.on) { const far = abs(w.x - f.x) > 2.5; if (far) f.b.setTranslation({ x: w.x, y: w.y, z: 0 }, true); f.b.setNextKinematicTranslation({ x: w.x, y: w.y, z: i ? ((i * 0.73) % 1.9) - 0.95 : 0 }); f.x = w.x } else { f.b.setTranslation({ x: 0, y: -60, z: 0 }, false); f.x = 1e6 } }
    acc = clamp(acc + dt, 0, 0.05); while (acc >= 1 / 60) { W.step(); acc -= 1 / 60 } for (const l of [...all]) l.sync()
  },
  clear() { for (const l of [...all]) l.drop() },
}
