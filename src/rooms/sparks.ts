// 2012 to 2015. His own company, at his student desk: four apps, 150,000 phones, an instrument that is one of the apps, two first prizes, the very beginning.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { Flock } from '../flock'
import { sound } from '../sound'
import { F, cover, paper, pic, print, text } from '../prints'
import { meshes, view } from '../gfx'
import { burst, sparks } from '../fx'
import { keycap } from '../gadgets'
import { breathe } from '../warm'
import { clamp, coarse, ease, lerp, rad, rnd } from '../util'

const PENTA = [-12, -10, -8, -5, -3, 0, 2, 4, 7, 9, 12, 14, 16]
const APPS: [string, string, string][] = [['Chinese Band', '#b3261e', '筝'], ['Friendly Restaurant', '#e8842c', '♥'], ['App 3', '#2a7de1', '3'], ['App 4', '#6a3fb5', '4']]
const ZX = 15.6
export class Sparks extends Room {
  models = ['w_sparks', 'oldphone', 'counter', 'guzheng', 'trophy', 'rosette', 'tapedeck', 'keycap', 'bulb', 'pipelamp', 'notebook', 'penpot']
  noises = ['zap', 'spark', 'dominoes', 'tick', 'ticks', 'ratchet', 'pluck', 'cheer', 'clunk', 'ff', 'ding', 'party', 'clap', 'boing', 'plastic', 'smash']
  label: [string, string] = ['SPARKS LAB', 'Indie Android Developer · 2012 to 2015']
  title: [string, string] = ['Sparks Lab', '2012 to 2015']
  music = 'caper'
  lines = ['sparks', 'apps', 'installs', 'band', 'food', 'deck', 'ff']
  spots: [number, number, string][] = [[1.8, 1.8, 'sparks'], [24.2, 1.6, 'deck']]
  private rain!: Flock; private drops = 0; private dropT = 0
  onPlay: () => void = () => {}
  private name: Thing[] = []; private flick = 0
  private phones: Thing[] = []; private down = false
  private tally!: Thing; private n = 0; private rate = 0; private shown = new Float32Array(6); private lastTick = 0; private full = false
  private zheng!: Thing; private lastNote = -1; private notes = 0; private strings: number[] = []
  private play!: Thing; private pressed = 0

