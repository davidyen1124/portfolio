// 2017 to 2021. Purple. Reports by cannon, a chart that throws people into groups, one of us that is not a duck.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { people, type Flock } from '../flock'
import { sound } from '../sound'
import { paper, print, text, type Print } from '../prints'
import { plain, view } from '../gfx'
import { burst, puff, sparks, type Sheets } from '../fx'
import { breathe } from '../warm'
import { clamp, coarse, lerp, rnd, smooth } from '../util'

interface Balloon { t: Thing; x: number; y: number; z: number; fly: number; v: THREE.Vector3; line: THREE.Mesh; s: number }
export class Yahoo extends Room {
  models = ['w_yahoo', 'bang', 'cannon', 'rat', 'hourglass', 'pawn']
  noises = ['inflate', 'pop', 'squeal', 'creak', 'fall', 'boom2', 'fuse', 'cannon', 'pages', 'squeak', 'dominoes', 'horn', 'whoosh2', 'pluck', 'party', 'boing', 'laugh']
  label: [string, string] = ['YAHOO', 'Senior Software Engineer · 2017 to 2021']
  title: [string, string] = ['Yahoo', '2017 to 2021']
  music = 'waddle'
  lines = ['yahoo', 'bang', 'async', 'ride', 'cohort', 'anomaly', 'caught']
  spots: [number, number, string][] = [[2.6, 2.2, 'yahoo'], [15.9, 1.4, 'async']]
  private balloons: Balloon[] = []
  private bang!: Thing; private felled = false
  private rat!: Thing; private ratX = 12.4; private ratGo = 0; private ratTo = 12.4
  private dash!: Print; private dashT = 0; private noiseV: number[] = Array.from({ length: 60 }, () => 0.5)
  private gun!: Thing; private lit = 0; private fired = 0; private paper!: Sheets
  private bars: { t: Thing; v: number; y: number; n: number }[] = []; private groups = new Set<number>(); private folk!: Flock
  private chased = 0; private got = false

