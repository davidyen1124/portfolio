// Before 2012 the page is white, and then it ends. 3,214 recruiters. He turns round.
import * as THREE from 'three'
import { Crowd } from '../crowd'
import { fx } from '../fx'
import { Q, base, view } from '../gfx'
import { input } from '../input'
import { Level } from '../level'
import { PaperWay, letter, measure, print } from '../paperway'
import { sound } from '../sound'
import { Spring, clamp, damp, max, min, rand, ss } from '../util'

const W = 54, STOP = 52.3
export class Edge extends Level {
  len = W; floor = 'paper' as const; bare = true
  private way = new PaperWay(W, -27, 40, 20); step = 0; private s = 0; private letters: { o: THREE.Object3D; x: number; y: number; w: number; s: Spring; up: boolean }[] = []; private rise = 0; private crowd!: Crowd; private sea = -1
  /** Everything has been said. */
  onCard: (gone?: boolean) => void = () => {}; onSea: () => void = () => {}; onStop: () => void = () => {}; onLeap: () => void = () => {}; ready = () => true; private said = false; private drop0 = 0
  make() {
    const G = this.go, R = G.run; this.way.put(this.x0, { name: '', role: '', when: '', what: '' })
    this.way.root.children.forEach((c) => { if ((c as THREE.Group).isGroup) c.visible = false })
    const line = (t: string, s: number, x: number, y: number, z: number) => { const m = print(t, 'serif', s); m.position.set(this.x0 + x, y, z); this.root.add(m) }; line('Education', 1.5, 9.5, 3.7, -5.4); line('Tamkang University', 1, 9.5, 2.35, -5.4); line('B.S. Computer Science, 2015', 0.62, 9.5, 1.45, -5.4)
    this.page(17, 0.85, 'school'); this.at(27, () => G.say('edge', { over: true }))
    // the sea
    const n = [1200, 2200, 3214, 3214][Q.level]; this.crowd = new Crowd(n, 'ostrich', (i) => { const d = 2.7 + ((i * 0.569840291) % 1) ** 1.2 * 20, y = d < 7 ? 0 : 20 - Math.sqrt(400 - (d - 7) ** 2); return [this.x0 - 24 + ((i * 0.7548776662) % 1) * 77, y, -d, rand(0.92, 1.14)] }, 1); this.crowd.mesh.position.x = -90; this.crowd.mesh.visible = false; this.root.add(this.crowd.mesh)
    this.address()
    this.tick((dt) => this.play(dt, R))
  }
  /** Laid once, and again when the phone is turned. */
  private address() {
    // the address, two rows of it, under the page
    // (three rows on an upright screen, or he and they would be tiny)
    for (const l of this.letters) { this.root.remove(l.o); l.o.traverse((c) => (c as THREE.Mesh).geometry?.dispose()) } this.letters = []; const T = (this.tall = view.tall), rows = T ? ['davidyen', '1124', '@gmail.com'] : ['davidyen1124', '@gmail.com'], wide = T ? 6.8 : 16.5, size = wide / measure(rows[T ? 2 : 0], 'puff', 1), cx = T ? STOP - 1.3 - wide / 2 : 42.2, last = rows.length - 1; this.row = rows[0]; this.from = cx - wide / 2; this.wide = wide
    rows.forEach((t, r) => { let x = cx - measure(t, 'puff', size) / 2; for (const c of t) { const w = measure(c, 'puff', size), o = letter(c, 'puff', size, r === last ? '#ff8f9f' : '#ffd23d', T ? 0.32 : 0.5); o.position.set(this.x0 + x, -9, -1.75); o.visible = false; this.root.add(o); this.letters.push({ o, x: this.x0 + x + w / 2, y: size * 0.869 * (last - r), w, s: new Spring(0, 120, 9), up: false }); x += w } }); this.size = size
    /* the lowest tail of the last row stands on the paper */ const n = this.letters.length - rows[last].length, low = min(...this.letters.slice(n).map((l) => { const g = (l.o.children[0] as THREE.Mesh).geometry; g.computeBoundingBox(); return g.boundingBox!.min.y })); for (const l of this.letters) l.y -= low + 0.02
  }
  private size = 2; private tall = false; private row = ''; private from = 0; private wide = 0; private st: 0 | 1 | 2 | 3 = 0; private asp = 0
  /** On which letter of the first row number i stands. */
  private spot(i: number) { return this.tall ? (i * 2) % this.row.length : (i * 5 + 2) % 12 }
  private get up() { return min(this.go.flock.shown, this.tall ? 4 : 14) }
  private next() { this.step++; this.s = 0 }
  private play(dt: number, R: Level['go']['run']) {
    const G = this.go, F = G.flock, a = R.a, J = F.lead(), x = R.x - this.x0; this.s += dt; const s = this.s
    this.speed = x > 27 ? 4.3 : 6.4; if (this.step < 9 && view.tall !== this.tall) { this.address(); if (this.step >= 5) { this.t2 = 0; F.birds.forEach((b, i) => { if (i < this.up) { b.state = 'free'; b.t = b.x } else { b.state = 'run'; b.x = this.x0 + 30 - i * 0.3; /* not in front of the letters */ b.y = b.vx = b.vy = 0; b.a.settle() } }) } } if (this.st && view.aspect !== this.asp) this.stage(this.st, 0, 9)
    if (x > 24 && this.sea < 0) { this.sea = 0; this.onSea(); this.crowd.mesh.visible = true; F.stopAt = this.x0 + STOP - 3.4; G.loop('stampede', 0.6) }
    if (this.sea >= 0 && this.sea < 1) { this.sea = min(1, this.sea + dt / 5.5); this.crowd.mesh.position.x = -84 * (1 - this.sea) ** 1.5; if (Math.random() < dt * 5) G.shake(0.12) } else if (this.sea === 1) { this.sea = 2; G.loop('stampede', 0) }
    if (this.step === 0) { if (x < STOP) return; this.next(); this.onStop(); R.state = 'off'; R.x = this.x0 + STOP; R.vx = R.vy = 0; Object.assign(a, { x: R.x, mode: 'stand', speed: 0, vy: 0, bow: 0.5, panic: 1, spin: 0, pitch: 0 }); a.face('shock', 1.2); a.thump(3); G.sfx('slide'); fx.burst('sheet', R.x + 0.8, 0.1, 5, { vx: 3, vy: 2 }); sound.hush(); void sound.play(''); this.stage(1, -0.4, 1.5); return }
    // whoever arrives in the air comes down first
    if (R.y > 0) { this.drop0 += 36 * dt; R.y = max(0, R.y - this.drop0 * dt); a.y = R.y; a.mode = R.y > 0 ? 'air' : 'stand'; if (R.y === 0) { a.thump(3); G.sfx('landpaper') } }
    // hanging on, then turning round
    if (this.step === 1) { a.bow = 0.5 * Math.cos(s * 7) * (1 - ss(0.5, 1.1, s)); a.look = new THREE.Vector3(R.x + 3, -2, 1); if (s > 1.35) { this.next(); a.look = J.a.headAt; a.panic = 0; a.bow = 0 } }
    else if (this.step === 2) { a.dir = -1; a.yaw = damp(a.yaw, -Math.PI / 2 + 0.72, 9, dt); if (s > 0.9 && s - dt <= 0.9) { a.mood('angry'); a.face('shout', 1.2); a.thump(-4); sound.say('what', { over: true }); for (const b of F.birds.slice(0, F.shown)) { b.a.thump(rand(2, 5)); b.a.face('shock', 1.4) } } if (s > 2.9) { this.next(); a.mood('smug') } }
    else if (this.step === 3) { J.a.bow = 0.25 * ss(0, 0.5, s); if (s - dt <= 0.3 && s > 0.3) { J.a.face('scared', 2.2); sound.say('email', { over: true }) } if (s > 2.5) { this.next(); J.a.bow = 0 } }
    else if (this.step === 4) { if (s - dt <= 0.5 && s > 0.5) { sound.say('standing', { over: true }); a.look = new THREE.Vector3(R.x - 5, 0, 0.5) } if (s > 1.9) { this.next(); this.stage(2, 0, 1.3); F.stopAt = this.x0 + 31.5; G.sfx('avalanche'); G.sfx('stretch'); void sound.play('edge'); const f = F.birds.slice(0, this.up); f.forEach((b, i) => { b.state = 'free'; const l = this.letters[this.spot(i)]; b.vx = l.x - b.x; b.t = b.x; b.low = l.x }) } }
    if (this.step >= 5 && this.step < 10) {
      this.rise = min(1, this.rise + dt / 1.7); if (this.rise < 1) { G.shake(0.22); if (Math.random() < dt * 30) fx.burst('sheet', this.x0 + this.from + rand(0, this.wide), 0.2, 1, { vy: 5, spread: 3 }) }
      const k = this.rise, H = this.size * 0.74; this.letters.forEach((l, i) => { const u = clamp(k * 1.5 - (i % 12) * 0.04), y = -H * 1.2 - (l.y + H * 1.2) * 0 + (l.y + H * 1.2) * (1 - (1 - u) ** 3); l.o.visible = u > 0; l.s.to(0, dt); l.o.position.y = y + max(-0.15, l.s.x); if (u >= 1 && !l.up) { l.up = true; l.s.v = 3; if (i % 3 === 0) G.sfx('pop', { v: 0.4, r: 0.8 + (i % 12) * 0.05 }) } })
      F.birds.slice(0, this.up).forEach((b, i) => { const n = this.spot(i), l = this.letters[n], g = ss(0, 0.45, this.t2); b.x = b.t + (l.x - b.t) * g; b.z = damp(b.z, -1.5, 4, dt); b.y = max(0, l.o.position.y + (/[dhit1-9]/.test(this.row[n]) ? H * 1.02 : H * 0.74)) * ss(0.1, 0.5, this.t2) + 0.9 * Math.abs(Math.sin(min(1, this.t2 * 1.4) * 3.14)); b.vx = 0; b.a.mode = this.step > 7 ? 'dance' : 'stand'; b.a.speed = 0; b.a.vy = 0; b.a.look = this.step < 8 && s < 3 ? new THREE.Vector3(l.x, l.o.position.y, 1) : a.headAt }); this.t2 += dt
    }
    if (this.step === 5) { if (s > 1.5 && s - dt <= 1.5) { sound.say('ohhh', { over: true }); G.sfx('gasp'); for (const b of F.birds) b.a.face('shock', 1.6) } if (s > 3) this.next() }
    else if (this.step === 6) { if (s - dt <= 0.1 && s > 0.1) { a.look = J.a.headAt; a.face('shout', 1.4); a.thump(-3); sound.say('justask', { over: true }) } if (s > 2.1) this.next() }
    else if (this.step === 7) { if (s - dt <= 0.1 && s > 0.1) { sound.say('wedid', { over: true }) } if (s > 1.9) { this.next(); G.sfx('cheer'); G.sfx('confetti'); G.sfx('partyhorn'); for (const b of F.birds) b.a.mood('joy'); a.mood('joy'); a.mode = 'stand'; for (const x of [34, 39, 44, 49]) fx.burst('confetti', this.x0 + x, 5, 36, { vy: 7, spread: 7 }) } }
    else if (this.step === 8) { if (Math.random() < dt * 1.6) fx.burst('confetti', this.x0 + rand(34, 52), 6, 14, { vy: 3, spread: 5 }); if (Math.random() < dt) this.letters[(Math.random() * this.letters.length) | 0].s.v = 5; a.mood('happy'); a.look = null; if (s > 0.8 && !this.said) { this.said = true; this.onCard() } if ((s > 6 || (s > 1.6 && input.take('jump', 0.3))) && this.ready()) { this.next(); a.dir = 1; this.stage(3, 0, 2.2); this.onCard(true); sound.say('after', { over: true }); a.look = new THREE.Vector3(R.x + 5, -1, 3); a.bow = 0.15 } }
    else if (this.step === 9) { a.yaw = damp(a.yaw, 0.76, 8, dt); if (s > 2.5) { this.next(); this.onLeap() } }
    const sp = sound.speaking; if (sp?.who === 'david') a.talk(0.12); else if (sp?.who === 'janet') J.a.talk(0.12);
  }
  private t2 = 0
  /** 1: he and Janet. 2: the whole address. 3: he and what comes after the page. */
  private stage(n: 1 | 2 | 3, _y: number, k: number) { this.st = n; this.asp = view.aspect; const b = base(), w = b * view.aspect; if (n !== 2) this.cam({ x: this.x0 + STOP + (n === 1 ? -1.2 : 0.6), y: 0, zoom: view.tall ? 0.9 : 0.82, k, rise: 0 }); else if (this.tall) this.cam({ x: this.x0 + STOP - 3.6, y: 0, zoom: max(9.9 / w, 13 / b), k, rise: view.tall ? -0.03 : 0.14 }); else { const z = max(20.5 / w, (innerHeight < 421 ? 11.9 : 11) / b); /* low screens: the recruiters on the letters keep their heads */ this.cam({ x: this.x0 + (view.tall ? 43.2 : 43.6), y: 0, zoom: z, k, rise: view.tall ? 0.2 : innerHeight < 421 ? 0.01 : 0.1 /* on a low screen the birds stand under the counters */ }) } }
  cam: (f: { x: number; y: number; zoom: number; k: number; rise: number }) => void = () => {}
  drop() { super.drop(); this.way.drop() }
  leave() { this.go.flock.stopAt = Infinity; this.go.loop('stampede', 0) }
}
