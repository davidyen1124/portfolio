// The chase: which world he is in, what comes next, who is behind him, what the camera looks at.
import * as THREE from 'three'
import { Actor } from './actor'
import { BIRDS, FACTS, GOLD } from './facts'
import { Flock } from './flock'
import { fx, type FxName } from './fx'
import { Q, camera, scene, view } from './gfx'
import { hud } from './hud'
import { input } from './input'
import { Items } from './items'
import type { Floor, Go, Level, Plat } from './level'
import { Office } from './office'
import { mood, tickPaint } from './paint'
import { PaperWay } from './paperway'
import { Edge } from './levels/edge'
import { Parade } from './parade'
import { phys } from './phys'
import { Runner, type Place } from './runner'
import { sound } from './sound'
import { Herd } from './species'
import { STOPS } from './stops'
import { warm } from './warm'
import { World, type WorldId } from './world'
import { zoo } from './zoo'
import { abs, clamp, damp, lerp, max, min, pick, rand, ss } from './util'

const PAGE = 30, PAPER = { key: [-0.4, 0.8, 0.45], lit: [1.08, 1.06, 1.02], dark: [0.68, 0.6, 0.8] } as { key: [number, number, number]; lit: [number, number, number]; dark: [number, number, number] }
export type Phase = 'load' | 'title' | 'intro' | 'run' | 'edge' | 'parade' | 'end'
interface Leg { i: number; page: number; x0: number; level: Level; world: World; ready: boolean }
const SHADE = new THREE.Matrix4(), HAT = new THREE.Matrix4().makeTranslation(0, 0.17, 0.02)
const TOTAL = Object.keys(FACTS).length
export class Game implements Place {
  phase: Phase = 'load'; r = new Runner(this); flock = new Flock(new Herd('ostrich', 18), new Herd('flock', 22)); items = new Items(); way = new PaperWay(PAGE); office!: Office; parade: Parade | null = null
  legs: Leg[] = []; leg: Leg | null = null; got = new Set<string>(); t = 0; caught = 0; private chat = 6; private lastC = ''; private deck: string[] = []; private camY = 0; private lift = 0; private hold = 0; freeze = 0; count = 0; clock = 0; extras: { a: Actor; f: (a: Actor, dt: number, t: number) => boolean }[] = []; lead = 0.13; focus: null | { x: number; y: number; zoom: number; k: number; rise: number } = null
  time = 1; private falls = 0; onPhase: (p: Phase) => void = () => {}
  go: Go = {
    run: this.r, flock: this.flock, say: (id, o) => sound.say(id, o), sfx: (n, o) => sound.hit(n, o), shake: (k) => this.shake(k), hint: (v, t) => hud.hint(v, t), bark: (n) => this.bark(n), loop: (n, v, r) => void sound.loop(n, v, r),
  }
  constructor() { scene.add(this.flock.herd.group, this.flock.mass.group); this.flock.herd.group.visible = this.flock.mass.group.visible = false }
  set(p: Phase) { this.phase = p; hud.state(p); this.onPhase(p); input.on = p === 'run' || p === 'edge' }
  // ——— what the runner asks
  level(): Level | null { const x = this.r.x; for (const l of this.legs) if (x >= l.level.x0 && x < l.level.x1 && l.ready) return l.level; return null }
  under(x: number, y: number, birds = false): { y: number; p: Plat | null } | null {
    for (const l of this.legs) { if (l.page < l.level.x0 && x >= l.page && x < l.level.x0) return y >= -0.01 ? { y: 0, p: null } : null; if (x >= l.level.x0 && x < l.level.x1) return l.level.under(x, y, birds) }
    const n = this.legs[this.legs.length - 1]; return !n || x < this.legs[0].page || (x >= n.level.x1 && x < n.level.x1 + PAGE) ? (y >= -0.01 ? { y: 0, p: null } : null) : null
  }
  sfx(n: string, o?: { v?: number; r?: number; x?: number }) { sound.hit(n, { x: this.r.x, ...o }) }
  bark(n: string) { const d = sound.bark(n); if (d) this.r.a.talk(d) }
  shake(k: number) { view.shake = max(view.shake, k) }
  dust(x: number, y: number, n: number, f: Floor) { const k: FxName = f === 'snow' ? 'snow' : 'puff'; if (f !== 'paper') fx.burst(k, x, y + 0.12, n, { vx: -1.5, vy: 1.2, spread: 1.3, s: 0.8 }); else if (n > 4) fx.burst('sheet', x, y + 0.2, 2, { vy: 3 }) }
  bonk(k: number) { this.flock.bump(1.25 * k); this.sfx('bump'); this.bark('ow'); this.shake(0.45 * k); fx.burst('star', this.r.x + 0.3, this.r.y + 1.2, 5, { vy: 4 }); if (Math.random() < 0.6) fx.burst('sheet', this.r.x - 0.2, this.r.y + 1, 3, { vx: -2, vy: 3 }); this.freeze = 0.05 }
  /** Down there somebody lies on their back, and kicks. */
  fell() {
    const r = this.r, L = this.level(); if (!L || r.state === 'fired') return
    let to: { x: number; y: number } | null = null; for (let x = r.x + 1; x < L.x1 && !to; x += 0.4) { const g = L.under(x, 8); if (g && L.under(x + 1.1, 8)) to = { x: x + 0.6, y: g.y } } to ??= { x: L.x1 + 2, y: 0 }
    this.falls++; this.flock.gap -= 0.7; this.flock.calm = 0; const T = 1.15, x0 = r.x; r.vx = 2; r.fire(to.x, to.y + 0.1, max(1.2, to.y - r.y > 0 ? 2.2 : 1), T, { spin: true }); this.sfx('squawk'); this.sfx('boing'); this.bark('whee'); r.a.face('shock', 1.1); fx.burst('dark', r.x, r.y + 0.5, 10, { vy: 9 }); fx.burst('feather', r.x, r.y + 0.5, 8, { vy: 9 })
    const a = new Actor('ostrich'); let y = r.y - 0.4, v = 10.5; a.mode = 'tumble'; a.spin = Math.PI * 0.95; a.mood('joy'); a.z = -0.3; this.extras.push({ a, f: (_, dt) => { v -= 17 * dt; y += v * dt; a.x = x0 + 0.4; a.y = y; a.vy = v; a.spin += dt * 1.4; a.update(dt); return y > r.y - 14 && v > -14 } }); if (Math.random() < 0.5) sound.say('b_ok', { wait: 0.6 })
  }
  // ——— from one world to the next
  worlds = new Map<WorldId, World>()
  world(i: number) { const s = STOPS[i]; let w = this.worlds.get(s.id); if (!w || w.gone) { w = new World(s.id, s.mood); this.worlds.set(s.id, w) } return w }
  /** Everything for stop i, standing at x (its page first). */
  private ensure(i: number, x: number): Leg {
    const s = STOPS[i], w = this.world(i), page = x, level = new s.Level(w), leg: Leg = { i, page, x0: x + (s.page ? PAGE : 0), level, world: w, ready: false }; level.x0 = leg.x0; this.legs.push(leg); sound.prepare(s.music)
    leg.level.x0 = leg.x0
    void w.load().then(async () => { if (!this.legs.includes(leg)) return; const b = level.build(leg.x0, this.go); if (level instanceof Edge) { level.cam = (f) => { this.focus = f }; level.onCard = () => this.onCard(); level.onSea = () => { this.count = 3214; this.flock.grow(3214, this.r.x, 0); hud.birds(3214) }; level.onStop = () => this.set('edge') } else w.lay(leg.x0 - 7, leg.x0 + level.len + 7); level.laid(); if (s.page) w.clear(leg.x0 - 8, leg.x0); if (STOPS[i + 1]) w.clear(leg.x0 + level.len, leg.x0 + level.len + 48, STOPS[i + 1].page ? undefined : -40); const a = warm(w.root); await a; await b; leg.ready = true })
    return leg
  }
  private show(leg: Leg) {
    if (this.leg === leg) return; const old = this.leg; if (old) { old.level.leave(); old.level.root.visible = false; if (old.world !== leg.world) old.world.show(false); setTimeout(() => { old.level.drop(); this.legs = this.legs.filter((l) => l !== old); if (![...this.legs].some((l) => l.world === old.world) && old.world.id !== 'desk') old.world.drop() }, 2500) }
    this.leg = leg; leg.world.show(!(leg.level instanceof Edge)); if (leg.level instanceof Edge) mood(PAPER); leg.level.root.visible = true; phys.floor(leg.level.ground !== null); leg.level.enter(); void sound.play(STOPS[leg.i].music)
  }
  onCard: () => void = () => {}
  reset() { this.parade?.drop(); this.parade = null; for (const l of this.legs) { l.level.root.visible = false; l.level.drop(); l.world.drop() } this.worlds.clear(); this.legs = []; this.leg = null; this.extras = []; this.items.peels = []; this.focus = null; fx.clear(); phys.clear(); hud.hint(''); this.flock.mute = this.flock.frozen = 0; this.flock.stopAt = Infinity; this.flock.press = null; this.flock.shades = false; this.flock.behind = 3.4; view.roll = view.rise = 0; sound.muffle(false); sound.stop() }
  /** Drops him on the page before stop i. */
  async start(i: number) {
    this.reset(); this.office?.hide(); const leg = this.ensure(i, 0); this.lay(leg); const r = this.r; const x = STOPS[i].page ? 5 : 1
    r.put(x, 9); r.state = 'air'; r.a.hold = ''; r.a.bow = 0; r.a.pitch = 0; r.vx = 5; r.vy = -2; r.a.face('scream', 1.4); r.safe = 5; view.x = r.x + 2; this.camY = 0; this.lift = 0; this.count = max(this.count, BIRDS[min(this.got.size, BIRDS.length - 1)]); this.flock.gap = 7; this.flock.place(r.x - 4, 0, this.count); hud.birds(this.count); hud.pages(this.got.size, TOTAL); mood(PAPER, true); this.set('run'); this.t = 0; this.chat = 5; if (!STOPS[i].page) { while (!leg.ready) await new Promise((ok) => setTimeout(ok, 60)); this.show(leg) }
  }
  /** After hours: ten wagons on his desk. */
  async after() { this.reset(); this.office.hide(); this.way.hide(); zoo.need('egg'); const p = (this.parade = new Parade(this.r)); await p.load(); this.set('parade'); p.start(); void sound.play('parade') }
  /** And back to the noodles. */
  home() { this.reset(); this.way.hide(); this.office.sit(true); this.set('end'); this.office.world.show(true); view.zoom = this.office.zoom; view.y = 0; view.x = this.office.frame(); void sound.play('edge') }
  /** The big printed page before a stop, and what he says on it. */
  private lay(leg: Leg) { const s = STOPS[leg.i]; if (!s.page) return; this.way.put(leg.page, s.page); this.said = false }
  private said = false; private burst = -1
  // ——— every frame
  update(dt: number) {
    this.t += dt; input.now += dt; if (this.freeze > 0) { this.freeze -= dt; dt = 0 }
    dt *= this.time; tickPaint(this.t, dt); const r = this.r, F = this.flock, p = this.phase; zoo.begin()
    if (p === 'title' || p === 'intro' || p === 'end') this.office.update(dt, this.t); if (p === 'parade') this.parade!.update(dt)
    if (p === 'run' || p === 'edge') this.chase(dt)
    if (this.leg) this.leg.level.update(dt, r.x)
    for (const e of [...this.extras]) if (!e.f(e.a, dt, this.t)) this.extras.splice(this.extras.indexOf(e), 1)
    const L = this.level(); this.items.update(dt, this.leg?.level ?? null, r, F, (x, y) => this.under(x, y), { slip: (x) => { this.sfx('slip', { x }); this.sfx('squawk', { x }); this.sfx('pile', { x, v: 0.7 }); if (Math.random() < 0.7) sound.say('b_ohno', { wait: 0.5 }) } }); void L
    if (phys.all.size) phys.step(dt, [{ x: r.x, y: r.y, on: p === 'run' }, ...F.birds.slice(0, 8).map((b, k) => ({ x: b.x, y: b.y, on: k < F.shown && b.state !== 'free' }))])
    fx.update(dt); this.look(dt)
    // ——— drawn things
    zoo.need('david'); if (r.state !== 'off' || p === 'edge' || p === 'parade') zoo.draw(r.a); for (const e of this.extras) { zoo.need(e.a.kind); zoo.draw(e.a) } if (this.leg) this.leg.level.draw(); if (p === 'run') F.shadeAt((b) => zoo.thing('shade', SHADE.copy(b.a.head).multiply(HAT))); if (p === 'parade') this.parade!.draw(); else if (p !== 'run' && p !== 'edge') this.office.draw(); zoo.end()
    if (p === 'run' || p === 'edge') F.draw(); else if (p === 'parade') { F.herd.begin(); F.herd.end(); F.mass.begin(); F.mass.end() } else { F.herd.begin(); this.office.birds(F.herd); F.herd.end(); F.mass.begin(); F.mass.end() }
    if (this.leg && p !== 'parade') this.leg.world.see(view.x, view.y, view.w / 2); this.way.update(dt, r.x, r.vx)
  }
  private chase(dt: number) {
    const r = this.r, F = this.flock, leg = this.leg, L = this.level(); this.clock += dt
    // the next world stands ready before he gets there; if it doesn't, he runs on the spot
    const last = this.legs[this.legs.length - 1]; if (last && last.ready && last === leg && STOPS[last.i + 1] && r.x > last.level.x0 + 3) this.ensure(last.i + 1, last.level.x1)
    for (const l of this.legs) { if (l !== leg && STOPS[l.i].page && this.way.x0 !== l.page && r.x > this.way.x1 + 24) this.lay(l) }
    const on = this.legs.find((l) => l.page < l.x0 && r.x >= l.page && r.x < l.x0)
    if (on) {
      if (!this.said && r.x > on.page + 6) { this.said = true; const s = STOPS[on.i]; if (on.i === 0 && !this.got.size) { sound.say('back', { wait: 4 }); sound.say(s.line, { wait: 6 }) } else sound.say(s.line, { wait: 3 }) }
      if (this.burst !== on.i && r.x > on.page - 0.5 && r.x < on.page + 3) { this.burst = on.i; if (leg) { this.sfx('paperburst'); fx.burst('sheet', r.x + 0.5, r.y + 1, 9, { vx: 4, vy: 4 }); hud.noFact() } }
      mood(PAPER)
      if (r.x > on.page + PAGE / 2) { if (on.ready) this.show(on); else { const d = r.x - (on.page + PAGE / 2); r.x -= d; r.a.x = r.x; for (const b of F.birds) b.x -= d; view.x -= d } }
      if (r.x > on.x0 - 7 && this.leg === on) on.world.setMood()
    } else if (!STOPS[last?.i ?? 0]?.page && last && last !== leg && last.ready && r.x > last.x0 + 10) this.show(last)
    if (L && leg && L === leg.level) r.speed = L.speed; else r.speed = 6.6
    r.update(dt)
    // pages, bananas
    if (L) {
      for (const g of L.pages) if (!g.got && !g.gone) { const dx = g.x - r.x, dy = g.y - r.y - 0.75; if (abs(dx) < 1.05 && abs(dy) < 1.15) this.take(L, g.id, true, g); else if (dx < -3.4) { g.gone = true; this.take(L, g.id, false, g) } }
      for (const g of L.bunches) if (!g.got && abs(g.x - r.x) < 0.95 && abs(g.y - r.y - 0.7) < 1.1) { g.got = true; this.items.bananas = min(9, this.items.bananas + 3); hud.bananas(this.items.bananas); this.sfx('peel'); this.bark('yes'); fx.burst('star', g.x, g.y, 4) }
    }
    if (input.take('banana', 0.3) && r.state !== 'caught') { if (this.items.bananas > 0) { this.items.throwPeel(r); hud.bananas(this.items.bananas); this.sfx('peel'); hud.hint(''); if (Math.random() < 0.4) sound.say('banana', { wait: 0.2 }) } else this.sfx('tap') }
    // the recruiters
    const under = (x: number, y: number, b: boolean) => this.under(x, y, b); F.update(dt, r, L, under, (n, o) => sound.hit(n, o))
    const lead = F.lead(); if (this.phase === 'run' && r.state !== 'caught' && r.state !== 'fired' && r.state !== 'ride' && r.state !== 'off' && F.frozen <= 0 && r.safe <= 0 && F.gap < 0.7 && r.grounded && lead.state !== 'slip' && abs(lead.y - r.y) < 1.4) this.grab()
    if (r.state === 'caught') this.pile(dt)
    r.a.panic = damp(r.a.panic, F.gap < 2 ? 1 : 0, 6, dt); if (r.a.panic > 0.5 && r.state === 'run' && Math.random() < dt) r.a.face('scared', 0.8); else if (r.state === 'run') r.a.mood(F.gap < 2 ? 'scared' : 'o'); if (r.state === 'off') r.a.panic = 0
    this.chat = sound.busy ? max(this.chat, 1.8) : this.chat - dt; if (this.chat < 0 && !sound.busy && r.state !== 'caught' && r.state !== 'off' && !(L instanceof Edge && L.step + (r.x > L.x0 + 26 ? 1 : 0)) && F.count > 0 && F.mute <= 0 && F.frozen <= 0) { this.chat = rand(5, 9); if (!this.deck.length) this.deck = ['b_minute', 'b_sync', 'b_fan', 'b_role', 'b_journey', 'b_salary', 'b_reply', 'b_connect'].sort(() => Math.random() - 0.5); const id = this.deck.pop()!; sound.say(id, { wait: 0.3 }); const b = F.birds[id === 'b_reply' ? 0 : min(F.shown - 1, 1 + ((Math.random() * 3) | 0))]; b?.a.talk(1.5); b?.a.face('joy', 1.6) }
    const s = sound.speaking; if (s) { if (s.who === 'david') { if (sound.clock() > 0.02) r.a.talk(0.12) } else if (s.who === 'janet') lead.a.talk(0.12) }
    if (!(L instanceof Edge)) sound.loop('stampede', p01(F.gap, 7, 1.2) * 0.55)
  }
  /** A page: he caught it, or a recruiter did. */
  private take(L: Level, id: string, his: boolean, g: { x: number; y: number; got: boolean; gold: boolean }) {
    const r = this.r; if (his) { g.got = true; this.got.add(id); this.sfx(g.gold ? 'pagegold' : 'page'); fx.burst(g.gold ? 'star' : 'sheet', g.x, g.y, g.gold ? 14 : 4, { vy: 4 }); r.a.face('joy', 0.9); if (g.gold) { fx.burst('confetti', g.x, g.y + 1, 50, { vy: 6, spread: 6 }); this.sfx('confetti') } hud.pages(this.got.size, TOTAL); const n = BIRDS[min(this.got.size, BIRDS.length - 1)]; if (n > this.count) { this.count = n; this.flock.grow(n, r.x, r.y); hud.birds(n) } } else { this.sfx('squawk', { x: g.x, v: 0.6 }); const b = this.flock.birds[1]; b.a.face('joy', 2) }
    hud.fact(id, his); L.fact(id, his); if (GOLD.has(id) && his) sound.say({ hackathon: 'g_hack', food: 'g_food', band: 'g_band' }[id]!, { wait: 1.5 })
  }
  private grab() {
    const r = this.r; r.state = 'caught'; r.vx = 0; this.caught++; r.a.mood('dizzy'); r.a.flat = 0.5; r.a.mode = 'sit'; sound.hush(); this.sfx('pile'); this.sfx('squawk'); this.shake(0.8); this.bark('aah'); fx.burst('feather', r.x, r.y + 1.4, 12, { vy: 4, spread: 4 }); fx.burst('dark', r.x, r.y + 1.4, 8, { vy: 4, spread: 4 }); fx.burst('card', r.x, r.y + 1.6, 14, { vy: 6, spread: 3 }); input.pressed.jump = -9
    const id = pick(['c_ts', 'c_react', 'c_energy', 'c_family', 'c_eleven', 'c_node', 'c_card', 'c_snacks'].filter((x) => x !== this.lastC)); this.lastC = id; this.hold = max(2.5, 0.5 + sound.length(id)); setTimeout(() => sound.say(id, { over: true }), 380); this.flock.gap = 0.25
  }
  private pile(dt: number) {
    const r = this.r, F = this.flock; this.hold -= dt; if (input.take('jump', 0.3)) this.hold -= 0.35; r.a.mode = 'sit'; r.a.x = r.x + 0.05 * Math.sin(this.t * 40); r.a.y = r.y
    for (let k = 0; k < min(5, F.shown); k++) { const b = F.birds[k]; b.a.bow = 0.75; b.a.face('joy', 0.3); if (b.state === 'run' && Math.random() < dt * 2) { b.vy = 4; b.state = 'air' } } if (Math.random() < dt * 9) fx.burst('card', r.x, r.y + 1.7, 1, { vy: 5 })
    if (this.hold <= 0) { r.a.flat = 1; r.a.mood('o'); r.a.face('scream', 0.8); r.toss(12.5, 9); r.safe = 3.2; F.gap = 3.4; F.calm = 2; this.sfx('pop'); this.sfx('squawk'); this.shake(0.5); fx.burst('feather', r.x, r.y + 1.4, 14, { vy: 7, spread: 5 }); fx.burst('card', r.x, r.y + 1.6, 12, { vy: 8, spread: 4 }); for (let k = 0; k < min(3, F.shown); k++) F.slip(F.birds[k], 1.1); sound.say(pick(['space', 'phew']), { over: true }) }
  }
  private look(dt: number) {
    const r = this.r, p = this.phase; if (p !== 'parade') view.rise = damp(view.rise, this.focus?.rise ?? (p === 'end' ? (view.tall ? 0.16 : 0.12) : 0), this.focus?.k ?? 4, dt)
    if (this.focus) { const f = this.focus; view.x = damp(view.x, f.x, f.k, dt); view.y = damp(view.y, f.y, f.k, dt); view.zoom = damp(view.zoom, f.zoom, f.k, dt) }
    else if (p === 'parade') { /* the parade looks for itself */ } else if (p === 'title' || p === 'intro' || p === 'end') { view.zoom = damp(view.zoom, this.office.zoom, 5, dt) }
    else {
      const L = this.level(), base = L && L.ground === null ? this.lift : 0, lead = view.tall ? 0.09 : this.lead; const g = r.grounded || r.state === 'ride' ? r.y : min(r.y, this.lift + 3); this.lift = damp(this.lift, g, g < this.lift - 0.2 ? 7 : r.grounded ? 3.2 : 1.2, dt); void base
      const up = view.h * (view.tall ? 0.34 : 0.27), y = r.y > this.lift + up ? r.y - up : r.y < this.lift - 0.9 ? r.y + 0.9 : this.lift; const to = clamp(y, -7, 40) * (y > 0 || r.y < -2 ? 0.9 : 0.7), head = min(40, r.y + 1.7 - view.h * (0.95 - hud.lid() - view.ground)); this.camY = damp(this.camY, max(to, head), r.y < -2 || head > this.camY ? 15 : r.y > this.lift + up || r.y < this.lift - 0.9 ? 9 : 5, dt); view.y = this.camY // his head stays under the fact card
      view.x = damp(view.x, r.x + lead * view.w + (r.vx > 8 ? min(1.6, (r.vx - 8) * 0.25) : 0), r.state === 'fired' ? 5 : 9, dt); if (r.vx > 9) view.x += (r.vx - 6.5) * dt * 0.5; view.zoom = damp(view.zoom, 1, 3, dt)
    }
  }
}
const p01 = (x: number, a: number, b: number) => ss(0, 1, clamp((x - a) / (b - a)))
void lerp; void camera; void Q
