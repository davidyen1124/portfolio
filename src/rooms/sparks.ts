// 2012 to 2015. A student's desk at the far end of the shelf: four apps, a counter nobody can stop, a guzheng, two cups, a tape deck.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, cover, paper, pic, print, text } from '../prints'
import { meshes, view } from '../gfx'
import { burst, sparks } from '../fx'
import { clamp, ease, lerp, rad, rnd } from '../util'

const PENTA = [-12, -10, -8, -5, -3, 0, 2, 4, 7, 9, 12, 14, 16]
const APPS: [string, string, string][] = [['Chinese Band', '#b3261e', '筝'], ['Friendly Restaurant', '#e8842c', '♥'], ['App no. 3', '#2a7de1', '3'], ['App no. 4', '#6a3fb5', '4']]
const ZX = 15.6
export class Sparks extends Room {
  models = ['w_sparks', 'oldphone', 'counter', 'guzheng', 'trophy', 'rosette', 'tapedeck', 'keycap', 'bulb', 'pipelamp', 'notebook', 'biro', 'mousetrap', 'penpot']
  noises = ['zap', 'spark', 'dominoes', 'tick', 'ticks', 'ratchet', 'pluck', 'cheer', 'clunk', 'ff', 'ding', 'party', 'clap']
  label: [string, string] = ['SPARKS LAB', 'Four apps, no weekend · 2012 to 2015']
  music = 'caper'
  lines = ['sparks', 'counter', 'zheng', 'first1', 'first2', 'deck', 'ff']
  spots: [number, number, string][] = [[1.8, 1.8, 'sparks'], [22.4, 1.4, 'first2'], [24.2, 1.6, 'deck']]
  onPlay: () => void = () => {}
  private name: Thing[] = []; private flick = 0
  private phones: Thing[] = []; private down = false
  private tally!: Thing; private n = 0; private rate = 0; private shown = new Float32Array(6); private lastTick = 0; private full = false
  private zheng!: Thing; private lastNote = -1; private notes = 0; private strings: number[] = []
  private play!: Thing; private pressed = 0

