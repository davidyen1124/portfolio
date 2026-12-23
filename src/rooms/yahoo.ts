// 2017 to 2021. Purple. Reports by cannon, a chart you can walk up, one anomaly with a tail.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, charge, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, paper, print, text, type Print } from '../prints'
import { plain, view } from '../gfx'
import { burst, puff, sparks, type Sheets } from '../fx'
import { clamp, ease, lerp, rnd, smooth } from '../util'

interface Balloon { t: Thing; x: number; y: number; z: number; fly: number; v: THREE.Vector3; line: THREE.Mesh; s: number }
export class Yahoo extends Room {
  models = ['w_yahoo', 'bang', 'cannon', 'rat', 'tv', 'hourglass', 'microscope', 'magnifier', 'notebook', 'penpot']
  noises = ['inflate', 'pop', 'squeal', 'creak', 'fall', 'boom2', 'fuse', 'cannon', 'pages', 'squeak', 'dominoes', 'horn', 'whoosh2']
  label: [string, string] = ['YAHOO', 'Senior Software Engineer · 2017 to 2021']
  music = 'waddle'
  lines = ['yahoo', 'bang', 'cannon', 'cannon-boom', 'stairs', 'rat']
  spots: [number, number, string][] = [[2.6, 2.2, 'yahoo'], [15.6, 1.6, 'cannon'], [21.6, 1.4, 'stairs']]
  private balloons: Balloon[] = []
  private bang!: Thing; private felled = false
  private rat!: Thing; private ratX = 12.4; private ratGo = 0; private ratTo = 12.4
  private dash!: Print; private dashT = 0; private noiseV: number[] = Array.from({ length: 60 }, () => 0.5)
  private gun!: Thing; private lit = 0; private fired = 0; private paper!: Sheets
  private bars: Thing[] = []; private topped = false
  private glass?: Thing; private flip = 0; private turned = 0