  async build() {
    const string = plain(this.id, { color: '#efe6ff', roughness: 0.6 }), L = this.word('w_yahoo', 4.6, 3.1, -3.0, 0.56, { sound: 'none', kind: 'fixed', blob: false })
    L.forEach((t, i) => {
      const p = t.group.position, s = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 4), string)
      this.extra.add(s)
      const b: Balloon = { t, x: p.x, y: p.y, z: p.z + (i % 2) * 0.5, fly: 0, v: new THREE.Vector3(), line: s, s: t.group.scale.x }
      this.balloons.push(b); t.solid = true; t.group.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m?.color) { m.metalness = 0.45; m.roughness = 0.42 } })
      t.onQuack = (f) => { if (f > 2) this.pop(b); return false }; t.onPoke = () => { this.pop(b); return true }
    })
    this.put('hourglass', { at: [1.6, 0, -1.8], mass: 1.4, sound: 'glass', shape: 'cyl' })

    await breathe()
    // the exclamation mark
    this.bang = this.put('bang', { at: [8.9, 0, 0], mass: 5, sound: 'heavy', shape: 'hull', slip: 0.9 }); this.bang.pin(); this.bang.keep = true
    const fell = () => {
      if (this.felled) return
      this.felled = true; this.bang.loose(); sound.hit('creak', this.bang.x); sound.hit('fall', this.bang.x + 1, 0.8, 1.7, 0); this.bang.body!.setAngvel({ x: 0, y: 0, z: -1.15 }, true)
      once('bang', { urgent: true })
      after(1.05, () => { view.shake = 0.22; sound.hit('boom', this.bang.x + 2.4, 0.5, 1.4); sound.hit('heavy', this.bang.x + 2.4); puff(this.bang.x + 2, 0.2, 0.5, 14, 0.7, '#cdbbe6', 4, 0.3) })
    }
    this.bang.onTouch = fell; this.bang.onPoke = () => { fell(); return true }; this.bang.onQuack = (f) => { if (f > 2) fell(); return true }

    await breathe()
    // the anomaly
    this.rat = this.put('rat', { at: [12.4, 0, -2.1], turn: 90, scale: 1.25, kind: 'moved', mass: 0.8, sound: 'soft' }); this.rat.solid = true
    this.rat.onPoke = () => { this.caught(); return true }; this.rat.onQuack = () => { this.scurry(); return false }
    this.dash = print(1024, 482); this.drawDash(0); this.card('dashboard', this.dash, 0.9)

    await breathe()
    // reports, delivered
    this.gun = this.put('cannon', { at: [17.6, 0, -0.1], turn: 90, scale: 0.92, kind: 'fixed', mass: 30, sound: 'metal', shape: { boxes: [[0, 0.62, 0, 0.75, 0.62, 2.0]] } }); this.gun.solid = true
    const light = () => { if (!this.lit && this.fired < 4) { this.lit = 1.5; sound.hit('fuse', this.gun.x) } }
    this.gun.onStand = light; this.gun.onPoke = () => { light(); return true }; this.gun.onQuack = (f) => { if (f > 2) light(); return false }
    this.paper = this.leaves(print(260, 350, (g, w, h) => {
      paper(g, w, h, '#fbf8f0', 0.2); g.fillStyle = '#6a1fd0'; g.fillRect(0, 0, w, 54); text(g, 'REPORT', 16, 40, 34, { color: '#fff' })
      for (let i = 0; i < 6; i++) { g.fillStyle = '#b7a7d6'; g.fillRect(24 + i * 37, 190 - i * 17, 25, 24 + i * 17) }
      g.fillStyle = '#c9c4ba'; for (let i = 0; i < 6; i++) g.fillRect(22, 238 + i * 17, i === 5 ? 90 : 214, 7)
    }).tex, 0.86, 1.16, 90)

    await breathe()
    // a chart with steps
    const tone = ['#ff8fbd', '#79c8ff', '#ffd257', '#9be38a', '#ffb066']; this.folk = await people(this.id)
    for (let i = 0; i < 5; i++) {
      // what the group likes, on the front of its bar
      const face = print(240, 706, (g, w, h) => { g.fillStyle = tone[i]; g.fillRect(0, 0, w, h); g.font = '120px sans-serif'; g.textAlign = 'center'; g.fillText(['🍕', '🎮', '👟', '🎸', '🐶'][i], w / 2, 138); g.fillStyle = 'rgba(255,255,255,.28)'; for (let y = 236; y < h; y += 118) g.fillRect(0, y, w, 10) })
      const t = this.slab(1.02, 3, 1.8, [plain(this.id, { map: face.tex, roughness: 0.22 }), plain(this.id, { color: tone[i], roughness: 0.22 })], { at: [20.9 + i * 1.2, this.high(i) - 3, -0.1], kind: 'moved', mass: 4, sound: 'plastic', blob: false }); t.solid = true
      const b = { t, v: 0, y: this.high(i), n: 0 }; this.bars.push(b)
      const go = () => this.punch(i); t.onLand = go; t.onStand = () => { if (Math.abs(b.v) < 0.4) go() }; t.onPoke = () => { go(); return true }; t.onQuack = (f) => { if (f > 3) go(); return false }
      this.pads.push({ x0: t.x - 0.5, x1: t.x + 0.5, y: this.high(i), z0: -1, z1: 0.8, up: 12, hit: () => { b.v += 5 } })
    }
  }
  private pop(b: Balloon) {
    if (b.fly || b.t.away) return
    b.fly = 0.01; sound.hit('squeal', b.t.x, 0.8, rnd(0.85, 1.3)); b.v.set(rnd(-7, 7), rnd(5, 9), 0); b.line.visible = false; babies.burst(1, b.t.x, b.t.pos.y + 0.6, -0.8, 7); burst(b.t.x, b.t.pos.y + 0.7, -2.2, 24, 8, ['#c49bff', '#fff', '#ffd257'], 0.8, 0.14)
  }
  private scurry() { if (this.ratGo) return; this.ratGo = 1; sound.hit('squeak', this.rat.x, 1, 1.3); this.ratTo = this.ratX < 14 ? 19 : 11.2 }
  private high(i: number) { return 0.55 + i * 0.34 }
  /** A group of its own color goes up from every bar. */
  private punch(i: number) {
    const b = this.bars[i], x = b.t.x; b.v = 13; b.n++; sound.note('pluck', [0, 4, 7, 12, 16][i], x, 1); sound.hit('boing', x, 0.4, 1 + i * 0.12)
    if (duck.ground === b.t) duck.launch(duck.vx, 15 + i * 0.9)
    burst(x, b.y + 0.4, 0, 14, 7, [['#ff8fbd', '#79c8ff', '#ffd257', '#9be38a', '#ffb066'][i], '#fff'], 0.7, 0.13)
    for (let k = 0; k < (coarse ? 4 : 7); k++) this.folk.drop(x + rnd(-0.4, 0.4), b.y + rnd(0.4, 1), rnd(-0.7, 0.6), rnd(-1.4, 1.4), rnd(11, 18), rnd(-1, 1.4))
    this.groups.add(i); if (this.groups.size === 3) { fact('cohort'); once('cohort', { wait: 4 }) }
  }
  private caught() {
    if (this.got) { this.scurry(); return }
    this.got = true; this.chased = 0; babies.lure = null; sound.hit('squeal', this.rat.x, 0.8, 1.3); burst(this.rat.x, 0.7, -1.4, 40, 8, ['#7dffb0', '#fff', '#ffd257'], 1, 0.14); babies.burst(2, this.rat.x, 0.8, -1, 9); fact('anomaly'); once('caught', { urgent: true }); after(0.2, () => this.scurry())
  }
  private fire() {
    this.fired++; const x = this.gun.x + 2.5, first = this.fired === 1
    sound.hit('cannon', this.gun.x, 1.4); sound.hit('pages', x); view.shake = 0.3
    puff(x + 0.4, 1.4, 0, 22, 1, '#e6dff2', 6, 0.5); burst(x, 1.4, 0.2, 60, 11, ['#ffd257', '#ff8a3d', '#fff'], 0.7, 0.16)
    this.paper.emit(45, x + 0.6, 1.6, 0, 9, 11, 0.6, 7)
    babies.burst(4, x + 0.8, 2, 0, 15); view.punch = 0.05
    if (duck.y > 1.2 && Math.abs(duck.x - this.gun.x) < 2.4) { duck.launch(8.5, 21); after(0.1, () => { sound.bark('whee', duck.x, 1); once('ride', { urgent: true }) }) }
    fact('async'); if (first) once('async', { wait: 5 })
  }
  tick(h: number) {
    if (this.lit > 0) { this.lit -= h; if (this.lit <= 0) { this.lit = 0; this.fire() } }
    if (!this.seen && this.near(12.2, 2.2)) { this.seen = true; once('anomaly', { wait: 4 }); after(0.8, () => { this.scurry(); this.chased = 9; babies.lure = { x: () => this.rat.x, z: -1.2 } }) }
    if (this.chased > 0) { this.chased -= h; if (!this.ratGo) this.scurry(); if (babies.list.some((b) => b.st === 'fly' && Math.abs(b.b.x - this.rat.x) < 1) || this.chased <= 0) this.caught() }
    if (this.ratGo) {
      const d = this.ratTo - this.ratX; this.ratX += Math.sign(d) * Math.min(Math.abs(d), h * (this.got ? 5 : 8.5))
      if (Math.abs(d) < 0.05) this.ratGo = 0
      Q.setFromAxisAngle(UP, Math.sign(d || 1) > 0 ? Math.PI / 2 : -Math.PI / 2)
    }
    this.rat.move(this.x0 + this.ratX, this.ratGo ? Math.abs(Math.sin(this.ratX * 5)) * 0.2 : 0, -2.1, Q)
    // the chart: every bar punches up what stands on it
    for (const [i, b] of this.bars.entries()) { b.v += ((this.high(i) - b.y) * 190 - b.v * 9) * h; b.y += b.v * h; b.t.move(b.t.home.p.x, b.y - 3, -0.1) }
  }
  private seen = false
  private drawDash(t: number) {
    this.noiseV.push(0.5 + rnd(-0.03, 0.03)); this.noiseV.shift()
    const at = Math.round(((this.ratX - 9) / 8) * 59)
    this.dash.draw((g, w, h) => {
      g.fillStyle = '#150a2c'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(170,130,255,.16)'; g.lineWidth = 2
      for (let y = 110; y < h; y += 74) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke() }
      text(g, 'Ducks today', 32, h - 34, 50, { color: '#efe6ff' }); const seen = this.seen
      text(g, this.got ? 'Fixed!' : seen ? 'NOT A DUCK' : 'All ducks', w - 32, h - 34, 50, { color: seen && !this.got ? '#ff6b6b' : '#7dffb0', align: 'right' })
      g.beginPath(); g.lineWidth = 7; g.strokeStyle = '#b98bff'; g.lineJoin = 'round'
      for (let i = 0; i < 60; i++) { const d = i - at, up = seen || Math.abs(this.ratX - 13) < 5 ? Math.exp(-(d * d) / 7) * 0.5 : 0, y = lerp(h - 60, 96, clamp(this.noiseV[i] - 0.1 + up)); i ? g.lineTo((i / 59) * w, y) : g.moveTo(0, y) }
      g.stroke()
      if (at > 0 && at < 60) { g.strokeStyle = '#ff6b6b'; g.lineWidth = 6; g.beginPath(); g.arc((at / 59) * w, 118, 26 + Math.sin(t * 6) * 5, 0, 7); g.stroke() }
    })
  }
  frame(dt: number, t: number) {
    for (const [i, b] of this.balloons.entries()) {
      const g = b.t.group
      if (b.t.away) { b.line.visible = false; continue }
      if (b.fly) {
        b.fly += dt; const k = b.fly / 1.5
        b.v.x += (Math.sin(b.fly * 23 + i) * 60) * dt; b.v.y += (Math.cos(b.fly * 17 + i * 2) * 60 - 4) * dt; b.v.multiplyScalar(Math.exp(-1.2 * dt))
        g.position.addScaledVector(b.v, dt); g.position.x = clamp(g.position.x, this.x0 + 0.8, this.x0 + 12); g.position.y = clamp(g.position.y, 0.4, 7.5); g.rotation.z += dt * (12 + i * 3) * (i % 2 ? 1 : -1); g.scale.set(b.s * (1 - k * 0.5), b.s * (1 - k * 0.6), b.s * (1 - k * 0.92))
        if (k >= 1) { b.t.hide(); sound.hit('soft', g.position.x, 0.5) }
        continue
      }
      const y = b.y + Math.sin(t * 0.9 + i * 1.7) * 0.14, near = smooth(2.4 - Math.abs(duck.x - b.x)) * 0.25
      g.position.set(b.x + Math.sin(t * 0.6 + i) * 0.08, y + near, b.z); g.rotation.set(0, Math.sin(t * 0.5 + i * 2) * 0.16, Math.sin(t * 0.7 + i) * 0.05)
      b.line.visible = true; b.line.scale.y = y + near; b.line.position.set(g.position.x, (y + near) / 2, b.z)
    }
    if (this.lit > 0 && Math.random() < dt * 60) { const x = this.gun.x - 1.7; sparks.add(x, 1.5, 0.1, rnd(-2, 2), rnd(2, 5), rnd(-1, 2), 0.4, 0.13, '#ffd257', { g: -9 }) }
    if ((this.dashT -= dt) < 0) { this.dashT = 0.14; this.drawDash(t) }
  }
  tidy() {
    this.felled = this.seen = this.got = false; this.groups.clear(); this.chased = 0; babies.lure = null; this.fired = this.lit = 0; this.ratX = this.ratTo = 12.4; this.ratGo = 0
    for (const b of this.balloons) { b.fly = 0; b.t.group.scale.setScalar(b.s) }
  }
}
const Q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2), UP = new THREE.Vector3(0, 1, 0)
