// After hours: the page was lying on his desk the whole time. He jumps off it and runs on, over ten wagons, one for everything he made lately.
import * as THREE from 'three'
import { Actor } from '../actor'
import { Crowd } from '../crowd'
import { PROJECTS } from '../cv.mjs'
import { fx, type FxName } from '../fx'
import { picture, view } from '../gfx'
import { hud } from '../hud'
import { Level, type Page } from '../level'
import { drawn, fit, HAND } from '../print'
import { sound } from '../sound'
import { faces, printed } from '../world'
import { zoo } from '../zoo'
import { abs, clamp, damp, max, PI, rand, sin, ss } from '../util'

const V3 = THREE.Vector3, FIRST = 25, GAP = 16.5, N = PROJECTS.length, LAST = FIRST + (N - 1) * GAP
/** He runs along the front edge of the planks; the passengers stand behind him, the picture behind them. */
const DEEP = -1.05, CAST = -1.42
const M = new THREE.Matrix4(), QQ = new THREE.Quaternion(), E = new THREE.Euler(), P3 = new V3(), one = new V3()
const thing = (k: string, x: number, y: number, z: number, spin = 0, s = 1) => zoo.thing(k, M.compose(P3.set(x, y, z), QQ.setFromEuler(E.set(0, 0, spin)), one.setScalar(s)))
/** An egg that rolls over y: it turns around its middle, and is higher when it stands than when it lies. */
const egg = (x: number, y: number, z: number, r: number, s = 1) => { const c = 0.16 * s; thing('egg', x + sin(r) * c, y + Math.hypot(0.115 * s * sin(r), c * Math.cos(r)) - Math.cos(r) * c, z, r, s) }
interface Float { id: string; x: number; v: number; o: THREE.Group; wheels: THREE.Object3D[]; cast: Actor[]; pull: Actor[]; act: (t: number, dt: number, near: boolean) => void; hop: number; turn: number; page: Page }
export class After extends Level {
  len = LAST + 15.7 /* between the pencils and the headphones: nothing is cut in half there */; floor = 'wood' as const; speed = 5.3; calm = 1; private floats: Float[] = []; private pics: THREE.Texture[] = []; private top = 0.8
  /** He came here over the edge of the page, and has said what this is. */
  said = false
  /** A phone held sideways, and a small one: the name on the wagon stays above the words. */
  get lifted() { return innerHeight < 421 ? 0.05 : innerWidth < 701 && innerHeight < 641 ? 0.035 : 0 }
  async load() { this.pics = await Promise.all(PROJECTS.map((p) => picture(`art/p/${p.id}.webp`, true, true))) }
  make() {
    const G = this.go, W = this.world, top = (this.top = W.size('wagon').top ?? 0.8); zoo.need('egg')
    this.at(3, () => { if (!this.said) G.say('after', { over: true }) }); this.at(7, () => { if (this.said) G.say('side', { wait: 1 }) }); this.at(12, () => { for (const b of G.flock.birds.slice(0, G.flock.shown)) b.a.face('joy', 2) })
    const names = drawn('floats', 1024, 1280, (c, w) => PROJECTS.forEach((p, i) => { const [bg, ink] = [['#e8453c', '#fff6dc'], ['#ffd23d', '#2b1d17'], ['#2f6fdb', '#ffffff'], ['#ff9fb0', '#2b1d17'], ['#2fa36b', '#ffffff']][i % 5]; c.fillStyle = bg; c.fillRect(0, i * 128, w, 128); c.fillStyle = ink; fit(c, p.name, w / 2, i * 128 + 67, w * 0.88, 104, HAND) }))
    const skirt = printed(names, 1), wood = this.pics
    PROJECTS.forEach((p, i) => {
      const x = FIRST + i * GAP, o = new THREE.Group(), w = W.piece('wagon'), f = W.piece('frame'), g = new THREE.PlaneGeometry(4.1, 0.51); o.position.x = this.x0 + x; w.position.z = DEEP
      f.position.set(-0.35, top + 0.62, DEEP - 0.92); f.rotation.x = -0.04; f.scale.setScalar(1.16); for (const m of faces(f, 'print')) { m.material = printed(wood[i], 1.02); m.receiveShadow = false }
      const uv = g.attributes.uv; for (let k = 0; k < 4; k++) uv.setY(k, 1 - (i + 1 - uv.getY(k)) / 10); const n = new THREE.Mesh(g, skirt); n.position.set(0, top - 0.33, 0.52); n.rotation.x = 0.05; o.add(w, f, n); this.root.add(o)
      const wheels: THREE.Object3D[] = []; for (let k = 0; k < 4; k++) { const q = w.getObjectByName('w' + k); if (q) wheels.push(q) }
      const F: Float = { id: p.id, x: this.x0 + x, v: 0, o, wheels, cast: [], pull: [], act: () => {}, hop: 0, turn: 0, page: this.page(x - 1.5, top + 1.05, p.id) }; this.floats.push(F)
      this.plat(x - 2.45, 4.9, top, 'wood', { o, on: () => this.lands(F) }); this.wall(x - 2.45, 0.6, 0, top - 0.12, { o })
      for (const [dx, dz] of [[3.5, -0.35], [4.4, 0.25]]) { const a = this.rider(F, 'ostrich', dx, 0, dz); a.yaw = PI / 2 - 0.62; a.scale = rand(0.86, 0.98); a.mood(dx > 4 ? 'joy' : 'happy'); F.pull.push(a) }
      ACTS[p.id]?.(F, this, top)
    })
    // a tall phone sees the front of the desk
    { const m = new THREE.Mesh(new THREE.BoxGeometry(this.len + 80, 4, 0.4), new THREE.MeshBasicMaterial({ color: '#2b1409' })); m.position.set(this.x0 + this.len / 2 - 40, -2.02, 7.1); this.root.add(m) }
    // everybody they know came to look: a knot of them behind every wagon, and the desk between
    const crowd = new Crowd(N * 11, 'ostrich', (i) => { const k = (i / 11) | 0, j = i % 11; return [this.x0 + FIRST + k * GAP - 4.4 + j * 0.95 + rand(-0.2, 0.2), 0, -3.1 - (j % 2) * 0.5, rand(0.9, 1.05)] }); this.root.add(crowd.mesh)
    this.road(); this.tick((dt, t) => this.roll(dt, t))
  }
  /** His laptop, once on every stretch of the desk. It gets later. */
  laid() {
    const INK = ['#7cc4ff', '#ffd23d', '#ff9fb0', '#8fe37a', '#c9b3ff'], AT = ['11:58 PM', '1:12 AM', '2:47 AM', '3:33 AM', '4:59 AM', '6:01 AM']
    this.world.laid.forEach((l, i) => { const t = drawn('night' + i, 768, 456, (c, w, h) => { c.fillStyle = '#17203a'; c.fillRect(0, 0, w, h); for (let k = 0; k < 11; k++) { let x = 44 + [0, 1, 2, 2, 1, 2, 3, 2, 1, 0, 1][(k + i * 3) % 11] * 34; for (let j = 0; j < 2 + ((k * 5 + i) % 3); j++) { const u = 34 + ((k * 47 + j * 83 + i * 31) % 90); c.fillStyle = INK[(k + j * 2 + i) % 5]; c.globalAlpha = 0.62; c.beginPath(); c.roundRect(x, 34 + k * 36, u, 13, 6); c.fill(); x += u + 14 } } c.globalAlpha = 1; c.fillStyle = '#17203a'; c.beginPath(); c.roundRect(w * 0.45, h * 0.37, w * 0.5, h * 0.46, 26); c.fill(); c.fillStyle = i ? '#fffaf0' : '#ffd23d'; fit(c, i ? AT[i % 6] : 'After hours', w * 0.7, h * 0.61, w * 0.45, i ? 96 : 104, HAND) }); for (const f of faces(l.o, 'screen')) f.material = printed(t, 0.95) })
  }
  /** Somebody on a wagon: dx, dz from its middle. */
  rider(f: Float, kind: string, dx: number, y: number, dz: number, o: Partial<Actor> = {}) { zoo.need(kind); const a = new Actor(kind); a.mode = 'stand'; a.speed = 0; a.yaw = -0.1; Object.assign(a, { x: f.x + dx, y, z: dz + CAST }, o); f.cast.push(a); return a }
  /** The wagon he lands on gets a push. */
  private lands(f: Float) { if (f.v === 0 && f.x > this.go.run.x - 1.5) { f.v = 3.1; this.go.sfx('horn', { v: 0.18 }); for (const a of f.pull) a.thump(-3) } f.hop = 1; fx.burst('confetti', this.go.run.x + 1, 3.6, 14, { vy: 4, spread: 4 }) }
  private roll(dt: number, t: number) {
    for (const f of this.floats) {
      const near = abs(f.x - view.x) < view.w * 0.62 + 6; f.o.visible = near; if (!near || dt <= 0) continue
      f.v = f.v > 0.05 ? damp(f.v, 0, 1.35, dt) : 0; const d = f.v * dt; f.x += d; f.page.x += d; f.turn -= d / 0.42; for (const a of f.cast) a.x += d; for (const a of f.pull) { a.mode = f.v > 0.35 ? 'run' : 'dance'; a.speed = f.v }
      f.hop = damp(f.hop, 0, 5, dt); f.o.position.x = f.x; f.o.position.y = -0.07 * f.hop * abs(sin(t * 20)); for (const w of f.wheels) w.rotation.z = f.turn
      const R = this.go.run.x; if (R > f.x + 6.5 && R - this.go.run.vx * dt <= f.x + 6.5) hud.noFact() // the card belongs to this wagon, not to the next one
      f.act(t, dt, abs(f.x - R) < 5); for (const a of f.cast) a.update(dt)
    }
    if (Math.random() < dt * 0.8) fx.burst('confetti', view.x + rand(-0.4, 0.5) * view.w, view.y + 5.2, 9, { vy: 1, spread: 3 })
  }
  draw() { super.draw(); for (const f of this.floats) if (f.o.visible) for (const a of f.cast) zoo.draw(a) }
  /** What lies on the desk between the wagons. at(k): in front of wagon k. */
  private road() {
    const G = this.go, R = G.run, at = (k: number, dx: number) => FIRST + k * GAP - dx
    const bounce = (k: number) => { const x = at(k, 7.4), b = this.block('eraser', x, 0, 0, { floor: 'cloth', plat: { bounce: 12.4, on: () => { G.sfx('boing'); s.v = -7 } } }), s = { x: 0, v: 0 }; this.tick((dt) => { s.v += (-s.x * 240 - s.v * 11) * dt; s.x += s.v * dt; b.o.scale.y = 1 + clamp(s.x, -0.4, 0.4) }); this.bananas(x + 2, 3.7) }
    const lights = (k: number) => { const x = at(k, 7), o = this.put('bulbs', x, 4.75, -0.5); this.hook(x, 3.55); this.tick((_, t) => { o.rotation.x = 0.1 * sin(t * 2 + k) }) }
    this.block('pencil', at(1, 7.4), 0, 0, { inset: 0.15 }); this.at(at(1, 13), () => G.hint('jump', 'jump')); this.at(at(1, 6), () => G.hint(''))
    bounce(2); lights(3)
    { const x = at(4, 6.2), o = this.put('pencil', x, 0.62, 0); o.rotation.z = 0.235; this.put('eraser', x + 2.1, 0, -0.05); this.plat(x - 2.9, 5.25, 0.51, 'wood', { y1: 1.76 }) } // a ramp, as high as the pencil really is
    { // too many: they come out of the egg wagon and roll at him
      const eggs = [0, 1, 2, 3].map((i) => { const d = { x: 0, on: 0, spin: 0, o: new THREE.Object3D() }; this.root.add(d.o); d.o.position.set(this.x0 + at(5, 0) + i, 0, 0); const w = this.wall(at(5, 0) + i - 0.3, 0.6, 0, 0.62, { o: d.o, live: false, birds: false, hit: () => { d.on = 3; w.live = false; fx.burst('star', d.o.position.x, 0.6, 7, { vy: 4 }); G.sfx('pop') } }); return { d, w, i } })
      this.at(at(5, 16), () => { for (const e of eggs) { e.d.on = 1; e.d.x = this.floats[5].x - 2.6 + e.i * 3.4; e.w.live = true } G.sfx('pop') })
      this.tick((dt) => { for (const { d, w } of eggs) if (d.on === 1) { d.x -= 2.6 * dt; d.spin += (2.6 * dt) / 0.36; const deck = this.floats[5]; const y = d.x > deck.x - 2.4 && d.x < deck.x + 2.4 ? this.top : 0; d.o.position.set(d.x, y, 0); w.live = y === 0; if (d.x < deck.x + 2.6) egg(d.x, y, 0, d.spin, 1.9); if (d.x < R.x - 14) { d.on = 3; w.live = false } } })
    }
    bounce(6)
    { // the rice balls run next to him
      const run = [0, 1, 2, 3, 4].map((i) => this.actor('ball', at(7, 9) + i * 1.1, 0, -0.85 - (i % 2) * 0.5, { mode: 'stand', yaw: 0.9, scale: 1.05 })); run.forEach((a, i) => a.mood((['scream', 'joy', 'eager'] as const)[i % 3])); let go = false; this.at(at(7, 15), () => { go = true; for (const a of run) a.thump(-4) }); this.tick((dt, t) => run.forEach((a, i) => { if (!go || a.x > this.x0 + at(8, 5)) { a.mode = 'dance'; a.speed = 0; return } a.mode = 'run'; a.speed = 5; a.x += (5 + sin(t * 2 + i)) * dt; a.y = 0.45 * abs(sin(t * 6 + i * 2)) }))
    }
    lights(8)
    { // limbo: two hold a pencil, he goes under it
      const x = at(9, 8), o = this.put('pencil', x, 1.02, -0.05); o.scale.setScalar(0.52); this.wall(x - 1.45, 2.9, 0.94, 1.9, { birds: true }); const a = this.actor('goat', x - 1.35, 0, -0.95, { yaw: 0.2 }), b = this.actor('moose', x + 1.35, 0, -0.95, { yaw: -0.2, scale: 0.92 }); a.mood('joy'); b.mood('smug')
      this.tick((_, t) => { const y = 1.02 + 0.03 * sin(t * 4); o.position.y = y; for (const q of [a, b]) for (const k of [0, 1]) q.hands[k] = new V3(q.x + (k ? -0.3 : 0.3), y + 0.12, -0.2) }); this.at(x - 7, () => G.hint('slide', 'duck')); this.at(x + 1, () => G.hint(''))
    }
  }
  fact(id: string) { this.go.say('f_' + id, { over: true }) }
}
/** Goes up and down again: a hop from t0 on that takes T. */
const hop = (t: number, T = 0.5, h = 0.6) => { const u = clamp(t / T); return 4 * h * u * (1 - u) }
const bang = (k: FxName, x: number, y: number, n: number, o = {}) => fx.burst(k, x, y, n, { z: CAST + 0.9, ...o })
const ACTS: Record<string, (f: Float, p: After, y: number) => void> = {
  // rush hour: everybody leans together. One of them eats.
  mrt: (f, p, y) => { const c = [p.rider(f, 'hippo', -1.9, y, 0.35, { scale: 0.8 }), p.rider(f, 'owl', -0.95, y, 0.6, { hold: 'R' }), p.rider(f, 'goat', 0, y, 0.55, { hold: 'R', scale: 0.95 }), p.rider(f, 'moose', 0.75, y, -0.1, { scale: 0.92, yaw: -0.5 })]; let was = 0; f.act = (t, dt) => { const k = sin(t * 1.5) ** 3; c.forEach((a, i) => { a.roll = 0.3 * k * (i === 3 ? 0.3 : 1) }); if (k * was < 0) { c[1].thump(2); c[0].thump(2) } was = k; if (Math.random() < dt * 1.2) c[2].talk(0.5); c[3].look = c[2].headAt; c[2].look = c[3].headAt; c[3].mood('angry'); c[2].mood('smug') } },
  // the driver is late
  bus: (f, p, y) => { const c = [0, 1, 2, 3].map((i) => p.rider(f, ['frog', 'hippo', 'owl', 'goat'][i], -2 + i * 0.85, y, 0.45 - (i % 2) * 0.5, { scale: i === 1 ? 0.75 : 1 })); let n = 0; f.act = (t, dt, near) => { n -= dt; if (n < 0) { n = rand(1.3, 2.4); const s = Math.random() < 0.5 ? 1 : -1; for (const a of c) { a.thump(3); a.face('shock', 0.7); (a as Actor & { k: number }).k = s } if (near) sound.hit('horn', { v: 0.2 }); f.hop = 1 } for (const a of c) { const q = a as Actor & { k?: number }; q.k = damp(q.k ?? 0, 0, 3, dt); a.roll = 0.8 * q.k; a.pitch = 0.3 * abs(q.k) } } },
  // she pushes it off. She always pushes it off.
  momo: (f, p, y) => { const c = p.rider(f, 'cat', -0.7, y, 0.6, { scale: 1.35, yaw: 0.7 }); let s = 0, b = 0.6, by = 0, v = 0; f.act = (t, dt, near) => { s += dt; c.mood(s < 1.6 ? 'smug' : 'calm'); if (s > 1 && s < 1.7) { c.hands[1] = new V3(f.x - 0.2 + ss(1, 1.6, s) * 1.1, y + 0.3, CAST + 0.7); b = max(b, 0.25 + ss(1, 1.6, s) * 1.1) } else c.hands[1] = null; if (b > 1.2) { v += 14 * dt; by -= v * dt; b += 0.8 * dt } if (s > 3.2) { s = 0; b = 0.6; by = 0; v = 0; if (near && Math.random() < 0.5) sound.hit('meow', { v: 0.5 }) } c.look = new V3(f.x + b, y + by, CAST + 0.8); thing('egg', f.x + b, y + by, CAST + 0.75, -b * 4, 1.4) } },
  // night shift
  rave: (f, p, y) => { const c = p.rider(f, 'cat', -0.6, y, 0.6, { scale: 1.35, glasses: true, mode: 'dance' }), g = [p.rider(f, 'owl', -2, y, 0.3, { mode: 'dance' }), p.rider(f, 'frog', 0.6, y, 0.3, { mode: 'dance' })]; c.mood('smug'); for (const a of g) a.mood('joy'); let n = 0; const HEX = ['#ff2f8a', '#31e0ff', '#ffe135', '#9a5bff']; f.act = (t, dt) => { n -= dt; if (n < 0) { n = 0.4; const h = HEX[(t * 2.5) & 3]; for (const a of [c, ...g]) a.flash(h, 0.5); bang('star', f.x + rand(-2, 1.5), y + rand(1.6, 2.6), 1) } } },
  // one seat
  flop: (f, p, y) => { const a = p.rider(f, 'hippo', -1.9, y, 0.5, { scale: 0.85, yaw: 1.1 }), b = p.rider(f, 'goat', 0.3, y, 0.5, { yaw: -1.1, scale: 1.05 }); a.mood('angry'); b.mood('angry'); a.look = b.headAt; b.look = a.headAt; let s = 0; f.act = (_, dt, near) => { s += dt; const u = clamp(s / 0.45), back = ss(0.75, 1.5, s), k = u * (1 - back); a.x = f.x - 1.9 + 0.62 * k; b.x = f.x + 0.3 - 0.62 * k; a.y = y + hop(s, 0.45, 0.35); b.y = y + hop(s, 0.45, 0.5) + hop(s - 0.45, 0.6, 0.9); b.mode = s > 0.45 && s < 1.05 ? 'tumble' : 'stand'; b.spin = s > 0.45 && s < 1.05 ? -((s - 0.45) / 0.6) * 2 * PI : 0; if (s >= 0.45 && s - dt < 0.45) { a.thump(5); a.face('shout', 0.6); b.face('dizzy', 1.2); bang('star', f.x - 0.8, y + 1.2, 7, { vy: 4 }); if (near) sound.hit('bump', { v: 0.6 }) } if (s > 2.2) s = 0 } },
  // too many
  egg: (f, p, y) => { const c = p.rider(f, 'santa', -0.4, y, 0.45, { yaw: 0.1 }); let n = 0; const e: { x: number; y: number; vx: number; vy: number; z: number; r: number }[] = []; f.act = (t, dt, near) => { n -= dt; if (n < 0 && e.length < 9) { n = 0.42; e.push({ x: -0.4 + rand(-0.25, 0.25), y: 2.6 + rand(0, 0.4), vx: rand(-1.2, 1.2), vy: 0, z: 0.8, r: rand(6) }) } c.mood(sin(t * 2) > 0 ? 'shock' : 'dizzy'); c.pitch = -0.2 + 0.1 * sin(t * 7); for (const q of [...e]) { q.vy -= 9 * dt; q.y += q.vy * dt; q.x += q.vx * dt; q.r -= q.vx * dt * 5; if (q.y < 1.15 && q.vy < 0 && abs(q.x + 0.4) < 0.42 && q.y > 0.9) { q.vy = rand(2.5, 3.6); q.vx = rand(-1.8, 1.8); c.thump(2.5); if (near) sound.hit('pop', { v: 0.25 }) } else if (q.y < 0 && abs(q.x) < 2.4 && q.vy < 0) { q.y = 0; q.vy = abs(q.vy) > 1.5 ? -q.vy * 0.4 : 0; q.vx *= 0.8 } if (q.y < -2.5 || (q.y === 0 && abs(q.vx) < 0.12)) e.splice(e.indexOf(q), 1); thing('egg', f.x + q.x, y + q.y, CAST + q.z, q.r, 1.15) } } },
  // he reads the menu last
  pig: (f, p, y) => { const c = p.rider(f, 'pig', -0.6, y, 0.55, { hold: 'R', scale: 1.12 }), g = p.rider(f, 'moose', 0.75, y, -0.15, { yaw: -0.8, scale: 0.9 }); c.mood('joy'); g.mood('scared'); g.look = c.headAt; let n = 0; f.act = (t, dt) => { c.roll = 0.1 * sin(t * 4); n -= dt; if (n < 0) { n = 0.7; bang('steam', f.x - 0.25, y + 1.1, 1, { vy: 0.7, s: 0.4 }); c.thump(-2) } } },
  // they got out
  rice: (f, p, y) => { const c = [0, 1, 2, 3, 4, 5, 6].map((i) => p.rider(f, 'ball', 0, y, 0.6, { scale: 0.92 + (i % 3) * 0.12, mode: 'run', speed: 3 })); c.forEach((a, i) => a.mood((['joy', 'scream', 'eager'] as const)[i % 3])); f.act = (t) => c.forEach((a, i) => { const u = t * 0.32 + i / 7, k = (u % 1) * 2, r = k < 1; a.x = f.x - 2.1 + 3.4 * (r ? k : 2 - k); a.z = CAST + (r ? 0.75 : 0.2); a.yaw = r ? 1 : -1; a.dir = r ? 1 : -1; a.y = y + 0.5 * abs(sin(t * 6 + i * 2)) }) },
  // it's 14 dollars
  bar: (f, p, y) => { const c = p.rider(f, 'frog', -1.7, y, 0.7, { yaw: 0.9, scale: 1.1 }), g = p.rider(f, 'moose', 0.6, y, 0, { yaw: 0.6, scale: 0.95 }); let s = 0; f.act = (_, dt) => { s = (s + dt) % 4.4; const u = ss(0.4, 2.2, s) * (1 - ss(2.55, 2.8, s)); c.x = f.x - 1.7 + 1.25 * u; c.mode = s < 2.2 ? 'run' : 'stand'; c.speed = s < 2.2 && s > 0.4 ? 0.6 : 0; c.mood(s > 2.4 && s < 3.6 ? 'shock' : 'smug'); g.yaw = damp(g.yaw, s > 2.3 && s < 3.8 ? -0.8 : 0.7, 12, dt); g.look = s > 2.3 && s < 3.8 ? c.headAt : new V3(f.x + 4, 2, 3); g.mood(s > 2.3 && s < 3.8 ? 'angry' : 'calm'); if (s > 2.55 && s - dt <= 2.55) c.thump(-5) } },
  // happy birthday. Sorry
  cake: (f, p, y) => { const c = p.rider(f, 'tortoise', -0.7, y, 0.6, { scale: 1.2, glasses: true }), g = [p.rider(f, 'goat', -2, y, 0.2), p.rider(f, 'owl', 0.6, y, 0.3)]; c.mood('sleepy'); for (const a of g) a.mood('joy'); let n = 0; f.act = (t, dt, near) => { n -= dt; g.forEach((a, i) => { a.y = y + max(0, 0.35 * sin(t * 6 + i * 2)) }); if (n < 0) { n = 1.6; bang('confetti', f.x - 0.7, y + 2.1, 10, { vy: 2, spread: 2 }); c.face('shock', 0.4); if (near) sound.hit('partyhorn', { v: 0.3 }) } } },
}