  build() {
    const string = plain(this.id, { color: '#efe6ff', roughness: 0.6 }), L = this.word('w_yahoo', 4.6, 3.1, -3.0, 0.56, { label: 'Balloon letter', price: 19, sound: 'none', kind: 'fixed', blob: false })
    L.forEach((t, i) => {
      const p = t.group.position, s = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 4), string)
      this.extra.add(s)
      const b: Balloon = { t, x: p.x, y: p.y, z: p.z + (i % 2) * 0.5, fly: 0, v: new THREE.Vector3(), line: s, s: t.group.scale.x }
      this.balloons.push(b); t.solid = true; t.group.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m?.color) { m.metalness = 0.45; m.roughness = 0.42 } })
      t.onQuack = (f) => { if (f > 2) this.pop(b); return false }; t.onPoke = () => { this.pop(b); return true }
    })
    this.glass = this.put('hourglass', { at: [1.6, 0, -1.8], mass: 1.4, price: 55, label: 'Hourglass (old reports)', sound: 'glass', shape: 'cyl' })

    // the exclamation mark
    this.bang = this.put('bang', { at: [8.9, 0, 0], mass: 5, price: 300, label: 'Exclamation mark', sound: 'heavy', shape: 'hull', slip: 0.9 }); this.bang.pin(); this.bang.keep = true
    const fell = () => {
      if (this.felled) return
      this.felled = true; this.bang.loose(); sound.hit('creak', this.bang.x); sound.hit('fall', this.bang.x + 1, 0.8, 1.7, 0); this.bang.body!.setAngvel({ x: 0, y: 0, z: -1.15 }, true)
      once('bang', { urgent: true })
      after(1.05, () => { view.shake = 0.22; sound.hit('boom', this.bang.x + 2.4, 0.5, 1.4); sound.hit('heavy', this.bang.x + 2.4); puff(this.bang.x + 2, 0.2, 0.5, 14, 0.7, '#cdbbe6', 4, 0.3) })
    }
    this.bang.onTouch = fell; this.bang.onPoke = () => { fell(); return true }; this.bang.onQuack = (f) => { if (f > 2) fell(); return true }

    // the anomaly
    this.rat = this.put('rat', { at: [12.4, 0, -3.3], turn: 90, kind: 'moved', mass: 0.8, label: 'Rat', sound: 'soft' }); this.rat.solid = true
    this.rat.onPoke = () => { this.scurry(); return true }; this.rat.onQuack = () => { this.scurry(); return false }
    this.dash = print(1024, 482); this.drawDash(0); this.card('dashboard', this.dash, 0.9)
    this.put('magnifier', { at: [15.9, 0, -3.4], turn: 12, tilt: [-16, 0, 0], mass: 0.6, price: 30, label: 'Magnifying glass', sound: 'glass' }).pin()

    // reports, delivered
    this.gun = this.put('cannon', { at: [17.6, 0, -0.1], turn: 90, scale: 0.92, kind: 'fixed', mass: 30, sound: 'metal', label: 'Cannon', shape: { boxes: [[0, 0.62, 0, 0.75, 0.62, 2.0]] } }); this.gun.solid = true
    const light = () => { if (!this.lit && this.fired < 4) { this.lit = 1.5; sound.hit('fuse', this.gun.x) } }
    this.gun.onStand = light; this.gun.onPoke = () => { light(); return true }; this.gun.onQuack = (f) => { if (f > 2) light(); return false }
    this.paper = this.leaves(print(260, 350, (g, w, h) => {
      paper(g, w, h, '#fbf8f0', 0.2); g.fillStyle = '#6a1fd0'; g.fillRect(0, 0, w, 54); text(g, 'REPORT', 16, 40, 34, { color: '#fff' })
      for (let i = 0; i < 6; i++) { g.fillStyle = '#b7a7d6'; g.fillRect(24 + i * 37, 190 - i * 17, 25, 24 + i * 17) }
      g.fillStyle = '#c9c4ba'; for (let i = 0; i < 6; i++) g.fillRect(22, 238 + i * 17, i === 5 ? 90 : 214, 7)
    }).tex, 0.86, 1.16, 90)

    // a chart with steps
    const tone = ['#5b17b8', '#6b22cf', '#7c33e0', '#8f4bee', '#a468f7']
    for (let i = 0; i < 5; i++) {
      const b = this.slab(0.96, 0.5 + i * 0.5, 1.7, { color: tone[i], roughness: 0.28 }, { at: [21.9 + i * 0.99, 0, -0.1], mass: 1 + i * 0.3, price: 25, label: `Bar, week ${i + 1}`, sound: 'plastic' }); b.pin(); b.keep = true; this.bars.push(b)
      b.onStand = () => { if (i === 4) this.top() }
      b.onQuack = (f) => { if (f > 8) this.tumble(); return !b.pinned }
    }
    this.put('tv', { at: [20.6, 0, -3.3], turn: -10, mass: 5, price: 90, label: 'Television', sound: 'plastic' })
    this.put('microscope', { at: [25.2, 0, -3.3], turn: 200, mass: 5, price: 780, label: 'Microscope', sound: 'metal', shape: 'hull' })
    this.put('notebook', { at: [12.9, 0, -2.2], turn: 70, mass: 0.5, price: 12, label: 'Notebook', sound: 'paper' })
  }
  private pop(b: Balloon) {
    if (b.fly || b.t.away) return
    b.fly = 0.01; sound.hit('squeal', b.t.x, 0.8, rnd(0.85, 1.3)); b.v.set(rnd(-7, 7), rnd(5, 9), 0); b.line.visible = false; charge('Balloon letter', 19)
  }
  private scurry() { if (this.ratGo) return; this.ratGo = 1; sound.hit('squeak', this.rat.x, 1, 1.3); this.ratTo = this.ratX < 14 ? 19 : 11.2 }
  private top() {
    if (this.topped) return
    this.topped = true; fact('cohort'); sound.hit('ding', duck.x); after(0.8, () => this.tumble())
  }
  private tumble() { if (!this.bars[0].pinned) return; sound.hit('dominoes', this.bars[2].x); this.bars.forEach((b, i) => after((4 - i) * 0.09, () => b.loose(2.6 + i * 0.5, 0.6, rnd(-0.5, 0.8), 0.3))) }
  private fire() {
    this.fired++; const x = this.gun.x + 2.5, first = this.fired === 1
    sound.hit('cannon', this.gun.x, 1.4); sound.hit('pages', x); view.shake = 0.3
    puff(x + 0.4, 1.4, 0, 22, 1, '#e6dff2', 6, 0.5); burst(x, 1.4, 0.2, 60, 11, ['#ffd257', '#ff8a3d', '#fff'], 0.7, 0.16)
    this.paper.emit(45, x + 0.6, 1.6, 0, 9, 11, 0.6, 7)
    if (duck.y > 1.2 && Math.abs(duck.x - this.gun.x) < 2.4) duck.launch(7, 19)
    fact('async'); if (first) after(0.5, () => once('cannon-boom', { urgent: true }))
  }
  tick(h: number) {
    if (this.lit > 0) { this.lit -= h; if (this.lit <= 0) { this.lit = 0; this.fire() } }
    if (!this.seen && this.near(12.2, 1.6) && !sound.busy) { this.seen = true; fact('anomaly'); once('rat', { wait: 3 }); after(1.5, () => this.scurry()) }
    if (this.ratGo) {
      const d = this.ratTo - this.ratX; this.ratX += Math.sign(d) * Math.min(Math.abs(d), h * 9)
      if (Math.abs(d) < 0.05) this.ratGo = 0
      Q.setFromAxisAngle(UP, Math.sign(d || 1) > 0 ? Math.PI / 2 : -Math.PI / 2)
    }
    this.rat.move(this.x0 + this.ratX, this.ratGo ? Math.abs(Math.sin(this.ratX * 5)) * 0.12 : 0, -3.3, Q)
  }
  private seen = false
  private drawDash(t: number) {
    this.noiseV.push(0.5 + rnd(-0.03, 0.03)); this.noiseV.shift()
    const at = Math.round(((this.ratX - 9) / 8) * 59)
    this.dash.draw((g, w, h) => {
      g.fillStyle = '#150a2c'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(170,130,255,.16)'; g.lineWidth = 2
      for (let y = 110; y < h; y += 74) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke() }
      text(g, 'Data quality', 32, 62, 44, { color: '#efe6ff' }); const seen = this.seen
      text(g, seen ? '1 anomaly: rat' : 'All normal', w - 32, 62, 44, { color: seen ? '#ff6b6b' : '#7dffb0', align: 'right' })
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
    void this.flip; void this.turned; void ease; void this.glass
  }
  tidy() {
    this.felled = this.topped = this.seen = false; this.fired = this.lit = 0; this.ratX = this.ratTo = 12.4; this.ratGo = 0
    for (const b of this.balloons) { b.fly = 0; b.t.group.scale.setScalar(b.s) }
  }
}
const Q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2), UP = new THREE.Vector3(0, 1, 0)
void F
