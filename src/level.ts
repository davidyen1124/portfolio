// What a world is made of for somebody who runs through it: things to stand on, to duck under, to swing from, to catch, and things that happen.
import * as THREE from 'three'
import { faces, printed, type World } from './world'
import type { Runner } from './runner'
import type { Flock } from './flock'
import { Actor } from './actor'
import { fx } from './fx'
import { scene, view } from './gfx'
import { Loose, phys } from './phys'
import type { Say } from './sound'
import { warm } from './warm'
import { zoo } from './zoo'
import { Spring, abs, damp, max, min, rand, sin } from './util'

export type Floor = 'stone' | 'wood' | 'metal' | 'paper' | 'snow' | 'cloth' | 'grass'
/** Something to stand on. One can always jump up through it. y1: the height at its far end, if it slopes. */
export interface Plat { x0: number; x1: number; y: number; y1?: number; vx: number; vy: number; live: boolean; floor: Floor; o?: THREE.Object3D; dx: number; dy: number; bounce?: number; on?: (r: Runner, hard: number) => void; off?: () => void; birds?: boolean; /** Not much higher than his knees: he hops up by himself. */ step?: boolean; /** Rock or brick all the way down: nobody comes up through it. */ solid?: boolean; /** How far it reaches towards us (measured once), and how far down. */ front?: number; deep?: number }
/** A front that one can run into (its top is a Plat of its own), or a thing to slide under (y0 > .5). */
export interface Wall { x0: number; x1: number; y0: number; y1: number; live: boolean; hit?: (r: Runner) => void; o?: THREE.Object3D; dx: number; dy: number; birds?: boolean; /** How fast it throws him on. */ over?: number; front?: number }
export interface Page { x: number; y: number; id: string; gold: boolean; got: boolean; gone: boolean; o?: THREE.Object3D }
export interface Hook { x: number; y: number; live: boolean; o?: THREE.Object3D; dx: number; dy: number; swing?: (a: number) => void }
export interface Bunch { x: number; y: number; got: boolean }
interface Trigger { x: number; fn: () => void; done: boolean }
export interface Go { run: Runner; flock: Flock; say: (id: string, o?: Say) => void; sfx: (n: string, o?: { v?: number; r?: number; x?: number }) => void; shake: (k: number) => void; hint: (v: 'jump' | 'slide' | 'banana' | '', text?: string) => void; bark: (n: string) => void; loop: (n: string, v: number, r?: number) => void }

