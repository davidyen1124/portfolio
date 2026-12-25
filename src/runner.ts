// The monkey: how he runs, jumps, slides, swings by his tail, bumps into things, and gets away again.
import { Vector3 } from 'three'
import { Actor } from './actor'
import { input } from './input'
import type { Floor, Hook, Level, Plat } from './level'
import { atan2, clamp, cos, damp, hypot, lerp, max, min, sin, sqrt } from './util'

const G = 36, G_UP = 23, JUMP = 11.6, COYOTE = 0.12
export type State = 'run' | 'slide' | 'air' | 'swing' | 'caught' | 'ride' | 'fired' | 'off'
/** The place he is in answers these. */
/** What he needs to know about the place he is in. */
export interface Place { under(x: number, y: number): { y: number; p: Plat | null } | null; level(): Level | null; sfx(n: string, o?: { v?: number; r?: number }): void; bark(n: string): void; dust(x: number, y: number, n: number, floor: Floor): void; bonk(k: number): void; fell(): void; shake(k: number): void }
export class Runner {
  a = new Actor('david'); x = 0; y = 0; vx = 0; vy = 0; state: State = 'off'; on: Plat | null = null; speed = 6.4; boost = 0; stun = 0
  private air = 0; private held = 0; private slideT = 0; private hook: Hook | null = null; private ang = 0; private angV = 0; private rope = 1.8; private bumped = 0; private far = -1e9; private stay = 0; private ghost = 0; safe = 0; wall = 0; flatT = 0; tall = 1.32
  /** Something carries him: a cart, a tub, a zither. He can hop on it and duck, but not fall off. off(): he may leave by jumping. */
  ride: null | { x: () => number; y: () => number; pose: 'sit' | 'stand' | 'surf' | 'run'; vx: () => number; off?: () => boolean; hop?: (v: number) => void } = null; private hopY = 0; private hopV = 0; duck = false
  fly: null | { x0: number; y0: number; x1: number; y1: number; h: number; t: number; T: number; end?: () => void } = null
  look = new Vector3(); jumps = 0; floor: Floor = 'stone'; private step = 0
  constructor(public place: Place) { this.a.scale = 1.12; this.a.look = this.look }
  get low() { return this.state === 'slide' || this.flatT > 0 || this.duck }
  get top() { return this.y + (this.low ? 0.5 : this.state === 'air' ? 1.15 : 1.35) }
  get grounded() { return this.state === 'run' || this.state === 'slide' }
  put(x: number, y: number) { this.x = x; this.y = y; this.vy = 0; this.state = 'run'; this.on = null; this.hook = null; this.ride = null; Object.assign(this.a, { x, y, yaw: 0.76, dir: 1 }); this.a.settle() } // turned towards us: both eyes and the backpack
  /** Thrown: from a bouncy thing, a cannon, a kick. */
  toss(vy: number, vx?: number, spin = false) { this.vy = vy; if (vx !== undefined) { this.vx = vx; this.boost = max(this.boost, 0.6) } this.state = 'air'; this.on = null; this.air = 1; this.held = 9; this.spinV = spin ? -9 : 0; this.a.thump(-2.2); this.jumps = 1 }
  private spinV = 0
  /** A long, planned flight: out of a cannon, off somebody's feet. */
  fire(x1: number, y1: number, h: number, T: number, o: { spin?: boolean; end?: () => void } = {}) { this.fly = { x0: this.x, y0: this.y, x1, y1, h, t: 0, T, end: o.end }; this.state = 'fired'; this.on = null; this.hook = null; this.ride = null; this.spinV = o.spin ? -10 : 0; this.a.spin = 0; this.a.thump(-2.5) }
  squash(s: number) { this.flatT = s; this.a.flat = 0.24; this.a.thump(3) }
  catchHook(h: Hook) { this.hook = h; this.state = 'swing'; this.rope = 1.75; const dx = this.x - h.x, dy = this.y + 0.75 - h.y; this.ang = clamp(atan2(dx, -dy), -1.35, 0.3); this.angV = clamp((this.vx * cos(this.ang) + this.vy * sin(this.ang)) / this.rope, 2.4, 4.6); this.place.sfx('grab'); this.place.sfx('swing', { v: 0.7 }); this.place.bark('whee'); this.a.face('joy', 1.2) }
  /** Gets on. */
  mount(r: NonNullable<Runner['ride']>) { this.ride = r; this.state = 'ride'; this.hopY = max(0, this.y - r.y()); this.hopV = min(this.vy, 0); this.on = null; this.hook = null; this.a.spin = 0; this.spinV = 0; this.a.thump(2) }
  /** Gets off, thrown forward. */
  leap(vy = 9, vx = 9) { if (this.state !== 'ride') return; this.ride = null; this.a.flat = 1; this.a.bow = 0; this.toss(vy, vx) }
  update(dt: number) {
    const L = this.place.level(), a = this.a; this.stun = max(0, this.stun - dt); this.boost = max(0, this.boost - dt); this.bumped = max(0, this.bumped - dt); this.safe = max(0, this.safe - dt)
    if (this.flatT > 0) { this.flatT -= dt; if (this.flatT <= 0) { a.flat = 1; a.thump(-4); this.place.sfx('pop'); if (this.grounded) this.toss(5) } }
    if (this.state === 'off' || this.state === 'caught') { this.pose(dt); return }
    if (this.state === 'fired' && this.fly) {
      const f = this.fly; f.t += dt; const u = min(1, f.t / f.T), px = this.x, py = this.y; this.x = lerp(f.x0, f.x1, u); this.y = lerp(f.y0, f.y1, u) + 4 * f.h * u * (1 - u); this.vx = (this.x - px) / max(dt, 1e-3); this.vy = (this.y - py) / max(dt, 1e-3); if (this.spinV) a.spin += this.spinV * dt
      if (u >= 1) { this.fly = null; this.state = 'air'; this.air = 1; this.held = 9; this.jumps = 1; this.vy = min(0, (f.y1 - f.y0 - 4 * f.h) / f.T); this.vx = min(this.vx, 9); f.end?.() }
      this.pose(dt); return
    }
    const want = this.speed * (1 + input.lean * 0.16) * (this.stun > 0 ? 0.35 : 1) + (this.boost > 0 ? 2.2 : 0)
    this.duck = false
    if (this.state === 'ride' && this.ride) {
      const R = this.ride, was = this.hopY; this.x = R.x(); this.vx = R.vx(); this.duck = input.slide && this.hopY <= 0; a.flat = this.duck ? 0.55 : 1
      if (this.hopY <= 0 && input.take('jump')) { this.place.sfx('jump'); if (Math.random() < 0.4) this.place.bark('hup'); if (R.off?.()) { this.ride = null; a.flat = 1; this.toss(JUMP, this.vx); this.pose(dt); return } this.hopV = 11; this.hopY = 0.01; a.thump(-2); R.hop?.(1) }
      if (this.hopY > 0) { this.hopV -= (this.hopV > 0 && input.jump ? G_UP : G) * dt; if (input.pressed.slide > input.now - 0.1) this.hopV = min(this.hopV, -14); this.hopY += this.hopV * dt; if (this.hopY <= 0) { a.thump(clamp(-this.hopV * 0.2, 0.5, 3)); R.hop?.(this.hopV); this.hopY = 0; this.hopV = 0; this.place.sfx('land', { v: 0.6 }) } }
      this.y = R.y() + this.hopY; this.vy = this.hopY > 0 ? this.hopV : 0; void was
      if (L) for (const w of L.walls) if (w.live && this.x + 0.3 > w.x0 && this.x - 0.3 < w.x1 && this.y < w.y1 - 0.02 && this.top > w.y0 + 0.02 && this.bumped <= 0) { this.bumped = 0.8; w.hit?.(this); this.place.bonk(1); a.thump(3) }
      this.pose(dt); return
    }
    if (a.flat === 0.55) a.flat = 1
    if (this.state === 'swing' && this.hook) {
      const h = this.hook; this.angV += (-(G * 0.62) / this.rope) * sin(this.ang) * dt; this.angV = max(this.angV, this.ang < 0.2 ? 2.2 : -9); this.ang += this.angV * dt; h.swing?.(this.ang)
      this.x = h.x + sin(this.ang) * this.rope; this.y = h.y - cos(this.ang) * this.rope - 0.75; this.vx = this.angV * this.rope * cos(this.ang); this.vy = this.angV * this.rope * sin(this.ang)
      if (this.ang > 0.98 || this.angV < 0.5 || !h.live || (this.ang > 0.12 && input.take('jump'))) { h.swing?.(0); this.hook = null; h.live = false; const back = h; setTimeout(() => (back.live = true), 900); this.toss(clamp(this.vy + 6.2, 8.4, 11.5), max(this.vx, 8)); this.place.sfx('whoosh') }
      this.pose(dt); return
    }
    this.vx = damp(this.vx, want, this.grounded ? 9 : 2.5, dt); this.x += this.vx * dt
    // nobody stays stuck: five seconds in one place, and he is thrown over whatever it is
    if (this.x > this.far + 0.8 || this.x < this.far - 60) { this.far = this.x; this.stay = 0 } else if ((this.stay += dt) > 5) { this.stay = 0; this.ghost = 0.7; this.toss(13.5, 10); this.place.sfx('boing') } this.ghost -= dt
    // ——— what stands in the way
    if (L && this.ghost <= 0) for (const w of L.walls) if (w.live && this.x + 0.32 > w.x0 && this.x - 0.2 < w.x1 && this.y < w.y1 - 0.02 && this.top > w.y0 + 0.02) {
      if (w.y0 > this.y + 0.42) { if (!this.low) { if (this.bumped <= 0) { this.bumped = 0.8; w.hit?.(this); this.place.bonk(0.7); a.thump(3.5) } this.state = 'slide'; this.slideT = 0.4 } } // too low for him: it pushes him down
      else if (this.bumped <= 0) { this.bumped = 0.7; w.hit?.(this); this.place.bonk(1); this.vx = 1.2; this.stun = 0.35; this.toss(sqrt(2 * G * max(0.7, w.y1 - this.y + 0.75)) * 0.97); this.vx = 2.6; a.face('dizzy', 0.7); if (w.over) this.vx = w.over } // up and over, holding his nose
      else if (this.y < w.y1 - 0.5 && this.vy <= 0 && this.x < w.x0 + 0.9) this.x = min(this.x, w.x0 - 0.33)
    }
    // ——— ground and air
    if (this.grounded) {
      const g = this.place.under(this.x, this.y + 0.62); this.air = 0
      if (this.on && this.on.live) { this.x += this.on.vx * dt }
      if (g && g.y > this.y - 0.5) { this.y = g.y; this.on = g.p; this.floor = g.p?.floor ?? L?.floor ?? 'paper'; this.jumps = 0 } else { this.state = 'air'; this.vy = min(0, this.on?.vy ?? 0); this.air = 0; this.held = 9; this.on = null }
      if (this.grounded) {
        if (this.state === 'slide') { this.slideT -= dt; if (this.slideT <= 0 && !(input.slide && this.slideT > -0.75) && !this.blocked(L)) this.state = 'run' }
        else if (input.take('slide')) { this.state = 'slide'; this.slideT = 0.5; this.place.sfx(this.floor === 'metal' ? 'slidemetal' : 'slide'); this.place.dust(this.x, this.y, 4, this.floor) }
        if (input.take('jump')) this.jump()
        this.step += this.vx * dt; if (this.step > 1.5 && this.state === 'run') { this.step = 0; if (this.floor === 'paper') this.place.sfx('inkstep', { v: 0.35 }) }
      }
    }
    if (this.state === 'air') {
      this.air += dt; this.held += dt; if (this.jumps === 0 && this.air < COYOTE && input.take('jump')) this.jump()
      else if (L && input.now - input.pressed.jump < 0.16) { const h = this.near(L, 2.9); if (h) { input.take('jump'); this.catchHook(h); this.pose(dt); return } }
      if (L && this.vy < 6) { const h = this.near(L, 1.25); if (h) { this.catchHook(h); this.pose(dt); return } }
      if (input.take('slide')) { this.vy = min(this.vy, -17); this.stomp = true; a.thump(-2) }
      this.vy -= (this.vy > 0 && input.jump && this.held < 0.42 ? G_UP : G) * dt; if (this.vy > 5 && !input.jump && this.held < 0.42) this.vy = max(5, this.vy - 60 * dt); this.vy = max(this.vy, -22)
      const y0 = this.y; this.y += this.vy * dt; if (this.spinV) a.spin += this.spinV * dt
      if (this.vy <= 0.01) { const g = this.place.under(this.x, y0 + 0.06); if (g && this.y <= g.y) this.land(g.y, g.p) }
      if (L && this.y < L.depth) this.place.fell()
    }
    this.pose(dt)
  }
  stomp = false
  private blocked(L: Level | null) { return !!L?.walls.some((w) => w.live && w.y0 > this.y + 0.42 && this.x + 0.35 > w.x0 && this.x - 0.35 < w.x1 && this.y + 1.35 > w.y0 && this.y < w.y1) }
  private near(L: Level, r: number) { let b: Hook | null = null, d = r; for (const h of L.hooks) if (h.live) { const dx = h.x - this.x, dy = h.y - (this.y + 1); if (dx < -0.6) continue; const q = hypot(dx, dy); if (q < d) { d = q; b = h } } return b }
  jump() { this.state = 'air'; this.vy = JUMP + max(0, min(4, this.on?.vy ?? 0)); this.held = 0; this.air = 1; this.jumps = 1; this.on?.off?.(); this.on = null; this.a.thump(-1.7); this.place.sfx('jump', { v: 0.6 }); if (Math.random() < 0.3) this.place.bark('hup') }
  private land(y: number, p: Plat | null) {
    const v = -this.vy; this.y = y; this.on = p; this.a.spin = 0; this.spinV = 0; this.floor = p?.floor ?? this.place.level()?.floor ?? 'paper'
    if (p?.bounce) { p.on?.(this, v); this.toss(p.bounce * (this.stomp ? 1.15 : 1)); this.stomp = false; return }
    this.vy = 0; this.state = 'run'; this.jumps = 0; this.a.thump(clamp(v * 0.24, 0.6, 4.2)); this.place.sfx(({ paper: 'landpaper', metal: 'landmetal', wood: 'landwood', snow: 'landsnow' } as Record<string, string>)[this.floor] ?? 'land', { v: clamp(v / 16, 0.25, 1) }); if (v > 9) this.place.dust(this.x, y, this.stomp ? 9 : 4, this.floor); if (this.stomp) this.place.shake(0.5)
    p?.on?.(this, this.stomp ? 30 : v); this.stomp = false; if (input.slide) { this.state = 'slide'; this.slideT = 0.45 }
  }
  private pose(dt: number) {
    const a = this.a; a.x = this.x; a.y = this.y; a.z = 0; a.speed = this.vx; a.vy = this.state === 'swing' ? 0 : this.vy; a.hook = null; if (this.state !== 'ride') a.bow = 0
    switch (this.state) {
      case 'run': case 'slide': a.mode = this.state; if (this.flatT > 0) a.mode = 'run'; break
      case 'air': case 'fired': a.mode = this.spinV ? 'tumble' : 'air'; break
      case 'swing': a.mode = 'swing'; a.hook = this.hook ? HK.set(this.hook.x, this.hook.y, 0) : null; break
      case 'ride': { const p = this.ride?.pose; a.perch = p === 'sit'; a.mode = this.hopY > 0.05 ? 'air' : p === 'sit' ? 'sit' : p === 'run' ? 'run' : 'stand'; if (p !== 'run') a.speed = 0; else a.speed = 7; a.bow = p === 'surf' ? 0.25 : 0; break }
    }
    const s = this.on; if (s?.y1 !== undefined && this.grounded) a.slope = damp(a.slope, atan2(s.y1 - s.y, s.x1 - s.x0), 14, dt); else a.slope = damp(a.slope, 0, 10, dt)
    this.look.set(this.x + 6, this.y + 1 + clamp(this.vy * 0.12, -1.5, 1.5), 3)
    a.update(dt)
  }
}
const HK = new Vector3()
