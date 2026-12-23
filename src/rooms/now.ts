// 2026. His name (full of ducks), his tools (they bounce), his laptop, his lunch.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once, state } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { balls, type Flock } from '../flock'
import { sound } from '../sound'
import { F, cover, pic, print, show, text, type Print } from '../prints'
import { burst, puddle, puff } from '../fx'
import { view } from '../gfx'
import { keycap } from '../gadgets'
import { breathe } from '../warm'
import { clamp, coarse, ease, rnd, rad } from '../util'

const CODE = ['const duck = new Duck()', 'duck.stack("full")', 'if (slow) makeFast()', 'bundle.shrink(0.65)', 'while (awake) build()', 'await ship()  // now!']
const TOOLS: [string, string, string][] = [['TS', '#2f74c0', '#fff'], ['React', '#22272e', '#61dafb'], ['Next', '#f4f1ea', '#111'], ['Node', '#3c873a', '#fff'], ['Python', '#f4c93c', '#2b5b84'], ['AWS', '#ff9900', '#16202c']]
const JOY = ['#ffd257', '#ff5d73', '#7dffb0', '#79c8ff', '#fff']

export class Now extends Room {
  models = ['w_name', 'books', 'boba', 'laptop', 'keycap', 'lamp', 'succulent', 'croissant', 'penpot', 'pencil', 'duck']
  lines = ['hello', 'name', 'years', 'throw', 'k0', 'k1', 'k2', 'k3', 'k4', 'k5', 'tools', 'typing', 'ship', 'boba']
  noises = ['pearls', 'spill', 'ding', 'boing', 'spring', 'pop', 'dominoes', 'party', 'cheer']
  music = 'caper'
  label: [string, string] = ['DAVID YEN', 'full-stack engineer · Sunnyvale, CA']
  title: [string, string] = ['David Yen', 'full-stack engineer']
  fallen = false
  private spilt = false
  private typed = 0; private won = 0
  private screen!: Print
  private boba!: Thing; private pearls!: Flock; private wet!: THREE.Mesh
  private keys: { t: Thing; dip: number }[] = []; private hit = new Set<number>()
  private letters: Thing[] = []
  private stacks: Thing[] = []
  private plank!: Thing
  private top = 0