export abstract class Level {
  x0 = 0; root = new THREE.Group(); t = 0
  plats: Plat[] = []; walls: Wall[] = []; pages: Page[] = []; hooks: Hook[] = []; bunches: Bunch[] = []; triggers: Trigger[] = []; ticks: ((dt: number, t: number) => void)[] = []; /** Things in the lane that nobody can stand on: the recruiters run around them, on our side. */ aside: { o: THREE.Object3D; r: number; live?: () => boolean }[] = []
  /** Height of the ground everywhere, or null: there is none. */
  ground: number | null = 0; floor: Floor = 'stone'; speed = 6.4; abstract len: number
  /** Falling below this: somebody kicks him back up. */
  depth = -5
  /** The camera stays down for everything lower than this. */
  calm = 0
  /** Stretches (from, to) where nobody starts chattering: a line that belongs to that very place is coming. */
  hushed: [number, number][] = []
  /** Lifts the ground on the screen (a share of its height). */
  get lifted() { return 0 }
  constructor(public world: World) {}
  abstract make(): void
  /** What has to be there before make(). */
  load?(): Promise<void>
  go!: Go
  build(x0: number, go: Go) { this.x0 = x0; this.go = go; this.root.name = 'level ' + this.world.id; this.make(); this.root.visible = false; scene.add(this.root); return warm(this.root) }
  actors: { a: Actor; f?: (a: Actor, dt: number, t: number) => void }[] = []; loose: Loose[] = []; private solids: ReturnType<typeof phys.solid>[] = []
  /** Away with it, all of it. */
  drop() { scene.remove(this.root); for (const l of this.loose) l.drop(); for (const s of this.solids) phys.gone(s); this.loose = []; this.ticks = [] }
  get x1() { return this.x0 + this.len }
  update(dt: number, x: number) {
    this.t += dt; for (const t of this.triggers) if (!t.done && x >= t.x) { t.done = true; t.fn() }
    for (const f of [...this.ticks]) f(dt, this.t)
    for (const o of this.actors) { o.f?.(o.a, dt, this.t); if (abs(o.a.x - view.x) < view.w * 0.7 + 4) o.a.update(dt) }
    for (const p of this.plats) if (p.o) { const x = p.o.position.x - p.dx, y = p.o.position.y + p.dy, w = p.x1 - p.x0; if (dt > 0) { p.vx = (x - p.x0) / dt; p.vy = (y - p.y) / dt } p.x0 = x; p.x1 = x + w; if (p.y1 !== undefined) p.y1 += y - p.y; p.y = y }
    for (const w of this.walls) if (w.o) { const x = w.o.position.x - w.dx, y = w.o.position.y + w.dy, W = w.x1 - w.x0, H = w.y1 - w.y0; w.x0 = x; w.x1 = x + W; w.y0 = y; w.y1 = y + H }
    for (const h of this.hooks) if (h.o) { h.x = h.o.position.x + h.dx; h.y = h.o.position.y + h.dy }
  }
  draw() { for (const o of this.actors) zoo.draw(o.a) }
  // ——— building (x counts from the start of the level)
  /** Somebody who lives here. f runs every frame. */
  actor(kind: string, x: number, y = 0, z = -1.9, o: Partial<Actor> = {}, f?: (a: Actor, dt: number, t: number) => void) { zoo.need(kind); const a = new Actor(kind); a.x = this.x0 + x; a.y = y; a.z = z; a.mode = 'stand'; a.speed = 0; a.yaw = -0.3; a.look = this.go.run.a.headAt; Object.assign(a, o); this.actors.push({ a, f }); return a }
  /** A loose thing: it lies there until somebody runs into it. */
  tumble(name: string, x: number, y = 0, z = 0, o: { turn?: number; mass?: number; ball?: boolean; bounce?: number; slip?: number; half?: number[]; lift?: number; asleep?: boolean; sound?: string } = {}) {
    const g = this.put(name, x, y, z, o.turn ?? 0), k = this.world.size(name).size; if (!phys.ready) return null
    const l = new Loose(g, o.half ?? (o.ball ? [max(k[0], k[1]) / 2, 0, 0] : [k[0] / 2, k[1] / 2, k[2] / 2]), { ...o, lift: o.lift ?? (o.ball ? k[1] / 2 : undefined) }); l.hit = (v) => this.go.sfx(o.sound ?? 'box', { v: min(1, v / 9), x: g.position.x }); this.loose.push(l); return l
  }
  /** Hangs in the air and gives a little when somebody lands on it. */
  floaty(b: { o: THREE.Object3D; p: Plat; shift?: number }, amp = 0.07, give = 0.28) {
    const y = b.o.position.y, f = rand(6.3), s = new Spring(0, 90, 7), was = b.p.on; b.p.on = (r, v) => { s.v -= min(v, 14) * give * 0.9; was?.(r, v) }
    this.tick((dt, t) => { b.o.position.y = y + (b.shift ?? 0) + amp * sin(t * 1.7 + f) + s.to(0, dt); b.o.rotation.z = 0.025 * sin(t * 1.3 + f * 2) }); b.shift ??= 0; return b
  }
  /** The street lies there now. */
  laid() {}
  /** The page puts its own picture on a face of a piece. */
  face(o: THREE.Object3D, name: string, t: THREE.Texture, glow = 1) { for (const m of faces(o, name)) { m.material = printed(t, glow); m.receiveShadow = false } return o }
  /** A flat card with a picture. */
  card(t: THREE.Texture, w: number, h: number, glow = 1) { return new THREE.Mesh(new THREE.PlaneGeometry(w, h), printed(t, glow)) }
  /** What loose things can lie on, above the ground. */
  solid(x: number, y: number, z: number, w: number, h: number, d: number) { this.solids.push(phys.solid(this.x0 + x, y + h / 2, z, w / 2, h / 2, d / 2)) }
  /** A piece that falls out of the sky when he is lead metres away, and stays: then one can stand on it. */
  fall(name: string, x: number, o: { lead?: number; h?: number; y?: number; z?: number; turn?: number; floor?: Floor; top?: number; inset?: number; plat?: Partial<Plat>; wall?: boolean; sound?: string; land?: () => void; dust?: boolean } = {}) {
    const y = o.y ?? 0, b = this.block(name, x, y, o.z ?? 0, o), g = b.o, h = y + (o.h ?? 13); let v = 0, st = 0, w = 0; g.position.y = h; g.visible = false; b.p.live = false; if (b.f) b.f.live = false
    this.at(x - (o.lead ?? 9), () => { const R = this.go.run, T = max(0.25, (b.p.x0 - 1 - R.x) / max(R.vx, 9)); v = -max(0, (h - y - 23 * T * T) / T); /* it is down before he is there */ st = 1; g.visible = true })
    this.tick((dt) => {
      if (st === 0 || st === 3) return
      if (st === 1) { v -= 46 * dt; g.position.y += v * dt; g.rotation.z = 0.12 * sin(g.position.y * 0.5 + x); if (g.position.y <= y) { g.position.y = y; const hard = -v; v = -v * 0.2; w = rand(-0.05, 0.05); if (hard > 5) { b.p.live = true; if (b.f) b.f.live = true; this.go.sfx(o.sound ?? 'thud', { x: g.position.x }); this.go.shake(min(1, hard / 34)); if (o.dust !== false) { fx.burst('puff', g.position.x - 1.2, y + 0.15, 6, { vx: -3, vy: 1.6, spread: 1.5 }); fx.burst('puff', g.position.x + 1.2, y + 0.15, 6, { vx: 3, vy: 1.6, spread: 1.5 }) } o.land?.() } else { v = 0; st = 2 } } }
      else { w *= Math.exp(-9 * dt); g.rotation.z = w * sin(this.t * 40); if (abs(w) < 0.002) { g.rotation.z = 0; st = 3 } }
    }); return b
  }
  /** A piece of the kit. */
  /** A phone held upright sees further down than the floor goes: this goes on in its colour. */
  apron(color: string, z = 6.9) { const m = new THREE.Mesh(new THREE.PlaneGeometry(this.len + 16, 9).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color })); m.position.set(this.x0 + this.len / 2, -0.03, z + 4.5); this.root.add(m) }
  /** The sledge runs into it: it flies off. */
  knock(o: THREE.Object3D, vx: number, k = 1, spin = 7) { const s = rand(0.7, 1.3) * spin * k; let vy = 8.5 * k; this.go.sfx('crash', { x: o.position.x, v: 0.8 }); this.over(1.6, () => {}, () => { o.visible = false }); this.tick((dt) => { if (!o.visible) return; vy -= 20 * dt; o.position.x += vx * dt; o.position.y += vy * dt; o.position.z -= 3.2 * dt; o.rotation.z -= s * dt; o.rotation.y += s * 0.4 * dt }) }
  put(name: string, x: number, y = 0, z = 0, turn = 0) { const o = this.world.piece(name); o.position.set(this.x0 + x, y, z); o.rotation.y = turn; this.root.add(o); return o }
  /** Something to stand on at x … x + w. o: it moves with this. */
  plat(x: number, w: number, y: number, floor: Floor = this.floor, o?: Partial<Plat>): Plat { const p: Plat = { x0: this.x0 + x, x1: this.x0 + x + w, y, vx: 0, vy: 0, live: true, floor, dx: 0, dy: 0, birds: true, ...o }; if (p.o) { p.dx = p.o.position.x - p.x0; p.dy = p.y - p.o.position.y } this.plats.push(p); return p }
  wall(x: number, w: number, y0: number, y1: number, o?: Partial<Wall>): Wall { const p: Wall = { x0: this.x0 + x, x1: this.x0 + x + w, y0, y1, live: true, dx: 0, dy: 0, birds: true, ...o }; if (p.o) { p.dx = p.o.position.x - p.x0; p.dy = p.y0 - p.o.position.y } this.walls.push(p); return p }
  /** A solid thing: a front to bump into and a top to stand on. */
  block(name: string, x: number, y = 0, z = 0, o: { floor?: Floor; top?: number; inset?: number; turn?: number; plat?: Partial<Plat>; wall?: boolean } = {}) {
    const g = this.put(name, x, y, z, o.turn ?? 0), k = this.world.size(name), w = k.size[0] - (o.inset ?? 0.1) * 2, top = o.top ?? k.top ?? k.size[1]; if (!o.turn && k.min) x += k.min[0] + k.size[0] / 2 // not every piece is drawn around its middle
    const p = this.plat(x - w / 2, w, y + top, o.floor, { o: g, ...o.plat }), f = o.wall === false ? null : this.wall(x - w / 2, Math.min(w, 0.6), y, y + top - 0.12, { o: g }); return { o: g, p, f }
  }
  page(x: number, y: number, id: string, gold = false) { const p: Page = { x: this.x0 + x, y, id, gold, got: false, gone: false }; this.pages.push(p); return p }
  hook(x: number, y: number, o?: THREE.Object3D, swing?: (a: number) => void) { const h: Hook = { x: this.x0 + x, y, live: true, o, dx: 0, dy: 0, swing }; if (o) { h.dx = h.x - o.position.x; h.dy = h.y - o.position.y } this.hooks.push(h); return h }
  bananas(x: number, y: number) { const b = { x: this.x0 + x, y, got: false }; this.bunches.push(b); return b }
  at(x: number, fn: () => void) { this.triggers.push({ x: this.x0 + x, fn, done: false }) }
  tick(fn: (dt: number, t: number) => void) { this.ticks.push(fn) }
  /** fn(k) with k from 0 to 1 over s seconds, from now on. */
  over(s: number, fn: (k: number) => void, end?: () => void) { let t = 0; const f = (dt: number) => { t += dt; fn(Math.min(1, t / s)); if (t >= s) { this.ticks.splice(this.ticks.indexOf(f), 1); end?.() } }; this.ticks.push(f) }
  after(s: number, fn: () => void) { this.over(s, () => {}, fn) }
  /** A page was caught (or a recruiter got it first). */
  fact(_id: string, _his: boolean) {}
  enter() {} leave() {}
  /** The recruiters get in the way of something of this world. */
  /** The highest thing to stand on at x that is not above y. */
  under(x: number, y: number, birds = false): { y: number; p: Plat | null } | null {
    let b: { y: number; p: Plat | null } | null = this.ground !== null && x > this.x0 - 1 && x < this.x1 + 1 && this.ground <= y + 0.01 ? { y: this.ground, p: null } : null
    for (const p of this.plats) if (p.live && x >= p.x0 && x <= p.x1 && (!birds || p.birds)) { const h = p.y1 === undefined ? p.y : p.y + ((p.y1 - p.y) * (x - p.x0)) / (p.x1 - p.x0); if (h <= y + 0.01 && (!b || h > b.y)) b = { y: h, p } }
    return b
  }
  /** The lowest thing one can stand on that hangs above x between the heights y and y + h: somebody is about to put his head through it. */
  above(x: number, y: number, h: number, birds = false): Plat | null { let b: Plat | null = null; for (const p of this.plats) if (p.live && !p.solid && p.y1 === undefined && x >= p.x0 - 0.35 && x <= p.x1 + 0.35 && (!birds || p.birds) && p.y > y && p.y < y + h && (!b || p.y < b.y)) b = p; return b }
  /** Whoever jumps up through something passes in front of it: how far towards us he has to come. */
  /** Whoever is thrown over a front he ran into goes up on our side of it. */
  before(w: Wall) { if (w.front === undefined) { const b = w.o && new THREE.Box3().setFromObject(w.o); w.front = b && !b.isEmpty() /* a thing the herd draws has no shape here */ ? Math.min(1.9, b.max.z + 0.5) : 1.35 } return w.front }
  /** Something that hangs from above and has a place p (its own measure) to hold on to, at x, y. When his tail pulls at it, it leans over, but the place stays in the tail. */
  hangs(name: string, x: number, y: number, p: number[], k = 0.3) {
    const o = this.put(name, x, y - p[1], 0), s = { o, lift: 0, h: null as unknown as Hook }; let r = 0, to = 0; s.h = this.hook(x, y, undefined, (a) => { to = a * k })
    this.tick((dt, t) => { const held = this.go.run.hook === s.h; r = damp(r, held ? to : 0.035 * sin(t * 1.4 + x), held ? 12 : 2.2, dt); const c = Math.cos(r), n = sin(r); o.rotation.z = r; o.position.x = this.x0 + x - (p[0] * c - p[1] * n); o.position.y = y + s.lift - (p[0] * n + p[1] * c) }); return s
  }
  /** Where he runs along the front of something that is as deep as the lane. */
  yards: { x0: number; x1: number; z: number }[] = []
  yard(x: number) { for (const q of this.yards) if (x > this.x0 + q.x0 - 0.75 && x < this.x0 + q.x1 + 0.4) return q.z; return 0 }
  past(p: Plat) { if (p.front === undefined) { const o = p.o && new THREE.Box3().setFromObject(p.o), b = o && !o.isEmpty() ? o : null; p.front = b ? Math.min(1.9, b.max.z + 0.45) : 1.5; p.deep = b ? p.y - b.min.y : 0 } return p.front }
  /** A thing one can stand on, and he comes down next to it instead: he falls past the front of it. */
  beside(x: number, y: number): Plat | null { for (const p of this.plats) if (p.live && !p.solid && p.o && p.y1 === undefined && x > p.x0 - 0.8 && x < p.x1 + 0.5 && y < p.y - 0.25 && this.past(p) && y + 1.2 > p.y - p.deep!) return p; return null }
}
