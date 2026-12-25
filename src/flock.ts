// The recruiters. They follow the way he took, hop over what he hopped over, slip on what he drops, and never lose their good mood.
import { Color, Vector3 } from 'three'
import { Actor } from './actor'
import { fx } from './fx'
import { view, Q } from './gfx'
import type { Level, Plat } from './level'
import type { Runner } from './runner'
import { DEFS, type Herd } from './species'
import { rgb } from './paint'
import { abs, clamp, damp, max, min, pick, rand, sqrt } from './util'

const TIES = ['#d92c3a', '#2fa36b', '#8d49d6', '#f08a24', '#1f8fd6', '#d6408a', '#3b3b46', '#d9b11f']
export class Bird {
  a: Actor; x = 0; y = 0; z = 0; vx = 0; vy = 0; state: 'run' | 'air' | 'slip' | 'free' | 'stuck' = 'run'; t = 0; lag = rand(0, 1); hot = 0; seed = Math.random(); say = 0; shade = false; low = 0
  constructor(public i: number, kind = 'ostrich') {
    this.a = new Actor(kind); const a = this.a; a.scale = i === 0 ? 1.06 : rand(0.86, 1.08); a.hold = i % 3 !== 1 ? 'R' : ''; a.flap = i % 3 === 1 ? 1 : 0.15; a.glasses = i % 5 === 3; a.mood(pick(['eager', 'happy', 'eager', 'joy'] as const)); a.yaw = Math.PI / 2 - rand(0.5, 0.75); if (i === 0) a.mood('eager')
    const p = a.def.pal.findIndex((c) => c[0] === '#d92c3a'); if (i && p >= 0) a.tint = { pal: p, c: new Color().copy(rgb(TIES[i % TIES.length])) }
  }
}
export class Flock {
  birds: Bird[] = []; gap = 3; count = 0; held = 0; mute = 0; frozen = 0; private trail: { x: number; y: number }[] = []; calm = 0; want = 3; slack = 0; private g = 26; look = new Vector3(); stopAt = Infinity; pile = 0; /** How far they fall back while something carries him. */ behind = 3.4; /** They go through here as flat as he did. */ press: [number, number] | null = null; shades = false
  constructor(public herd: Herd, public mass: Herd) { for (let i = 0; i < 16; i++) this.birds.push(new Bird(i)); for (let i = 0; i < 22; i++) this.birds.push(new Bird(16 + i, 'flock')) }
  /** How many can be seen: the good ones in front, the rest is a crowd. */
  get shown() { return min(this.count, Q.birds + (this.count > 12 ? min(22, this.count - 12) : 0)) }
  private at(k: number) { return k < Q.birds ? this.birds[k] : this.birds[16 + (k - Q.birds)] }
  place(x: number, y: number, n = this.count) { this.count = n; this.trail = [{ x: x - 60, y }, { x, y }]; for (let k = 0; k < this.shown; k++) { const b = this.at(k); b.x = x - 8 - k * 0.8; b.y = y; b.vy = 0; b.state = 'run'; b.a.settle() } }
  grow(n: number, x: number, y: number) { const was = this.shown; this.count = n; for (let k = was; k < this.shown; k++) { const b = this.at(k); b.x = x - view.w * 0.5 - rand(2, 6); b.y = y; b.state = 'run'; b.vy = 0; b.a.settle() } }
  lead() { return this.birds[0] }
  /** The path he took: how high he was at x. */
  height(x: number) { const T = this.trail; if (!T.length) return 0; if (x >= T[T.length - 1].x) return T[T.length - 1].y; let lo = 0, hi = T.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; T[m].x < x ? (lo = m) : (hi = m) } const a = T[lo], b = T[hi]; return a.y + ((b.y - a.y) * clamp((x - a.x) / max(1e-3, b.x - a.x))) }
  /** A peel, a wall, bad luck: this one goes down, and who runs into it too. */
  slip(b: Bird, s = 1.6) { if (b.state === 'slip' || b.state === 'free') return; b.state = 'slip'; b.t = s * rand(0.85, 1.15); b.vy = rand(5, 8); b.vx *= 0.75; b.a.face('dizzy', s); b.a.spin = 0; fx.burst('feather', b.x, b.y + 1.4, 5, { vx: 2, vy: 3 }); fx.burst('dark', b.x, b.y + 1.2, 3, { vx: 2, vy: 3 }) }
  bump(k: number) { this.gap -= k; this.calm = 0 }
  update(dt: number, r: Runner, L: Level | null, under: (x: number, y: number, birds: boolean) => { y: number; p: Plat | null } | null, sfx: (n: string, o?: { v?: number; r?: number; x?: number }) => void) {
    const T = this.trail, l = T[T.length - 1]; if (!l || r.x > l.x + 0.12) { T.push({ x: r.x, y: r.y }); if (T.length > 420) T.splice(0, 60) } else if (r.x < l.x - 3) this.trail = [{ x: r.x, y: r.y }]
    this.mute = max(0, this.mute - dt); this.calm += dt; const rest = this.want * (view.tall ? 0.62 : 1)
    if (this.frozen > 0) { this.frozen -= dt; for (let k = 0; k < this.shown; k++) { const b = this.at(k); b.a.freeze = 0.05; if (this.frozen <= 0) b.a.freeze = 0 } this.gap += r.vx * dt; if (this.frozen <= 0) sfx('whoosh'); return }
    if (r.state === 'caught') this.gap = max(this.gap, 0.2); else if (r.state === 'ride') this.gap = damp(this.gap, this.behind, 1.2, dt); else this.gap += clamp(rest - this.gap, -2.4, 0.55 + this.slack) * dt * (this.gap > rest ? 1 : this.calm > 1 ? 1 : 0.2)
    let ahead: Bird | null = null
    for (let k = 0; k < this.shown; k++) {
      const b = this.at(k), a = b.a; b.t -= dt; b.hot = max(0, b.hot - dt)
      if (b.state === 'free' || b.state === 'stuck') { this.pose(b, dt, r); continue }
      const spread = k === 0 ? 0 : 0.35 + k * 0.62 + b.lag * 0.5, goal = min(r.x - this.gap - spread, this.stopAt - spread * 0.35), z = k === 0 ? 0.15 : ((k * 0.73) % 1.9) - 0.95
      const by = b.vy <= 0 || b.state === 'slip' ? L?.beside(b.x + 0.4, b.y) : null /* next to a fridge, or in it: past the front of it */
      if (b.state === 'slip') { if (by) b.z = damp(b.z, L!.past(by) + 0.35, 22, dt); a.mode = 'tumble'; a.spin -= dt * 9; b.vx = damp(b.vx, 1.2, 1.5, dt); b.x += b.vx * dt; b.vy -= 26 * dt; b.y += b.vy * dt; const g = under(b.x, b.y + 0.9, true); if (g && b.y < g.y) { b.y = g.y; b.vy = abs(b.vy) > 4 ? abs(b.vy) * 0.38 : 0; if (b.vy) sfx('bump', { v: 0.4, x: b.x }) } else if (!g && b.y < this.height(b.x) - 5) b.vy = 12; a.floorY = g ? g.y : -1e9; if (b.t < 0) { b.state = 'run'; a.spin = 0; a.thump(-2) } this.pose(b, dt, r); continue }
      if (this.press) a.flat = b.x > this.press[0] && b.x < this.press[1] ? 0.24 : 1
      const chase = r.state === 'caught' || r.state === 'off' ? 0 : max(r.vx, 0) * clamp((this.stopAt - spread * 0.35 - b.x) / 3), v = clamp((goal - b.x) * 2.6 + chase, -1.5, 19); b.vx = damp(b.vx, v, 7, dt); b.x += b.vx * dt; { const go = L?.aside.some((q) => q.o.visible && b.x + 1.9 > q.o.position.x - q.r && b.x - 0.7 < q.o.position.x + q.r && (!q.live || q.live())); b.z = damp(b.z, by ? max(go ? 1.75 : 0, L!.past(by) + 0.35) + (k % 3) * 0.12 : go ? 1.75 + (k % 3) * 0.12 : z, by ? 22 : go ? 10 : 2.5, dt) }
      { const back = r.x - view.w * 0.62 - 9; if (b.x < back) { b.x = back; b.vx = max(b.vx, 0); b.y = max(b.y, this.height(back)) } }
      if (L && b.state === 'air') for (const p of L.plats) if (p.solid && b.y < p.y - 0.35 && b.x > p.x0 - 1.5 && b.x < p.x0 + 2.5) { b.x = p.x0 - 1.5; b.vx = min(b.vx, 1); b.vy = max(b.vy, 6); a.flap = 1 } // the next house has a wall: up first, then on
      const tr = this.height(b.x), g = under(b.x, b.state === 'air' ? b.y + 0.35 : b.y + 0.7, true)
      const roof = L?.above(b.x + 0.5, b.y + 1.1, b.state === 'air' ? 1.9 + max(0, b.vy) * 0.13 : 1.75, true); if (roof && b.state === 'run') b.low = 0.18; else if (roof && b.vy > 0) b.z = damp(b.z, L!.past(roof) + 0.35, 24, dt)
      if (b.state === 'run') {
        if (g && g.y > b.y - 0.55) b.y = g.y; else { b.state = 'air'; b.vy = 1.5 }
        const n = under(b.x + max(1, b.vx) * 0.26 + 0.35, max(b.y, tr) + 1.3, true)
        if (b.state === 'run' && b.vx > 2) { if (n && n.y > b.y + 0.3 && n.y - b.y < 4.5) { b.vy = sqrt(2 * this.g * (n.y - b.y + (n.y - b.y < 0.7 ? 0.18 : 0.55))); b.state = 'air' } else if (!n || n.y < b.y - 2.5) { b.vy = rand(7, 9); b.state = 'air'; if (k < 4) sfx('flap', { v: 0.3, x: b.x }) } }
        if (L) for (const w of L.walls) if (w.live && w.birds && w.y0 > b.y + 0.5 && w.y0 < b.y + 2.2 && b.x + 1.4 > w.x0 && b.x < w.x1) { b.low = 0.35; if (b.hot <= 0 && b.x + 0.5 > w.x0 && b.x < w.x0 && b.seed < 0.45) { b.hot = 3; a.face('dizzy', 0.9); a.thump(4); b.vx *= 0.3; sfx('bump', { v: 0.6, x: b.x }); fx.burst('feather', b.x + 0.5, b.y + 2, 4, {}) } }
      } else { b.vy -= this.g * dt; if (!g && b.y < tr - 0.4) { b.vy = max(b.vy, 5.5); a.flap = 1 } b.y += b.vy * dt; if (g && b.vy <= 0 && b.y <= g.y) { b.y = g.y; b.state = 'run'; a.thump(clamp(-b.vy * 0.16, 0.5, 2.6)); b.vy = 0 } else if (b.y < tr - 7) b.y = tr - 7 }
      if (b.state === 'run' && ahead && ahead.state === 'slip' && abs(ahead.x - b.x) < 0.7 && b.hot <= 0 && b.seed < 0.8) { b.hot = 4; this.slip(b, 1.2); this.pile++ }
      b.low = max(0, b.low - dt); a.bow = damp(a.bow, b.low > 0 ? 0.85 : 0, 14, dt); ahead = b; this.pose(b, dt, r)
    }
  }
  private pose(b: Bird, dt: number, r: Runner) {
    if (b.state !== 'free' && r.state !== 'off' && abs(b.x - r.x) < 1.5 && b.y > r.y - 1.4 && b.y < r.y + 1.6) b.z = min(b.z, damp(b.z, r.z - 0.5 - (b.seed % 0.3), 18, dt)) // whoever is that close is behind him, or nobody sees his face
    const a = b.a; a.x = b.x; a.y = b.y; a.z = b.z; if (b.state !== 'free') { a.speed = b.vx; a.vy = b.state === 'air' || b.state === 'slip' ? b.vy : 0; if (b.state === 'run' || b.state === 'stuck') a.mode = abs(b.vx) > (a.mode === 'run' ? 0.2 : 0.7) ? 'run' : 'stand'; else if (b.state === 'air') a.mode = 'air'; a.look = r.a.headAt; if (b.state !== 'slip') a.spin = 0 }
    if (this.mute > 0 && b.i < 6) a.talk(0.1); a.update(dt)
  }
  /** Where a lampshade sits, for those who wear one. */
  shadeAt(f: (b: Bird) => void) { for (let k = 0; k < min(this.shown, 14); k++) if (this.birds[k].shade) f(this.birds[k]) }
  draw() { this.herd.begin(); this.mass.begin(); const n = this.shown, l = view.x - view.w * 0.8 - 2, r = view.x + view.w * 0.8 + 2; for (let k = 0; k < n; k++) { const b = this.at(k); if (b.x < l || b.x > r) continue; b.a.write(b.i < 16 ? this.herd : this.mass) } this.herd.end(); this.mass.end() }
}
void DEFS
