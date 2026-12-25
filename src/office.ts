// Two in the morning. He eats noodles. The door opens.
import * as THREE from 'three'
import { Actor } from './actor'
import { fx } from './fx'
import { base, scene, view } from './gfx'
import { Ramen } from './ramen'
import type { Runner } from './runner'
import { sound } from './sound'
import type { Herd } from './species'
import { drawn, SERIF } from './print'
import { faces, printed, World } from './world'
import { zoo } from './zoo'
import { clamp, damp, lerp, max, min, rand, sin, ss } from './util'

const V = THREE.Vector3, BIG = 1.5, OWN = 1.12
export class Office {
  world: World; chair!: THREE.Object3D; private door?: THREE.Object3D; private sash: THREE.Object3D[] = []; private dv = 0; private da = 0; zoom = 1; private janet = new Actor('ostrich'); private others: { a: Actor; go: number; t: number; x: number; z: number }[] = []; private step = 0; private at = 0; t = 0; done: (() => void) | null = null; private bowl = new Ramen(); private glance = 3; end = false; back = false
  constructor(public r: Runner, m: ConstructorParameters<typeof World>[1]) { this.world = new World('office', m) }
  async load() {
    const W = this.world; await W.load(); await this.bowl.load(W.env); W.lay(0, 1); W.gain(1.3); this.chair = W.piece('chair'); this.chair.position.set(2, 0, 0); scene.add(this.chair); zoo.need('david')
    const P = (W.info.strip as { points?: Record<string, number[]> }).points; const hang = (n: string) => { if (!W.has(n) || !P?.[n]) return undefined; const o = W.piece(n); o.position.set(...(P[n] as [number, number, number])); W.root.add(o); return o }; this.door = hang('door'); for (const n of ['sash_l', 'sash_r']) { const o = hang(n); if (o) this.sash.push(o) }
    const page = drawn('laptop', 512, 330, (c) => { c.fillStyle = '#dfe6ea'; c.fillRect(0, 0, 512, 330); c.fillStyle = '#fffdf6'; c.fillRect(96, 18, 320, 312); c.fillStyle = '#2b2420'; c.textAlign = 'center'; c.font = `800 46px ${SERIF}`; c.fillText('David Yen', 256, 78); c.fillRect(120, 94, 272, 3); for (let i = 0; i < 9; i++) { c.globalAlpha = i % 3 ? 0.35 : 0.8; c.fillRect(120, 116 + i * 24, i % 3 ? 272 - ((i * 53) % 90) : 120, 9) } c.globalAlpha = 1 }); for (const l of W.laid) for (const f of faces(l.o, 'screen')) f.material = printed(page, 1.05)
    /* where the ceiling is cut, the moon would shine on it */ const beam = new THREE.Mesh(new THREE.PlaneGeometry(46, 0.3), printed(drawn('beam', 1024, 16, (c) => { c.fillStyle = '#3a2317'; c.fillRect(0, 0, 1024, 16); c.fillStyle = '#4b2f1f'; c.fillRect(0, 0, 1024, 4); c.fillStyle = '#24140d'; c.fillRect(0, 13, 1024, 3) }), 0.8)); beam.position.set(0, 4.68, 4.3); W.root.add(beam)
    this.sit()
  }
  hide() { this.world.show(false); this.chair.visible = false; this.bowl.hide(); this.r.a.hands = [null, null]; this.r.a.pitch = 0; this.r.a.scale = OWN; this.r.a.perch = false }
  /** Back in the chair. */
  sit(again = false) {
    const a = this.r.a; this.world.show(true); this.chair.visible = true; this.chair.position.set(2, 0, 0); (this.chair.getObjectByName('seat') ?? this.chair).rotation.y = 0; this.r.state = 'off'; this.back = again; this.step = 0; this.t = 0; this.da = this.dv = 0; this.zoom = this.near(); a.scale = BIG; this.others = Array.from({ length: 9 }, (_, i) => { const o = new Actor('ostrich'); o.scale = rand(0.85, 1.05); o.x = -5.35 + (i % 3) * 0.75 + rand(-0.12, 0.12); o.z = -5.3 - ((i / 3) | 0) * 1.1; o.mood(i % 3 ? 'eager' : 'joy'); o.yaw = 0.75; o.hold = i % 2 ? 'R' : ''; o.look = a.headAt; o.mode = 'stand'; return { a: o, go: 9, t: 0, x: o.x, z: o.z } }); Object.assign(this.janet, { x: -5.2, y: 0, z: -5.6, yaw: 0.9, mode: 'stand', speed: 0, reachOut: 0, scale: 1.06 }); this.janet.mood('eager')
    Object.assign(a, { x: 2, y: (this.world.size('chair')?.top ?? 1.05), z: 0.3, perch: true, mode: 'sit', speed: 0, vy: 0, yaw: -0.25, hold: '', spin: 0, slope: 0, panic: 0, flat: 1, flap: 0, bow: 0, dir: 1 }); a.hook = null; a.mood('sleepy'); a.look = new V(1.6, 1.2, 5); a.settle(); this.bowl.take()
  }
  /** Where the camera stands for the title. */
  frame() { return view.tall ? 1.9 : 0.35 }
  /** The room is 6.7 m high in the picture, from the edge of the floor to the edge of the ceiling. Upright, only its long neck comes in. */
  private fit(z: number) { return min(z, 6.75 / base()) }
  private near() { return view.tall ? (this.back ? 0.66 : min(0.84, 8.2 / base())) : this.back ? 0.95 : 0.84 }
  /** How far the floor moves up in the picture. */
  get rise() { const g = view.ground - view.rise, low = view.tall || view.aspect < 1.8; return this.back ? (view.tall ? 0.1 : 0.12) : this.step >= 1 && low ? 0.19 - g : view.tall ? 0.25 - g : 0 }
  start(done: () => void) { this.done = done; this.step = 1; this.at = this.t; const a = this.r.a; sound.hit('door', { x: max(-4.6, view.x - view.w * 0.55) /* upright it stands outside the picture */ }); sound.say('hi', { over: true }); a.face('shock', 3); a.mood('shock'); a.look = this.janet.headAt; a.thump(-2) }
  /** Not before she has asked: whoever taps twice would never hear why he runs. */
  skip() { if (this.done && this.step > 1) { const d = this.done; this.done = null; d() } }
  update(dt: number, t: number) {
    this.t += dt; const a = this.r.a, j = this.janet, s = this.t - this.at; let cam = this.frame()
    if (this.back && this.step === 0) { // it starts all over again
      const w = this.t; if (w - dt <= 1.4 && w > 1.4) { sound.say('noodles', { over: true }); a.face('sad', 3); a.look = new V(1.95, 1.2, 2) } if (w > 5 && w - dt <= 5) { sound.hit('door', { x: max(-4.6, view.x - view.w * 0.55) /* upright it stands outside the picture */ }); sound.say('hi2', { over: true }); a.face('shock', 4); a.look = j.headAt; a.thump(-2) }
      if (w > 5) { const s2 = w - 5, k = ss(0.05, 0.6, s2); this.kick(dt); this.zoom = lerp(this.near(), this.back && view.tall ? 0.66 : this.fit(1), ss(0, 0.7, s2)); j.x = lerp(-5.2, view.tall ? -1.15 : -3.3, k); j.z = lerp(-5.6, -1.5, k); j.look = a.headAt; j.reachOut = 1.5 * ss(0.15, 0.9, s2) * (1 - ss(5, 6, s2)); if (sound.speaking?.who === 'janet') j.talk(0.1); cam += (view.tall ? -0.8 : -0.9) * ss(0.1, 0.8, s2); if (s2 > 4) a.mood('sleepy') } if (sound.speaking?.who === 'david') a.talk(0.1)
    } else if (this.step === 0) { this.zoom = this.near(); if ((this.glance -= dt) < 0) { this.glance = rand(2.5, 5); a.look = this.bowl.busy ? null : new V(rand(-1, 3), rand(0.8, 2), 6) } }
    if (this.step === 1) { // a very long neck comes in
      const k = ss(0.05, 0.6, s); this.kick(dt); this.zoom = lerp(this.near(), this.fit(1), ss(0, 0.6, s)); j.x = lerp(-5.2, view.tall ? -1.15 : -3.3, k); j.z = lerp(-5.6, -1.5, k); j.look = a.headAt; j.reachOut = 1.5 * ss(0.15, 0.9, s); if (sound.speaking?.who === 'janet') j.talk(0.1); cam += view.tall ? -0.8 * ss(0.1, 0.7, s) : -0.9 * ss(0.1, 0.8, s)
      if (s > 0.25) this.bowl.drop(a)
      if (s > 2.35 && (sound.speaking?.id !== 'hi' || s > 4.2)) { this.step = 2; this.at = this.t; sound.say('nope', { over: true }); a.look = new V(4, 2, 6); a.face('scared', 2) }
    } else if (this.step === 2) { // nope
      cam += (view.tall ? -0.8 : -0.9) * (1 - ss(0, 0.5, s)); if (sound.speaking?.who === 'david') a.talk(0.1); j.reachOut = damp(j.reachOut, 0.4, 3, dt)
      if (s > 0.75) { this.step = 3; this.at = this.t; a.mode = 'air'; a.vy = 6; a.yaw = 1.1; sound.hit('jump'); sound.hit('chairroll', { v: 0.6 }); this.others.forEach((o, i) => { o.go = 0.35 + i * 0.16; o.a.speed = 7; o.a.mode = 'run'; o.a.mood('joy') }) }
    } else if (this.step === 3) { // out of the window
      cam += view.tall ? 2.4 * ss(0, 0.75, s) : 1.2 * ss(0.1, 1, s); const c = this.chair.getObjectByName('seat') ?? this.chair; c.rotation.y += dt * 14 * Math.exp(-s * 1.2); this.chair.position.set(2 - 2 * ss(0.05, 0.95, s), 0, 2.6 * ss(0.05, 0.8, s)) // it rolls out of everybody's way, towards us
      a.scale = lerp(BIG, OWN, ss(0.6, 1.35, s)); /* while he flies away from us: nobody sees him shrink */ this.kick(dt)
      if (s < 0.3) { const u = s / 0.3; a.x = lerp(2, 3.1, u); a.y = 1.05 * (1 - u) + 1.4 * u * (1 - u); a.z = lerp(0.3, -0.6, u); a.vy = 4 - 14 * u } else if (s < 0.62) { a.mode = 'run'; a.vy = 0; a.y = 0; const u = (s - 0.3) / 0.32; a.x = lerp(3.1, 3.7, u); a.z = lerp(-0.6, -1.6, u); a.speed = 8; a.yaw = 1.9 } else { const u = clamp((s - 0.62) / 0.75); a.mode = 'air'; a.x = lerp(3.7, 4.9, u); a.z = lerp(-1.6, -7, u); a.y = 9.2 * u * (1 - u) - 1.6 * u; a.vy = 6 - 16 * u; a.yaw = 2.5; if (s - dt < 0.62) { sound.hit('window', { x: 4.4 }); sound.hit('whoosh'); sound.bark('whee'); fx.burst('sheet', 3.8, 1.4, 14, { vx: 2, vy: 4, z: -1.6 }) } }
      j.mode = 'run'; j.speed = 7; const q = clamp((s - 0.1) / 1.5); path(j, q, view.tall ? -1.15 : -3.3, -1.5); if (s > 1.0 && s - dt <= 1.0) sound.say('fifteen', { over: true }); if (sound.speaking?.who === 'janet') j.talk(0.1)
      for (const o of this.others) { const u = clamp((s - o.go) / 1.5); if (u > 0) path(o.a, u, o.x, o.z); o.t = u; o.a.update(dt) }
      if (Math.random() < dt * 4) sound.hit('squawk', { v: 0.5 })
      if (s > 2.15) this.skip()
    }
    if (this.step && this.step < 3 || this.back && this.t > 5) for (const o of this.others) o.a.update(dt)
    if (this.door) this.door.rotation.y = -this.da; this.sash.forEach((o, i) => { const open = this.step === 3 && this.t - this.at > 0.6 ? 1 + 0.25 * Math.exp(-3 * (this.t - this.at - 0.6)) * sin((this.t - this.at) * 22) : 0.62; o.rotation.y = damp(o.rotation.y, (i ? 1 : -1) * 1.95 * open, 14, dt) })
    view.x = damp(view.x, cam, view.tall && this.step === 3 ? 9 : 5, dt); view.y = damp(view.y, 0, 5, dt); a.update(dt); this.bowl.update(a, dt, !this.back && this.step === 0); j.update(dt); this.world.see(view.x, view.y, view.w / 2); void t; void sin
  }
  /** The door flies open, and comes back a little. */
  private kick(dt: number) { this.dv += ((1.9 - this.da) * 130 - this.dv * 7) * dt; this.da += this.dv * dt; if (this.da > 2.05) { this.da = 2.05; this.dv *= -0.45 } }
  draw() { zoo.draw(this.r.a) }
  birds(h: Herd) { if (this.step >= 1 || (this.back && this.t > 5)) this.janet.write(h); if (this.step >= 1 || (this.back && this.t > 5)) for (const o of this.others) if (o.t < 1) o.a.write(h) }
}
/** From the door round the chair to the window, everybody. */
function path(a: Actor, u: number, x0: number, z0: number) { a.x = u < 0.35 ? lerp(x0, -2.6, u / 0.35) : lerp(-2.6, 4.4, (u - 0.35) / 0.65); a.z = u < 0.35 ? lerp(z0, 0.4, u / 0.35) : lerp(0.4, -3.4, clamp((u - 0.7) / 0.3)) + 0.5 * sin((u - 0.35) * 9 + a.scale * 40) * ss(0.35, 0.45, u); a.y = u > 0.88 ? 1.2 * sin(((u - 0.88) / 0.12) * 1.57) : 0; a.yaw = u < 0.3 ? 0.4 : u > 0.75 ? 2.1 : 1.1; a.vy = u > 0.88 ? 3 : 0; if (u > 0.88) a.mode = 'air' }