  async build() {
    const K = 0.68
    await breathe()
    // two stacks of books, a plank, and his name on it
    const thick = [0.45, 0.32, 0.3, 0.27, 0.22, 0.24, 0.27, 0.28]
    for (const [cx, ids] of [[5.75, [1, 3, 7, 4, 8, 6]], [10.75, [6, 8, 1, 4, 3, 7]]] as const) {
      let y = 0
      ids.forEach((n, i) => {
        const t = this.piece('books', 'b' + n, { at: [cx + (i % 2 ? 1.1 : 1.2), y + thick[n - 1] / 2, -2.05 + (i % 3) * 0.06], tilt: [0, 0, 90], mass: 1.4, sound: 'cardboard', shape: 'box' })
        const h = t.half.x * 2; t.group.position.y = y + t.half.x; t.home.p.y = t.group.position.y; t.place(t.home.p.x, t.home.p.y, t.home.p.z, t.home.q); t.body!.sleep()
        y += h + 0.004; this.stacks.push(t)
      })
      this.top = Math.max(this.top, y)
    }
    const oak = this.shell.mats.get('panel')!.clone(); oak.lightMap = null; oak.onBeforeCompile = () => {}; oak.customProgramCacheKey = () => 'oak'
    this.plank = this.slab(7.7, 0.24, 1.45, oak, { at: [8.25, this.top + 0.005, -2], mass: 2.5, sound: 'wood' })
    const at = [-7.54, -5.23, -2.8, -1.27, 0.16], mid = -3.69
    at.forEach((x, i) => this.letters.push(this.piece('w_name', 'L' + i, { at: [8.25 + (x - mid) * K, this.top + 0.255, -1.95], scale: K, mass: 0.9, sound: 'metal', shape: 'hull' })))
    ;[3.15, 5.3, 7.44].forEach((x, i) => {
      const t = this.piece('w_name', 'L' + (i + 5), { at: [8.3 + (x - 5.3) * K, 0.003, -0.1], scale: K, mass: 0.7, sound: 'metal', shape: 'hull' })
      this.letters.push(t); t.onTouch = () => this.topple()
    })
    await breathe()
    // everything stands still until somebody touches the name
    for (const t of [...this.letters, ...this.stacks, this.plank]) { t.pin(); t.keep = true; t.onQuack = (p) => { if (p > 2) this.topple(); return true }; t.onPoke = () => { if (this.fallen) return false; this.topple(); return true } }

    await breathe()
    // six keys, six tools: one jump and it is on its way
    TOOLS.forEach(([name, c, ink], i) => {
      const t = this.put('keycap', { at: [13.3 + i * 1.72, 0, 0], tilt: [14, 0, 0], scale: 0.98, kind: 'fixed', mass: 5, sound: 'none', shape: { boxes: [[0, 0.5, 0, 0.78, 0.5, 0.7]] } }); t.solid = true
      keycap(this, t, name, c, ink)
      const k = { t, dip: 0 }; this.keys.push(k)
      const go = () => { k.dip = 1; sound.hit('key', t.x, 1.2, 0.75); sound.note('boing', [0, 2, 4, 7, 9, 12][i], t.x, 0.55); burst(t.x, 1.3, 0.3, 8, 5, [c, ink, '#fff'], 0.5, 0.12); this.tool(i) }
      this.bouncy(t, 15.5 + i * 0.7, go, 12)
      t.onPoke = () => { go(); if (duck.ground === t) duck.launch(duck.vx, 16); return true }
      t.onStand = () => { if (!k.dip && !duck.carried) { duck.launch(duck.vx, 13); go() } }
    })

    await breathe()
    // the laptop types what is walked on
    const lap = this.put('laptop', { at: [25.2, 0, -0.55], mass: 8, kind: 'fixed', sound: 'plastic', shape: { boxes: [[0, 0.27, 0, 1.72, 0.26, 1.2], [0, 1.65, -1.25, 1.65, 1.1, 0.14]] } }); lap.solid = true
    this.screen = print(1024, 720); this.drawCode(); this.fitScreen(lap)
    lap.onStand = () => { if (Math.abs(duck.vx) > 0.5 && this.stepped !== duck.steps) { this.stepped = duck.steps; this.key(); this.key() } }
    lap.onLand = () => { this.key(); this.key(); this.key() }
    lap.onPoke = () => { this.key(); this.key(); this.key(); return true }
    this.lap = lap
    this.pads.push({ x0: lap.x - 1.6, x1: lap.x + 1.6, y: 0.53, z0: -1.5, z1: 0.6, up: 7, hit: () => this.key() })

    await breathe()
    // lunch
    this.boba = this.put('boba', { at: [28.5, 0, 0.1], mass: 0.7, sound: 'plastic', shape: 'cyl' })
    this.wet = puddle(this.id, '#8a5a38', 4.2); this.extra.add(this.wet)
    this.pearls = balls(this.id, coarse ? 30 : 46, '#1c0f0a', { r: 0.13, mass: 0.04, bounce: 0.6, slip: 0.2, rough: 0.08 })

    await breathe()
    // the back of the shelf
    this.put('lamp', { at: [16.4, 0, -3.5], turn: 20, mass: 5, sound: 'metal', shape: { boxes: [[0, 0.15, 0, 0.7, 0.15, 0.7], [0, 2.4, 0, 0.25, 2.1, 0.25]] } })
    this.put('succulent', { at: [2.2, 0, -3.2], mass: 1.6, sound: 'ceramic', shape: 'hull' })
    this.put('croissant', { at: [23.2, 0, -2.9], turn: 30, mass: 0.3, sound: 'cardboard', shape: 'hull' })
    this.put('penpot', { at: [19.9, 0, -3.7], mass: 0.8, sound: 'plastic', shape: 'cyl' })
    for (let i = 0; i < 4; i++) this.put('pencil', { at: [19.75 + i * 0.1, 0.15, -3.75 + (i % 2) * 0.14], tilt: [0, i * 40, 80 + i * 4], mass: 0.08, sound: 'tiny', shape: 'box', blob: false })

    const boss = await pic('boss')
    this.card('poster', print(720, 864, (g, w, h) => { cover(g, boss, 0, 0, w, h, 0.5, 0.35) }))
    this.card('notes', print(1120, 704, (g, w, h) => {
      g.fillStyle = '#b98a5a'; g.fillRect(0, 0, w, h)
      for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${Math.random() < 0.5 ? '70,40,15' : '235,190,130'},${rnd(0.08, 0.4)})`; g.fillRect(rnd(0, w), rnd(0, h), rnd(1, 4), rnd(1, 3)) }
      const note = (x: number, y: number, ww: number, hh: number, a: number, tone: string, f: () => void) => { g.save(); g.translate(x, y); g.rotate(rad(a)); g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 14; g.shadowOffsetY = 7; g.fillStyle = tone; g.fillRect(0, 0, ww, hh); g.shadowColor = 'transparent'; f(); g.beginPath(); g.arc(ww / 2, 16, 11, 0, 7); g.fillStyle = '#c4201f'; g.fill(); g.beginPath(); g.arc(ww / 2 - 3, 12, 4, 0, 7); g.fillStyle = 'rgba(255,255,255,.7)'; g.fill(); g.restore() }
      note(64, 74, 470, 300, -2.5, '#f7f3ea', () => { text(g, '11+', 34, 170, 170, { color: '#c4161c', weight: 800 }); text(g, 'years', 292, 170, 60, { weight: 700 }); text(g, 'full-stack', 36, 250, 62, { weight: 700 }) })
      note(590, 60, 460, 250, 2.5, '#ffe27a', () => { text(g, 'front end', 32, 104, 68, { weight: 750 }); text(g, '+ back end', 32, 184, 68, { weight: 750 }) })
      note(120, 420, 380, 210, 2, '#a9dcf0', () => { text(g, 'Sunnyvale,', 30, 98, 58, { weight: 700 }); text(g, 'California', 30, 160, 58, { weight: 700 }) })
      note(560, 370, 480, 250, -2, '#f3ead6', () => { text(g, 'make it fast', 34, 108, 70, { font: F.serif, italic: true, weight: 400 }); text(g, 'then make it fun', 34, 188, 64, { font: F.serif, italic: true, weight: 400 }) })
    }))
  }
  private stepped = -1
  private lap!: Thing
  private tool(i: number) {
    once('k' + i, { urgent: !sound.speaking || sound.speaking.id[0] === 'k', wait: 1 })
    this.hit.add(i); if (this.hit.size === 4 && !state.found.has('tools')) { fact('tools'); once('tools', { wait: 5 }) }
  }
  /** The scan's screen has no flat of its own: lay one on it. */
  private fitScreen(lap: Thing) {
    const s = lap.parts.screen
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2.42, 1.88), new THREE.MeshStandardMaterial({ roughness: 0.25, color: '#000' }))
    const uv = m.geometry.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i))
    show(m, this.screen.tex, 0.85); m.position.set(0, 1.27, 0.165); s.add(m); m.name = 'live'
  }
  private drawCode() {
    this.screen.draw((g, w, h) => {
      if (this.won > 0) { g.fillStyle = '#1f8a43'; g.fillRect(0, 0, w, h); text(g, 'IT WORKS!', w / 2, h / 2 + 10, 190, { align: 'center', color: '#fff', max: w - 80, weight: 850 }); text(g, '0 errors', w / 2, h / 2 + 130, 84, { font: F.type, align: 'center', color: '#d5ffe0' }); return }
      g.fillStyle = '#10130f'; g.fillRect(0, 0, w, h)
      let n = this.typed, y = 104
      for (let i = 0; i < CODE.length; i++) {
        const s = CODE[i], k = clamp(n, 0, s.length); n -= s.length
        text(g, s.slice(0, k), 50, y, 62, { font: F.type, color: i % 3 === 1 ? '#ffcf7a' : i % 3 === 2 ? '#8fd6a1' : '#d9e3cf' })
        if (k < s.length || i === CODE.length - 1) { g.fillStyle = '#ff9a2e'; g.font = `700 62px ${F.type}`; g.fillRect(50 + g.measureText(s.slice(0, k)).width + 5, y - 48, 32, 60); if (k < s.length) break }
        y += 104
      }
    })
  }
  private key() {
    if (this.won > 0) return
    const all = CODE.join('').length
    this.typed = Math.min(all, this.typed + 7 + Math.floor(rnd(0, 5))); sound.hit('key', this.lap.x, 0.9); this.lap.jiggle(0.25)
    burst(this.lap.x + rnd(-1.2, 1.2), 0.7, rnd(-0.6, 0.6), 2, 4, ['#8fd6a1', '#ffcf7a'], 0.5, 0.12)
    once('typing', { wait: 3 })
    if (this.typed >= all) this.ship()
    this.drawCode()
  }
  private ship() {
    this.won = 4.5; sound.hit('ding', this.lap.x); sound.hit('party', this.lap.x); once('ship', { wait: 5, urgent: true }); view.punch = 0.05
    burst(this.lap.x, 2, -0.6, 80, 10, JOY, 1.3, 0.15); babies.burst(5, this.lap.x, 1.7, -0.6, 11)
  }

  topple() {
    if (this.fallen) return
    this.fallen = true
    const [, , , , , y, e, n] = this.letters
    for (const t of [...this.letters, ...this.stacks, this.plank]) t.loose()
    y.kick(3.4, 3.4, 0.2, 0.7); after(0.1, () => e.kick(3.4, 4.8, 0.3, 0.7)); after(0.18, () => n.kick(4.4, 6, 0.5, 0.8))
    after(0.25, () => { sound.hit('dominoes', this.x0 + 9); this.stacks.forEach((b, i) => { if (i > 5) b.kick(4 + i * 0.4, 1.5, -1 + (i % 3), 0.5) }) })
    after(0.42, () => this.letters.slice(0, 5).forEach((l, i) => after(i * 0.07, () => l.kick(1.6, 3.6, 3.6 + (i % 2), 0.8))))
    after(0.8, () => { this.stacks.forEach((b, i) => { if (i < 6 && i > 1) b.kick(-1.5, 1, 3, 0.4) }) })
    // there was somebody in every letter
    ;[y, e, n, ...this.letters.slice(0, 5)].forEach((l, i) => after(0.55 + i * 0.19, () => {
      const p = l.pos; sound.hit('pop', p.x, 1, 0.8 + i * 0.07); burst(p.x, p.y + 0.6, p.z, 26, 8, JOY, 0.9, 0.14); puff(p.x, p.y + 0.5, p.z, 6, 0.4, '#fff3dc', 3, 0.5); l.hide(); babies.burst(2, p.x, p.y + 0.6, Math.max(-1.4, p.z), 9); view.punch = 0.02
    }))
    after(0.5, () => { once('name', { urgent: true }); fact('years'); once('years', { wait: 8 }) })
  }
  private drink() {
    this.spilt = true; const b = this.boba; sound.hit('spill', b.x); after(0.1, () => sound.hit('pearls', b.x)); once('boba', { wait: 4, urgent: true })
    this.wet.visible = true; this.wet.position.x = b.x + 0.4; this.wet.position.z = 0.3
    const lid = b.parts.lid; if (lid) lid.visible = false
    b.kick(2, 9, 1, 2); for (let i = 0; i < this.pearls.n; i++) after(i * 0.012, () => this.pearls.drop(b.x + rnd(-0.2, 0.2), 0.8 + rnd(0, 0.4), rnd(-0.2, 0.3), rnd(-5, 6), rnd(6, 14), rnd(-2, 3)))
    duck.sugar = 7; sound.hit('boing', b.x)
  }
  tick(h: number) {
    if (!this.spilt && this.boba.broken) this.drink()
    if (this.won > 0) { this.won -= h; if (this.won <= 0) { this.typed = 0; this.drawCode() } }
  }
  frame(dt: number) {
    if (this.wet.visible) { const s = this.wet.scale.x; this.wet.scale.setScalar(s + (1 - s) * ease(1.6, dt)) }
    for (const k of this.keys) { k.dip = Math.max(0, k.dip - dt * 4); k.t.group.scale.y = 0.98 * (1 - Math.sin(k.dip * Math.PI) * 0.35) }
  }
  tidy() { this.fallen = this.spilt = false; this.typed = this.won = 0; this.hit.clear(); this.drawCode(); this.wet.visible = false; this.wet.scale.setScalar(0.01); const lid = this.boba.parts.lid; if (lid) lid.visible = true }
}