  async build() {
    this.name = this.word('w_sparks', 5.9, 3.55, -4.5, 0.72, { sound: 'glass', blob: false }); this.name.forEach((t) => { t.pin(); t.keep = true; t.onQuack = (f) => { this.flick = 1; sound.hit('zap', t.x, 0.6); for (let i = 0; i < 6; i++) sparks.add(t.x + rnd(-0.6, 0.6), 4.6, -4.1, rnd(-2, 2), rnd(-1, 3), rnd(0, 3), 0.8, 0.12, '#ffd98a', { g: -12 }); if (f > 8) t.loose(rnd(-1, 1), 1, 5); return f > 8 } })

    await breathe()
    // four apps, standing in a row
    for (let i = 0; i < 4; i++) {
      const t = this.put('oldphone', { at: [4.0 + i * 0.92, 0, -0.05], turn: 62, scale: 1.25, mass: 0.35, sound: 'plastic' }), [a, c, k] = APPS[i]
      this.face(t, 'screen', print(300, 500, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, c); q.addColorStop(1, '#0c0c10'); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(80, 110, 140, 140, 28); g.fill(); text(g, k, w / 2, 214, 96, { align: 'center', color: c }); text(g, a, w / 2, 326, 48, { align: 'center', color: '#fff', max: w - 30 }); text(g, 'INSTALL', w / 2, 420, 46, { align: 'center', color: '#fff', weight: 800 }) }), 1.1)
      this.phones.push(t)
      const go = () => { if (this.down) return false; this.down = true; sound.hit('dominoes', t.x); once('apps', { wait: 3, urgent: true }); this.phones.forEach((q, j) => after(j * 0.16, () => { q.kick(6.5, 1.5, rnd(-0.6, 0.8), 0.7); burst(q.x, 1.4, 0.2, 18, 7, [APPS[j][1], '#fff'], 0.7, 0.13); sound.note('pluck', [0, 4, 7, 12][j], q.x, 1); babies.burst(1, q.x, 1.4, 0, 10) })); after(0.7, () => fact('apps')); return true }
      t.onTouch = go; t.onPoke = go; t.onQuack = (f) => { if (f > 2) go() }
    }

    await breathe()
    // the counter: 150,000 and no brake
    this.tally = this.put('counter', { at: [9.4, 0, -0.02], kind: 'fixed', mass: 5, sound: 'metal',  }); this.tally.solid = true
    const count = () => { if (!this.rate && !this.full) { this.rate = 3; sound.hit('ratchet', this.tally.x); after(0.5, () => once('installs', { wait: 6 })) } }
    this.tally.onLand = count; this.tally.onStand = count; this.tally.onPoke = () => { count(); return true }

    await breathe()
    // the instrument
    this.zheng = this.put('guzheng', { at: [ZX, 0, -0.1], kind: 'fixed', mass: 9, sound: 'none',  }); this.zheng.solid = true
    this.zheng.onLand = (v) => { this.pluck(0, clamp(v / 14, 0.5, 1)); this.pluck(2, 0.6); this.pluck(4, 0.5); if (v > 3) duck.launch(duck.vx, 13.5) }
    this.pads.push({ x0: this.zheng.x - this.zheng.half.x, x1: this.zheng.x + this.zheng.half.x, y: this.zheng.mid.y + this.zheng.half.y, z0: -1.4, z1: 1.2, up: 9, hit: () => { if (Math.random() < 0.4) sound.note('pluck', PENTA[(Math.random() * PENTA.length) | 0], this.zheng.x, 0.5) } })
    this.rain = await Flock.of('oldphone', this.id, coarse ? 34 : 70, { scale: 0.62, r: 0.3, h: 0.32, mass: 0.12, bounce: 0.3, shadow: !coarse, life: 24 })
    this.zheng.onPoke = () => { this.pluck(Math.floor(rnd(-3, 4)), 0.8); return true }

    ;[[19.65, 'MOBILE HERO', '1st · 2012'], [21.05, 'IDEAS SHOW', '1st · 2013']].forEach(([x, a, b], i) => {
      const t = this.put('trophy', { at: [x as number, 0.9, -2.5], scale: 0.62, turn: i ? -10 : 8, mass: 2.6, sound: 'metal', shape: 'hull' })
      this.face(t, 'print', print(420, 150, (g, w, h) => { g.fillStyle = '#c9a45a'; g.fillRect(0, 0, w, h); text(g, a as string, w / 2, 66, 48, { align: 'center', max: 390 }); text(g, b as string, w / 2, 126, 46, { align: 'center' }) }))
    })

    await breathe()
    // the way home
    this.play = this.put('tapedeck', { at: [26.0, 0, -0.5], turn: -10, kind: 'fixed', mass: 9, sound: 'plastic',  }); this.play.solid = true
    const key = this.put('keycap', { at: [24.3, 0, 0], tilt: [14, 0, 0], scale: 1.35, kind: 'fixed', mass: 5, sound: 'plastic', shape: { boxes: [[0, 0.68, 0, 1.05, 0.68, 0.95]] } }); key.solid = true
    // back the way it came: the arrows point left, like the duck will. Drawn, because a phone turns the character into an emoji
    keycap(this, key, (g, w, h) => { g.fillStyle = '#fff'; for (const x of [w / 2 - 78, w / 2 + 4]) { g.beginPath(); g.moveTo(x, h / 2); g.lineTo(x + 74, h / 2 - 58); g.lineTo(x + 74, h / 2 + 58); g.fill() } }, '#c4201f', '#fff')
    const go = () => { if (this.pressed) return; this.pressed = 1; sound.hit('clunk', key.x, 1.2); after(0.25, () => this.onPlay()); after(8, () => (this.pressed = 0)) }
    key.onLand = go; key.onStand = go; key.onPoke = () => { go(); return true }; this.play.onLand = this.play.onStand = go; this.play.onPoke = () => { go(); return true }; this.ffKey = key

    this.put('pipelamp', { at: [1.6, 0, -3.4], turn: 16, mass: 4, sound: 'metal', shape: 'hull' })
    this.put('notebook', { at: [11.0, 0, -3.1], turn: -18, mass: 0.5, sound: 'paper' })
    const [band, noodles] = await Promise.all([pic('band'), pic('noodles')])
    this.card('poster', print(640, 960, (g, w, h) => { cover(g, band, 0, 0, w, h); g.fillStyle = 'rgba(20,8,4,.0)'; g.fillRect(0, 0, w, h) }))
    this.card('poster2', print(640, 886, (g, w, h) => { paper(g, w, h, '#f4e6c8', 0.5); cover(g, noodles, 34, 34, w - 68, h - 220); text(g, 'Friendly', 40, h - 104, 92, { font: F.serif, italic: true, weight: 400, color: '#a3271b' }); text(g, 'Restaurant Taipei', 40, h - 44, 52, { weight: 700 }) }))
  }
  private ffKey?: Thing
  private pluck(shift: number, vol: number) {
    const k = clamp((duck.x - this.x0 - ZX) / 9 + 0.5), i = clamp(Math.round(k * (PENTA.length - 1)) + shift, 0, PENTA.length - 1)
    sound.note('pluck', PENTA[i], duck.x, vol); this.strings[i] = 1; this.notes++; burst(duck.x, 1.1, 0.2, 5, 5, ['#ffd257', '#ff8a6a', '#fff'], 0.6, 0.13)
    if (this.notes === 7) { fact('band'); once('band', { wait: 6 }); babies.dance = 5 }
  }
  tick(h: number) {
    // every step on the strings is a note
    if (duck.grounded && duck.ground === this.zheng && Math.abs(duck.vx) > 0.8) {
      const i = Math.floor((duck.x - this.x0) / 0.62)
      if (i !== this.lastNote) { this.lastNote = i; this.pluck(0, rnd(0.65, 0.95)); if (Math.random() < 0.3) after(0.13, () => this.pluck(duck.face * 1, 0.5)) }
    }
    if (this.rate) {
      this.rate *= 1 + h * 1.75; this.n = Math.min(150000, this.n + this.rate * h)
      if (this.n - this.lastTick > Math.max(1, this.rate * 0.07)) { this.lastTick = this.n; sound.hit('tick', this.tally.x, 0.5, clamp(0.9 + Math.log10(this.rate + 1) * 0.16, 0.8, 1.8)) }
      if (this.n >= 150000) { this.rate = 0; this.full = true; fact('installs'); babies.burst(4, this.tally.x, 1.6, 0, 12); view.punch = 0.05; sound.hit('ding', this.tally.x, 1.2); sound.hit('party', this.tally.x); burst(this.tally.x, 1.6, 0.4, 70, 9, ['#ffd257', '#7dffb0', '#fff', '#ff5d73'], 1.3, 0.13) }
    }
    // a phone from the sky for everybody who installs
    if (this.rate > 30 || this.drops > 0) { if (this.rate > 30) this.drops = 0.8; this.drops -= h; if ((this.dropT -= h) < 0) { this.dropT = coarse ? 0.055 : 0.03; this.rain.drop(this.x0 + rnd(3, 19), rnd(8, 9.5), rnd(-2.4, 1.4), rnd(-1.5, 1.5), -5, 0); if (Math.random() < 0.3) sound.hit('plastic', this.x0 + rnd(5, 17), 0.4) } }
    if (!this.food && this.near(21, 1.6)) { this.food = true; fact('food'); once('food', { wait: 5 }); sound.hit('cheer', this.x0 + 21, 0.7); burst(this.x0 + 20.4, 3, -2, 50, 8, ['#ffd257', '#fff', '#ff5d73'], 1.1, 0.14); babies.burst(3, this.x0 + 20.4, 2.4, -1.6, 9) }
  }
  private food = false
  frame(dt: number, t: number) {
    const p = this.tally.parts, k = ease(24, dt)
    for (let i = 0; i < 6; i++) {
      const d = p['d' + i]; if (!d) continue
      // a wheel turns with the one to its right, like a real tally
      const unit = Math.pow(10, 5 - i), v = this.n / unit, whole = Math.floor(v), f = v - whole, at = i === 5 ? v : whole + Math.max(0, (f - 1 + unit ** -1 * 1) * unit) * (unit > 1 ? 1 : 0)
      this.shown[i] += (at - this.shown[i]) * (this.rate > 400 ? 1 : k); d.rotation.x = rad(36) * (this.shown[i] % 10) * SPIN
    }
    this.flick = Math.max(0, this.flick - dt * 1.2)
    for (const l of this.name) for (const m of meshes(l.group, 'glow')) (m.material as THREE.MeshStandardMaterial).emissiveIntensity = l.broken ? 0 : this.flick > 0 ? (Math.random() < 0.5 ? 0.1 : 2.4) : 1.8 + Math.sin(t * 3 + l.home.p.x) * 0.25
    const s = this.zheng.parts.strings
    if (s) { let sum = 0; for (let i = 0; i < PENTA.length; i++) { this.strings[i] = (this.strings[i] ?? 0) * Math.exp(-4 * dt); sum += this.strings[i] } s.position.y = Math.sin(t * 90) * 0.012 * Math.min(1, sum) }
    if (this.ffKey) this.ffKey.group.scale.y = lerp(this.ffKey.group.scale.y, this.pressed ? 1 : 1.35, ease(20, dt))
  }
  tidy() { this.down = this.full = this.food = false; this.n = this.rate = this.lastTick = this.notes = 0; this.pressed = this.drops = 0 }
}
const SPIN = -1
