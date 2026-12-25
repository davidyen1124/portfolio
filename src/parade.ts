// After hours: the page was lying on his desk the whole time. Ten wagons roll past the keyboard, one for everything he made lately.
import * as THREE from 'three'
import { Actor } from './actor'
import { Crowd } from './crowd'
import { PROJECTS } from './cv.mjs'
import { fx, type FxName } from './fx'
import { picture, scene, view } from './gfx'
import { mood } from './paint'
import type { Runner } from './runner'
import { sound } from './sound'
import { B } from './species'
import { STOPS } from './stops'
import { warm } from './warm'
import { World, faces, printed } from './world'
import { zoo } from './zoo'
import { abs, clamp, cos, damp, max, min, PI, rand, sin, ss } from './util'

const GAP = 12.5, V = 1.5, V3 = THREE.Vector3
interface Float { x: number; o: THREE.Group; wheels: THREE.Object3D[]; cast: Actor[]; act: (t: number, dt: number, near: boolean) => void; hop: number }
const M = new THREE.Matrix4(), QQ = new THREE.Quaternion(), E = new THREE.Euler(), one = new V3(1, 1, 1)
const thing = (k: string, x: number, y: number, z: number, spin = 0, s = 1) => zoo.thing(k, M.compose(new V3(x, y, z), QQ.setFromEuler(E.set(0, 0, spin)), one.setScalar(s)))
export class Parade {
  world = new World('desk', STOPS[STOPS.length - 1].mood); root = new THREE.Group(); floats: Float[] = []; i = 0; private from = 0; private u = 1; private d = 0; private t = 0; private crowd!: Crowd; private top = 0.8; private fire = 0
  constructor(public r: Runner) {}
  async load() {
    const W = this.world; await W.load(); W.lay(-40, 250); this.top = W.size('wagon').top ?? 0.8; const top = this.top; scene.add(this.root)
    const pics = await Promise.all(PROJECTS.map((p) => picture(`art/p/${p.id}.webp`, true, true)))
    PROJECTS.forEach((p, i) => {
      const x = i * GAP, o = new THREE.Group(), w = W.piece('wagon'), f = W.piece('frame'); o.position.x = x; w.position.set(0, 0, 0); f.position.set(-0.5, top + 0.35, -0.7); f.rotation.x = -0.04; f.scale.setScalar(1.12); for (const m of faces(f, 'print')) { m.material = printed(pics[i], 1.02); m.receiveShadow = false } o.add(w, f); this.root.add(o)
      const wheels: THREE.Object3D[] = []; for (let k = 0; k < 4; k++) { const q = w.getObjectByName('w' + k); if (q) wheels.push(q) } const F: Float = { x, o, wheels, cast: [], act: () => {}, hop: 0 }; this.floats.push(F)
      for (const [dx, dz] of [[4.1, -0.5], [5, 0.55]]) { const a = this.add(F, 'ostrich', dx, 0, dz); a.mode = 'run'; a.speed = V; a.yaw = PI / 2 - 0.62; a.scale = rand(0.86, 0.98); a.mood(dx > 4.5 ? 'joy' : 'happy') }
      ;(ACTS[p.id] ?? (() => {}))(F, this, top)
    })
    this.crowd = new Crowd(420, 'ostrich', (i) => [-40 + i * 0.7 + rand(-0.3, 0.3), 0, -3.6 - (i % 3) * 0.8, rand(0.95, 1.1)]); W.root.add(this.crowd.mesh); await Promise.all([warm(W.root), warm(this.root)])
  }
  add(f: Float, kind: string, dx: number, y: number, dz: number, o: Partial<Actor> = {}) { zoo.need(kind); const a = new Actor(kind); a.mode = 'stand'; a.speed = 0; a.yaw = -0.1; Object.assign(a, { x: f.x + dx, y, z: dz }, o); f.cast.push(a); return a }
  start() {
    this.world.show(true); mood(STOPS[STOPS.length - 1].mood, true); this.i = 0; this.u = 1; const a = this.r.a; this.r.state = 'off'; Object.assign(a, { mode: 'stand', hold: '', speed: 0, vy: 0, spin: 0, pitch: 0, bow: 0, panic: 0, flat: 1, dir: 1, yaw: 0.3, y: this.top, z: 0.45, x: this.spot(0) }); a.look = null; a.mood('joy'); a.settle(); view.x = this.focusX(); view.zoom = 1; this.aim(1)
  }
  private spot(i: number) { return this.floats[i].x + 1.75 }
  private focusX() { return this.floats[this.i].x + (view.tall ? 0.6 : 0.8) }
  /** On to wagon i, in one jump. */
  to(i: number) { if (i === this.i || i < 0 || i >= this.floats.length) return false; this.from = this.r.a.x; this.i = i; this.u = 0; sound.hit('jump'); if (Math.random() < 0.6) sound.bark(i > 0 ? 'whee' : 'hup'); return true }
  private aim(k: number, dt = 1) { const b = view.h / view.zoom, z = view.tall ? max(1, 6.8 / (b * view.aspect)) : 1.02; view.x = k === 1 ? this.focusX() : damp(view.x, this.focusX(), k, dt); view.zoom = k === 1 ? z : damp(view.zoom, z, 4, dt); view.y = 0; view.rise = view.tall ? 0.15 : 0.19 }
  update(dt: number) {
    this.t += dt; this.d += V * dt; const t = this.t, a = this.r.a, L = 2 * this.world.info.strip.len, off = -(this.d % L); this.world.root.position.x = off; this.world.see(view.x - off, view.y, view.w / 2); this.aim(4.5, dt)
    if (this.u < 1) { this.u = min(1, this.u + dt / 0.62); const u = this.u, x1 = this.spot(this.i); a.x = this.from + (x1 - this.from) * u; a.y = this.top + 4 * 1.7 * u * (1 - u); a.vy = 11 * (1 - 2 * u); a.mode = 'air'; a.dir = x1 > this.from ? 1 : -1; a.yaw = a.dir > 0 ? 1.1 : -1.1; if (this.u >= 1) { a.mode = 'stand'; a.y = this.top; a.vy = 0; a.yaw = 0.3; a.dir = 1; a.thump(3); sound.hit('landwood'); this.floats[this.i].hop = 1; fx.burst('confetti', a.x - 1, 3.4, 26, { vy: 4, spread: 5 }) } }
    a.hands[0] = this.u >= 1 && sound.speaking?.who === 'david' ? new V3(a.x - 0.7, a.y + 1.25 + 0.05 * sin(t * 9), a.z + 0.25) : null; if (sound.speaking?.who === 'david') a.talk(0.12); a.update(dt)
    for (const f of this.floats) { const near = abs(f.x - view.x) < view.w * 0.6 + 6; f.o.visible = near; if (!near) continue; f.hop = damp(f.hop, 0, 5, dt); const y = 0.025 * abs(sin(t * 5.2 + f.x)) - 0.1 * f.hop * abs(sin(t * 20)); f.o.position.y = y; f.o.rotation.z = 0.008 * sin(t * 3 + f.x); for (const w of f.wheels) w.rotation.z = -this.d / 0.42; f.act(t, dt, f === this.floats[this.i]); for (const c of f.cast) c.update(dt) }
    this.fire -= dt; if (this.fire < 0) { this.fire = rand(0.5, 1.3); fx.burst('confetti', view.x + rand(-0.5, 0.5) * view.w, 5.5, 12, { vy: 1, spread: 3 }); if (Math.random() < 0.2) sound.hit('partyhorn', { v: 0.35 }) }
  }
  draw() { for (const f of this.floats) if (f.o.visible) for (const c of f.cast) zoo.draw(c) }
  drop() { this.world.drop(); scene.remove(this.root); this.r.a.hands[0] = null }
}
/** Goes up and down again: a hop from t0 on that takes T. */
const hop = (t: number, T = 0.5, h = 0.6) => { const u = clamp(t / T); return 4 * h * u * (1 - u) }
const bang = (k: FxName, x: number, y: number, n: number, o = {}) => fx.burst(k, x, y, n, o)
const ACTS: Record<string, (f: Float, p: Parade, y: number) => void> = {
  // rush hour: everybody leans together. One of them eats.
  mrt: (f, p, y) => { const c = [p.add(f, 'hippo', -1.9, y, 0.35, { scale: 0.8 }), p.add(f, 'owl', -0.95, y, 0.6, { hold: 'R' }), p.add(f, 'goat', 0, y, 0.55, { hold: 'R', scale: 0.95 }), p.add(f, 'moose', 0.75, y, -0.1, { scale: 0.92, yaw: -0.5 })]; let was = 0; f.act = (t, dt) => { const k = sin(t * 1.5) ** 3; c.forEach((a, i) => { a.roll = 0.3 * k * (i === 3 ? 0.3 : 1) }); if (k * was < 0) { c[1].thump(2); c[0].thump(2) } was = k; if (Math.random() < dt * 1.2) c[2].talk(0.5); c[3].look = c[2].headAt; c[2].look = c[3].headAt; c[3].mood('angry'); c[2].mood('smug') } },
  // the driver is late
  bus: (f, p, y) => { const c = [0, 1, 2, 3].map((i) => p.add(f, ['frog', 'hippo', 'owl', 'goat'][i], -2 + i * 0.85, y, 0.45 - (i % 2) * 0.5, { scale: i === 1 ? 0.75 : 1 })); let n = 0; f.act = (t, dt, near) => { n -= dt; if (n < 0) { n = rand(1.3, 2.4); const s = Math.random() < 0.5 ? 1 : -1; for (const a of c) { a.thump(3); a.face('shock', 0.7); (a as Actor & { k: number }).k = s } if (near) sound.hit('horn', { v: 0.2 }); f.hop = 1 } for (const a of c) { const q = a as Actor & { k?: number }; q.k = damp(q.k ?? 0, 0, 3, dt); a.roll = 0.8 * q.k; a.pitch = 0.3 * abs(q.k) } } },
  // she pushes it off. She always pushes it off.
  momo: (f, p, y) => { const c = p.add(f, 'cat', -0.7, y, 0.6, { scale: 1.35, yaw: 0.7 }); let s = 0, b = 0.6, by = 0, v = 0; f.act = (t, dt, near) => { s += dt; c.mood(s < 1.6 ? 'smug' : 'calm'); if (s > 1 && s < 1.7) { c.hands[1] = new V3(f.x - 0.2 + ss(1, 1.6, s) * 1.1, y + 0.3, 0.7); b = max(b, 0.25 + ss(1, 1.6, s) * 1.1) } else c.hands[1] = null; if (b > 1.2) { v += 14 * dt; by -= v * dt; b += 0.8 * dt } if (s > 3.2) { s = 0; b = 0.6; by = 0; v = 0; if (near && Math.random() < 0.5) sound.hit('meow', { v: 0.5 }) } c.look = new V3(f.x + b, y + by, 0.8); thing('egg', f.x + b, y + by, 0.75, -b * 4, 1.4) } },
  // night shift
  rave: (f, p, y) => { const c = p.add(f, 'cat', -0.6, y, 0.6, { scale: 1.35, glasses: true, mode: 'dance' }), g = [p.add(f, 'owl', -2, y, 0.3, { mode: 'dance' }), p.add(f, 'frog', 0.6, y, 0.3, { mode: 'dance' })]; c.mood('smug'); for (const a of g) a.mood('joy'); let n = 0; const HEX = ['#ff2f8a', '#31e0ff', '#ffe135', '#9a5bff']; f.act = (t, dt) => { n -= dt; if (n < 0) { n = 0.4; const h = HEX[(t * 2.5) & 3]; for (const a of [c, ...g]) a.flash(h, 0.5); bang('star', f.x + rand(-2, 1.5), y + rand(1.6, 2.6), 1) } } },
  // one seat
  flop: (f, p, y) => { const a = p.add(f, 'hippo', -1.9, y, 0.5, { scale: 0.85, yaw: 1.1 }), b = p.add(f, 'goat', 0.3, y, 0.5, { yaw: -1.1, scale: 1.05 }); a.mood('angry'); b.mood('angry'); a.look = b.headAt; b.look = a.headAt; let s = 0; f.act = (_, dt, near) => { s += dt; const u = clamp(s / 0.45), back = ss(0.75, 1.5, s), k = u * (1 - back); a.x = f.x - 1.9 + 0.62 * k; b.x = f.x + 0.3 - 0.62 * k; a.y = y + hop(s, 0.45, 0.35); b.y = y + hop(s, 0.45, 0.5) + hop(s - 0.45, 0.6, 0.9); b.mode = s > 0.45 && s < 1.05 ? 'tumble' : 'stand'; b.spin = s > 0.45 && s < 1.05 ? -((s - 0.45) / 0.6) * 2 * PI : 0; if (s >= 0.45 && s - dt < 0.45) { a.thump(5); a.face('shout', 0.6); b.face('dizzy', 1.2); bang('star', f.x - 0.8, y + 1.2, 7, { vy: 4 }); if (near) sound.hit('bump', { v: 0.6 }) } if (s > 2.2) s = 0 } },
  // too many
  egg: (f, p, y) => { const c = p.add(f, 'santa', -0.4, y, 0.45, { yaw: 0.1 }); let n = 0; const e: { x: number; y: number; vx: number; vy: number; z: number; r: number }[] = []; f.act = (t, dt, near) => { n -= dt; if (n < 0 && e.length < 9) { n = 0.42; e.push({ x: -0.4 + rand(-0.25, 0.25), y: 2.6 + rand(0, 0.4), vx: rand(-1.2, 1.2), vy: 0, z: 0.8, r: rand(6) }) } c.mood(sin(t * 2) > 0 ? 'shock' : 'dizzy'); c.pitch = -0.2 + 0.1 * sin(t * 7); for (const q of [...e]) { q.vy -= 9 * dt; q.y += q.vy * dt; q.x += q.vx * dt; q.r -= q.vx * dt * 5; if (q.y < 1.15 && q.vy < 0 && abs(q.x + 0.4) < 0.42 && q.y > 0.9) { q.vy = rand(2.5, 3.6); q.vx = rand(-1.8, 1.8); c.thump(2.5); if (near) sound.hit('pop', { v: 0.25 }) } else if (q.y < 0 && abs(q.x) < 2.4 && q.vy < 0) { q.y = 0; q.vy = abs(q.vy) > 1.5 ? -q.vy * 0.4 : 0; q.vx *= 0.8 } if (q.y < -2.5 || (q.y === 0 && abs(q.vx) < 0.12)) e.splice(e.indexOf(q), 1); thing('egg', f.x + q.x, y + q.y, q.z, q.r, 1.15) } } },
  // he reads the menu last
  pig: (f, p, y) => { const c = p.add(f, 'pig', -0.6, y, 0.55, { hold: 'R', scale: 1.12 }), g = p.add(f, 'moose', 0.75, y, -0.15, { yaw: -0.8, scale: 0.9 }); c.mood('joy'); g.mood('scared'); g.look = c.headAt; let n = 0; f.act = (t, dt) => { c.roll = 0.1 * sin(t * 4); n -= dt; if (n < 0) { n = 0.7; bang('steam', f.x - 0.25, y + 1.1, 1, { vy: 0.7, s: 0.4 }); c.thump(-2) } } },
  // they got out
  rice: (f, p, y) => { const c = [0, 1, 2, 3, 4, 5, 6].map((i) => p.add(f, 'ball', 0, y, 0.6, { scale: 0.92 + (i % 3) * 0.12, mode: 'run', speed: 3 })); c.forEach((a, i) => a.mood((['joy', 'scream', 'eager'] as const)[i % 3])); f.act = (t) => c.forEach((a, i) => { const u = t * 0.32 + i / 7, k = (u % 1) * 2, r = k < 1; a.x = f.x - 2.1 + 3.4 * (r ? k : 2 - k); a.z = r ? 0.85 : 0.2; a.yaw = r ? 1 : -1; a.dir = r ? 1 : -1; a.y = y + 0.5 * abs(sin(t * 6 + i * 2)) }) },
  // it's 14 dollars
  bar: (f, p, y) => { const c = p.add(f, 'frog', -1.7, y, 0.7, { yaw: 0.9, scale: 1.1 }), g = p.add(f, 'moose', 0.6, y, 0, { yaw: 0.6, scale: 0.95 }); let s = 0; f.act = (_, dt) => { s = (s + dt) % 4.4; const u = ss(0.4, 2.2, s) * (1 - ss(2.55, 2.8, s)); c.x = f.x - 1.7 + 1.25 * u; c.mode = s < 2.2 ? 'run' : 'stand'; c.speed = s < 2.2 && s > 0.4 ? 0.6 : 0; c.mood(s > 2.4 && s < 3.6 ? 'shock' : 'smug'); g.yaw = damp(g.yaw, s > 2.3 && s < 3.8 ? -0.8 : 0.7, 12, dt); g.look = s > 2.3 && s < 3.8 ? c.headAt : new V3(f.x + 4, 2, 3); g.mood(s > 2.3 && s < 3.8 ? 'angry' : 'calm'); if (s > 2.55 && s - dt <= 2.55) c.thump(-5) } },
  // happy birthday. Sorry
  cake: (f, p, y) => { const c = p.add(f, 'tortoise', -0.7, y, 0.6, { scale: 1.2, glasses: true }), g = [p.add(f, 'goat', -2, y, 0.2), p.add(f, 'owl', 0.6, y, 0.3)]; c.mood('sleepy'); for (const a of g) a.mood('joy'); let n = 0; f.act = (t, dt, near) => { n -= dt; g.forEach((a, i) => { a.y = y + max(0, 0.35 * sin(t * 6 + i * 2)) }); if (n < 0) { n = 1.6; bang('confetti', f.x - 0.7, y + 2.1, 10, { vy: 2, spread: 2 }); c.face('shock', 0.4); if (near) sound.hit('partyhorn', { v: 0.3 }) } } },
}
void B; void cos; void view