  async build() {
    this.name = this.word('w_sparks', 5.9, 3.55, -4.5, 0.72, { label: 'Letter with bulbs', price: 110, sound: 'glass', blob: false }); this.name.forEach((t) => { t.pin(); t.keep = true; t.onQuack = (f) => { this.flick = 1; sound.hit('zap', t.x, 0.6); for (let i = 0; i < 6; i++) sparks.add(t.x + rnd(-0.6, 0.6), 4.6, -4.1, rnd(-2, 2), rnd(-1, 3), rnd(0, 3), 0.8, 0.12, '#ffd98a', { g: -12 }); if (f > 8) t.loose(rnd(-1, 1), 1, 5); return f > 8 } })

    // four apps, standing in a row
    for (let i = 0; i < 4; i++) {
      const t = this.put('oldphone', { at: [4.0 + i * 0.92, 0, -0.05], turn: 62, scale: 1.25, mass: 0.35, price: 25, label: 'Phone from 2012', sound: 'plastic' }), [a, c, k] = APPS[i]
      this.face(t, 'screen', print(300, 500, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, c); q.addColorStop(1, '#0c0c10'); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(80, 110, 140, 140, 28); g.fill(); text(g, k, w / 2, 214, 96, { align: 'center', color: c }); text(g, a, w / 2, 322, 34, { align: 'center', color: '#fff', max: w - 30 }); text(g, 'INSTALL', w / 2, 420, 34, { align: 'center', color: '#fff', weight: 700 }) }), 1.1)
      this.phones.push(t)
      t.onTouch = () => { if (this.down) return; this.down = true; sound.hit('dominoes', t.x); after(0.5, () => fact('apps')) }
    }

    // the counter: 150,000 and no brake
    this.tally = this.put('counter', { at: [9.4, 0, -0.02], kind: 'fixed', mass: 5, sound: 'metal', label: 'Counter' }); this.tally.solid = true
    const count = () => { if (!this.rate && !this.full) { this.rate = 3; sound.hit('ratchet', this.tally.x); after(0.9, () => once('counter', { wait: 6 })) } }
    this.tally.onLand = count; this.tally.onStand = count; this.tally.onPoke = () => { count(); return true }

    // the instrument
    this.zheng = this.put('guzheng', { at: [ZX, 0, -0.1], kind: 'fixed', mass: 9, sound: 'none', label: 'Guzheng' }); this.zheng.solid = true
    this.zheng.onLand = (v) => { this.pluck(0, clamp(v / 14, 0.4, 1)); this.pluck(2, 0.5) }
    this.zheng.onPoke = () => { this.pluck(Math.floor(rnd(-3, 4)), 0.8); return true }

    ;[[19.65, 'MOBILE HERO', '1st · 2012'], [21.05, 'IDEAS SHOW', '1st · 2013']].forEach(([x, a, b], i) => {
      const t = this.put('trophy', { at: [x as number, 0.9, -2.5], scale: 0.62, turn: i ? -10 : 8, mass: 2.6, price: 0, label: 'Cup', sound: 'metal', shape: 'hull' })
      this.face(t, 'print', print(420, 150, (g, w, h) => { g.fillStyle = '#c9a45a'; g.fillRect(0, 0, w, h); text(g, a as string, w / 2, 66, 48, { align: 'center', max: 390 }); text(g, b as string, w / 2, 126, 46, { align: 'center' }) }))
    })

    // the way home
    this.play = this.put('tapedeck', { at: [26.0, 0, -0.5], turn: -10, kind: 'fixed', mass: 9, sound: 'plastic', label: 'Tape deck' }); this.play.solid = true
    const key = this.put('keycap', { at: [24.5, 0, 0], turn: -6, kind: 'fixed', mass: 5, sound: 'plastic', label: 'Fast forward', shape: { boxes: [[0, 0.5, 0, 0.78, 0.5, 0.7]] } }); key.solid = true
    this.face(key, 'print', print(256, 256, (g, w, h) => { g.fillStyle = '#c4201f'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; for (const x of [40, 126]) { g.beginPath(); g.moveTo(x, 70); g.lineTo(x + 92, 128); g.lineTo(x, 186); g.fill() } }))
    const go = () => { if (this.pressed) return; this.pressed = 1; sound.hit('clunk', key.x, 1.2); after(0.25, () => this.onPlay()); after(8, () => (this.pressed = 0)) }
    key.onLand = go; key.onStand = go; key.onPoke = () => { go(); return true }; this.play.onLand = this.play.onStand = go; this.play.onPoke = () => { go(); return true }; this.ffKey = key

    this.put('pipelamp', { at: [1.6, 0, -3.4], turn: 16, mass: 4, price: 130, label: 'Lamp', sound: 'metal', shape: 'hull' })
    this.put('mousetrap', { at: [13.6, 0, -3.0], turn: 40, mass: 0.3, price: 6, label: 'Mousetrap', sound: 'wood' })
    this.put('notebook', { at: [11.0, 0, -3.1], turn: -18, mass: 0.5, price: 12, label: 'Lecture notes (doodles)', sound: 'paper' })
    const [band, noodles] = await Promise.all([pic('band'), pic('noodles')])
    this.card('poster', print(640, 960, (g, w, h) => { cover(g, band, 0, 0, w, h); g.fillStyle = 'rgba(20,8,4,.0)'; g.fillRect(0, 0, w, h) }))
    this.card('poster2', print(640, 886, (g, w, h) => { paper(g, w, h, '#f4e6c8', 0.5); cover(g, noodles, 34, 34, w - 68, h - 220); text(g, 'Friendly', 40, h - 104, 92, { font: F.serif, italic: true, weight: 400, color: '#a3271b' }); text(g, 'Restaurant Taipei', 40, h - 44, 52, { weight: 700 }) }))
  }
  private ffKey?: Thing
  private pluck(shift: number, vol: number) {
    const k = clamp((duck.x - this.x0 - ZX) / 9 + 0.5), i = clamp(Math.round(k * (PENTA.length - 1)) + shift, 0, PENTA.length - 1)
    sound.note('pluck', PENTA[i], duck.x, vol); this.strings[i] = 1; this.notes++
    if (this.notes === 7) { fact('band'); once('zheng', { wait: 6, done: () => after(0.6, () => once('first1', { wait: 6 })) }) }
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
      if (this.n >= 150000) { this.rate = 0; this.full = true; fact('installs'); sound.hit('ding', this.tally.x, 1.2); sound.hit('party', this.tally.x); burst(this.tally.x, 1.6, 0.4, 70, 9, ['#ffd257', '#7dffb0', '#fff', '#ff5d73'], 1.3, 0.13) }
    }
    if (!this.food && this.near(21, 1.4)) { this.food = true; fact('food') }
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
    if (this.ffKey) this.ffKey.group.scale.y = lerp(this.ffKey.group.scale.y, this.pressed ? 0.8 : 1, ease(20, dt))
    void view
  }
  tidy() { this.down = this.full = this.food = false; this.n = this.rate = this.lastTick = this.notes = 0; this.pressed = 0 }
}
const SPIN = -1
