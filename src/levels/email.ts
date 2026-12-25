// The last page of the résumé. Nobody ever reads this one: 3,214 recruiters stand on his address and ask for it.
import * as THREE from 'three'
import { Crowd } from '../crowd'
import { fx } from '../fx'
import { Q, base, camera, renderer, view } from '../gfx'
import { hud } from '../hud'
import { input } from '../input'
import { Level } from '../level'
import { PaperWay, ahead, letter, measure, print } from '../paperway'
import { drawn } from '../print'
import { sound } from '../sound'
import { Spring, clamp, cos, damp, max, min, rand, ss } from '../util'

const STOP = 52.3
/** A white page that ends: he runs up to its edge and hangs on. */
export class Email extends Level {
  floor = 'paper' as const; bare = true; step = 0; private s = 0; private way!: PaperWay; private drop0 = 0
  cam: (f: { x: number; y: number; zoom: number; k: number; rise: number }) => void = () => {}; onStop: () => void = () => {}
  /** The sheet, and what is printed at its start. */
  private paper() {
    this.way = new PaperWay(this.len, -27, 40, 20); this.way.put(this.x0, { name: '', role: '', when: '', what: '' }, true /* none of that is shown here */); this.way.root.children.forEach((c) => { if ((c as THREE.Group).isGroup) c.visible = false })
    this.lines.forEach(([t, s], i) => { const m = print(t, 'serif', s); m.position.set(this.x0 + 9.5, [3.7, 2.35, 1.45][i], -5.4); this.root.add(m) })
  }
  private next() { this.step++; this.s = 0 }
  private arrive() {
    const G = this.go, R = G.run, a = R.a; this.next(); this.onStop(); R.state = 'off'; R.x = this.x0 + this.stop; R.vx = R.vy = 0; Object.assign(a, { x: R.x, mode: 'stand', speed: 0, vy: 0, bow: 0.5, panic: 1, spin: 0, pitch: 0 })
    a.face('shock', 1.2); a.thump(3); G.sfx('slide'); fx.burst('sheet', R.x + 0.8, 0.1, 5, { vx: 3, vy: 2 }); sound.hush(); void sound.play('')
  }
  /** Whoever arrives in the air comes down first. */
  private down(dt: number) { const R = this.go.run, a = R.a; if (R.y <= 0) return; this.drop0 += 36 * dt; R.y = max(0, R.y - this.drop0 * dt); a.y = R.y; a.mode = R.y > 0 ? 'air' : 'stand'; if (R.y === 0) { a.thump(3); this.go.sfx('landpaper') } }
  /** Arms going round, looking down. True when he has his balance back. */
  private teeter() { const a = this.go.run.a, s = this.s; a.bow = 0.5 * cos(s * 7) * (1 - ss(0.5, 1.1, s)); a.look = new THREE.Vector3(a.x + 3, -2, 1); if (s < 1.35) return false; a.panic = 0; a.bow = 0; return true }
  private close(dx: number, k: number, rise = 0) { this.cam({ x: this.x0 + this.stop + dx, y: 0, zoom: view.tall ? 0.9 : 0.82, k, rise }) }
  private lips() { const who = sound.speaking?.who; if (who === 'david') this.go.run.a.talk(0.12); else if (who === 'janet') this.go.flock.lead().a.talk(0.12) }
  len = 54; private stop = STOP; private letters: { o: THREE.Object3D; x: number; y: number; w: number; s: Spring; up: boolean }[] = []; private rise = 0; private crowd!: Crowd; private sea = -1; private said = false; private back = false
  onSea: () => void = () => {}; /** Everything has been said: his address, and three buttons. */ onCard: () => void = () => {}; onHome: () => void = () => {}
  /** The pages Janet has, and him getting them. */
  lost: () => string[] = () => []; found: (ids: string[]) => void = () => {}
  private lines: [string, number][] = [['Contact', 1.5], ['David Yen', 1], ['Full-stack engineer, 11+ years', 0.62]]
  /** The rows of the address: three on an upright screen, or he and they would be tiny. */
  private plan() { const T = view.tall, rows = T ? ['davidyen', '1124', '@gmail.com'] : ['davidyen1124', '@gmail.com'], wide = T ? 6.8 : 16.5; return { T, rows, wide, size: wide / measure(rows[T ? 2 : 0], 'puff', 1), deep: T ? 0.32 : 0.5 } }
  load() { const { rows, size, deep } = this.plan(); return ahead([...this.lines.map(([t, s]) => [t, 'serif', s] as [string, 'serif', number]), ...[...rows.join('')].map((c) => [c, 'puff', size, deep] as [string, 'puff', number, number])]) }
  make() {
    const G = this.go, R = G.run; this.paper()
    this.at(3, () => G.say('p_last', { over: true }))
    // the sea
    const n = [1200, 2200, 3214, 3214][Q.level]; this.crowd = new Crowd(n, 'ostrich', (i) => { const d = 2.7 + ((i * 0.569840291) % 1) ** 1.2 * 20, y = d < 7 ? 0 : 20 - Math.sqrt(400 - (d - 7) ** 2); const u = (i * 0.7548776662) % 1; const x = -24 + u * (77 - d * 0.3) + (u > 0.88 ? rand(0, 60) * (u - 0.88) * (1 - d / 30) : 0) /* they come running, not marching: the fastest of the front rows first */; return [this.x0 + (x > 53.4 ? 53.4 - rand(0, 5) : x) /* nobody stands beside the paper */, y, -d, rand(0.92, 1.14)] }, 1); { const s = new THREE.Mesh(new THREE.PlaneGeometry(80, 3.4), new THREE.MeshBasicMaterial({ map: drawn('sea shade', 1024, 64, (c, w, h) => { c.clearRect(0, 0, w, h); for (let i = 0; i < 260; i++) { c.fillStyle = 'rgba(43,29,23,.13)'; c.beginPath(); c.ellipse(rand(0, w), rand(h * 0.2, h * 0.72), rand(6, 20), rand(4, 10), 0, 0, 7); c.fill() } }), transparent: true, depthWrite: false })); s.rotation.x = -Math.PI / 2; s.position.set(this.x0 + 14, 0.012, -2.9); this.crowd.mesh.add(s) } this.crowd.mesh.position.x = -90; this.crowd.mesh.visible = false; this.root.add(this.crowd.mesh)
    this.address()
    this.tick((dt) => this.play(dt, R))
  }
  /** Laid once, and again when the phone is turned. */
  private address() {
    // the address, two rows of it, under the page
    for (const l of this.letters) { this.root.remove(l.o); l.o.traverse((c) => (c as THREE.Mesh).geometry?.dispose()) } this.letters = []; const { T, rows, wide, size, deep } = this.plan(); this.tall = T; const cx = T ? STOP - 1.3 - wide / 2 : 42.2, last = rows.length - 1; this.row = rows[0]; this.from = cx - wide / 2; this.wide = wide
    rows.forEach((t, r) => { let x = cx - measure(t, 'puff', size) / 2; for (const c of t) { const w = measure(c, 'puff', size), o = letter(c, 'puff', size, r === last ? '#ff8f9f' : '#ffd23d', deep); o.position.set(this.x0 + x, -9, -1.75); o.visible = false; this.root.add(o); this.letters.push({ o, x: this.x0 + x + w / 2, y: size * 0.869 * (last - r), w, s: new Spring(0, 120, 9), up: false }); x += w } }); this.size = size
    /* the lowest tail of the last row stands on the paper */ const n = this.letters.length - rows[last].length, low = min(...this.letters.slice(n).map((l) => { const g = (l.o.children[0] as THREE.Mesh).geometry; g.computeBoundingBox(); return g.boundingBox!.min.y })); for (const l of this.letters) l.y -= low + 0.02
  }
  private size = 2; private tall = false; private row = ''; private from = 0; private wide = 0; private st: 0 | 1 | 2 | 3 = 0; private asp = 0
  /** On which letter of the first row number i stands. */
  private spot(i: number) { return this.tall ? (i * 2) % this.row.length : (i * 5 + 2) % 12 }
  private get up() { return min(this.go.flock.shown, this.tall ? 4 : 12 /* one on each letter */) }
  private play(dt: number, R: Level['go']['run']) {
    const G = this.go, F = G.flock, a = R.a, J = F.lead(), x = R.x - this.x0; this.s += dt; const s = this.s
    this.speed = x > 27 ? 4.3 : 6.4; if (this.step < 9 && view.tall !== this.tall) { this.address(); if (this.step >= 5) { this.t2 = 0; F.birds.forEach((b, i) => { if (i < this.up) { b.state = 'free'; b.t = b.x } else { b.state = 'run'; b.x = this.x0 + 30 - i * 0.3; /* not in front of the letters */ b.y = b.vx = b.vy = 0; b.a.settle() } }) } } if (this.st && view.aspect !== this.asp) this.stage(this.st, 9)
    if (x > 18 && this.sea < 0) { this.sea = 0; this.onSea(); this.crowd.mesh.visible = true; F.stopAt = this.x0 + STOP - 3.4; G.loop('stampede', 0.6) }
    if (this.sea >= 0 && this.sea < 1) { this.sea = min(1, this.sea + dt / 5.5); this.crowd.mesh.position.x = -84 * (1 - this.sea) ** 1.5; if (Math.random() < dt * 5) G.shake(0.12) } else if (this.sea === 1) { this.sea = 2; G.loop('stampede', 0) }
    if (this.step === 0) { if (x >= STOP) { this.arrive(); this.stage(1, 1.5) } return }
    if (this.step < 10) this.down(dt)
    // hanging on, then turning round
    if (this.step === 1) { if (this.teeter()) { this.next(); a.look = J.a.headAt } }
    else if (this.step === 2) { a.dir = -1; a.yaw = damp(a.yaw, -Math.PI / 2 + 0.72, 9, dt); if (s > 0.9 && s - dt <= 0.9) { a.mood('angry'); a.face('shout', 1.2); a.thump(-4); sound.say('what', { over: true }); for (const b of F.birds.slice(0, F.shown)) { b.a.thump(rand(2, 5)); b.a.face('shock', 1.4) } } if (s > 2.9) { this.next(); a.mood('smug') } }
    else if (this.step === 3) { J.a.bow = 0.25 * ss(0, 0.5, s); if (s - dt <= 0.3 && s > 0.3) { J.a.face('scared', 2.2); sound.say('email', { over: true }) } if (s > 2.5) { this.next(); J.a.bow = 0 } }
    else if (this.step === 4) { if (s - dt <= 0.5 && s > 0.5) { sound.say('standing', { over: true }); a.look = new THREE.Vector3(R.x - 5, 0, 0.5) } if (s > 1.9) { this.next(); this.stage(2, 1.3); F.stopAt = this.x0 + 31.5; G.sfx('avalanche'); G.sfx('stretch'); void sound.play('edge'); const f = F.birds.slice(0, this.up); f.forEach((b, i) => { b.state = 'free'; const l = this.letters[this.spot(i)]; b.vx = l.x - b.x; b.t = b.x; b.low = l.x }) } }
    if (this.step >= 5 && this.step < 10) {
      this.rise = min(1, this.rise + dt / 1.7); if (this.rise < 1) { G.shake(0.22); if (Math.random() < dt * 30) fx.burst('sheet', this.x0 + this.from + rand(0, this.wide), 0.2, 1, { vy: 5, spread: 3, z: -2.6 }) /* behind the letters */ }
      const k = this.rise, H = this.size * 0.74; this.letters.forEach((l, i) => { const u = clamp(k * 1.5 - (i % 12) * 0.04), y = -H * 1.2 - (l.y + H * 1.2) * 0 + (l.y + H * 1.2) * (1 - (1 - u) ** 3); l.o.visible = u > 0; l.s.to(0, dt); l.o.position.y = y + max(-0.15, l.s.x); if (u >= 1 && !l.up) { l.up = true; l.s.v = 3; if (i % 3 === 0) G.sfx('pop', { v: 0.4, r: 0.8 + (i % 12) * 0.05 }) } })
      F.birds.slice(0, this.up).forEach((b, i) => { const n = this.spot(i), l = this.letters[n], g = ss(0, 0.45, this.t2); b.x = b.t + (l.x - b.t) * g; b.z = damp(b.z, -1.5, 4, dt); b.y = max(0, l.o.position.y + (/[dhit]/.test(this.row[n]) ? H * 1.02 : /\d/.test(this.row[n]) ? H * 0.95 : /[vy]/.test(this.row[n]) ? H * 0.74 : H * 0.81)) * ss(0.1, 0.5, this.t2) + 0.9 * Math.abs(Math.sin(min(1, this.t2 * 1.4) * 3.14)); b.vx = 0; b.a.mode = this.step > 7 ? 'dance' : 'stand'; b.a.speed = 0; b.a.vy = 0; b.a.look = this.step < 8 && s < 3 ? new THREE.Vector3(l.x, l.o.position.y, 1) : a.headAt }); this.t2 += dt
    }
    if (this.step >= 5 && this.step < 9 && this.rise === 1) { if (!this.said) { this.said = true; this.onCard() } this.tap() } // the buttons come with the address, the talking goes on above them
    if (this.step === 5) { if (s > 1.5 && s - dt <= 1.5) { sound.say('ohhh', { over: true }); G.sfx('gasp'); for (const b of F.birds) b.a.face('shock', 1.6) } if (s > 3) this.next() }
    else if (this.step === 6) { if (s - dt <= 0.1 && s > 0.1) { a.look = J.a.headAt; a.face('shout', 1.4); a.thump(-3); sound.say('justask', { over: true }) } if (s > 2.1) this.next() }
    else if (this.step === 7) { if (s - dt <= 0.1 && s > 0.1) { sound.say('wedid', { over: true }) } if (s > 1.9) { this.next(); G.sfx('cheer'); G.sfx('confetti'); G.sfx('partyhorn'); for (const b of F.birds) b.a.mood('joy'); a.mood('joy'); a.mode = 'stand'; for (const x of [34, 39, 44, 49]) fx.burst('confetti', this.x0 + x, 5, 36, { vy: 7, spread: 7 }) } }
    else if (this.step === 8) {
      if (Math.random() < dt * 1.6) fx.burst('confetti', this.x0 + rand(34, 52), 6, 14, { vy: 3, spread: 5 }); if (Math.random() < dt) this.letters[(Math.random() * this.letters.length) | 0].s.v = 5; a.mood('happy'); a.look = null
      if (s > 1.1 && !this.back) this.giveBack()
      if (s > 11 || (s > (this.back && this.lost().length ? 5 : 2.2) && input.take('jump', 0.3))) { this.found(this.lost()); this.next(); hud.address(null); a.dir = 1; this.stage(3, 2.2); sound.say('home', { over: true }); a.face('shock', 1.4); a.thump(-4); a.look = new THREE.Vector3(R.x + 5, 1, 3) }
    } else if (this.step === 9) { a.yaw = damp(a.yaw, 0.76, 8, dt); if (s > 2) { this.next(); R.fire(R.x + 16, 5, 3.4, 1.7, { spin: true }); G.sfx('boing'); G.bark('whee'); this.after(0.5, () => this.onHome()) } }
    this.lips()
  }
  /** The letters are a link, as big as they look. */
  private tap() { const c = renderer.domElement.getBoundingClientRect(), at = (x: number, y: number) => { const p = new THREE.Vector3(x, y, -1.5).project(camera); return [c.left + ((p.x + 1) / 2) * c.width, c.top + ((1 - p.y) / 2) * c.height] as const }, x = this.x0 + this.from, top = max(...this.letters.map((l) => l.y)) + this.size * 0.74; hud.address([...at(x, top), ...at(x + this.wide, 0)]) }
  /** What he didn't catch she picked up. All of it comes flying. */
  private giveBack() {
    this.back = true; const G = this.go, R = G.run, J = G.flock.lead(), ids = this.lost(), n = min(ids.length, 12); if (!n) return
    sound.say('dropped', { over: true }); J.a.thump(-3); const far = R.x - J.x
    for (let i = 0; i < n; i++) { const own = ids.filter((_, k) => k % n === i), t = 0.5 + i * 0.13; this.after(t, () => fx.burst('sheet', J.x + 0.4, J.y + 1.7, 1, { vx: far * 2.45, vy: (0.55 - J.y) * 2.5, spread: 0.6, z: 0.6, life: 1 })); this.after(t + 0.85, () => { this.found(own); if (i % 4 === 0) R.a.thump(2) }) }
  }
  private t2 = 0
  /** 1: he and Janet. 2: the whole address. 3: he, on his way. */
  private stage(n: 1 | 2 | 3, k: number) { this.st = n; this.asp = view.aspect; const b = base(), w = b * view.aspect; if (n !== 2) this.close(n === 1 ? -1.2 : 0.6, k, n === 1 ? 0 : innerHeight < 421 ? 0.08 : 0.03 /* his feet stay above the buttons */); else if (this.tall) this.cam({ x: this.x0 + STOP - 3.6, y: 0, zoom: max(9.9 / w, 13 / b), k, rise: innerHeight < 640 ? 0.02 : -0.03 }); else { const z = max(20.5 / w, (innerHeight < 421 ? 11.9 : 11) / b); /* low screens: the recruiters on the letters keep their heads */ this.cam({ x: this.x0 + (view.tall ? 43.2 : 43.6), y: 0, zoom: z, k, rise: view.tall ? 0.2 : innerHeight < 421 ? 0.01 : 0.1 /* on a low screen the birds stand under the counters */ }) } }
  leave() { this.go.flock.stopAt = Infinity; this.go.loop('stampede', 0) }
  drop() { super.drop(); this.way?.drop(); hud.address(null) }
}
