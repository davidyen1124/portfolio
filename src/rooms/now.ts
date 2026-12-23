// 2026. His name, his lunch, his laptop, the cookies, the robot.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, hooks as _h, once } from '../game'
import { Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, cover, paper, pic, print, show, text, wrap, type Print } from '../prints'
import { puddle, sparks } from '../fx'
import { meshes } from '../gfx'
import { button } from '../gadgets'
import { clamp, ease, rnd, rad } from '../util'
void _h; void sparks

const CODE = ['const duck = await hire()', 'if (slow) makeFast()', 'bundle.delete("two thirds")', 'while (duck.walks) type()', 'return <Career newestFirst />', 'await coffee()  // blocked', 'git push --with-feathers', 'export default David']

export class Now extends Room {
  models = ['w_name', 'books', 'boba', 'pearl', 'laptop', 'phone', 'keycap', 'jar', 'cookie', 'button', 'robot', 'lamp', 'succulent', 'croissant', 'penpot', 'pencil', 'wetfloor', 'glasses', 'duck']
  lines = ['hello', 'name', 'name2', 'boba', 'recruiter', 'recruiter-d', 'typing', 'ship', 'esc', 'jar', 'cookie-yes', 'cookie-awkward', 'cookie-no', 'hr1']
  noises = ['pearls', 'vibrate', 'cookie', 'lid', 'spill', 'ding', 'crunch', 'smash', 'boing']
  music = 'caper'
  label: [string, string] = ['DAVID YEN', 'full-stack engineer · Sunnyvale, CA']
  onBot: () => void = () => {}
  fallen = false
  private spilt = false
  private typed = 0
  private screen!: Print
  private cookies: Thing[] = []
  private rain = 0
  private phone?: Thing
  private phoneScreen?: Print
  private buzz = 0
  private robot!: Thing
  private visage!: Print
  private esc?: Thing
  private escDown = 0
  private letters: Thing[] = []
  private stacks: Thing[] = []
  private plank!: Thing

  async build() {
    const K = 0.68
    // two stacks of books, a plank, and his name on it
    const thick = [0.45, 0.32, 0.3, 0.27, 0.22, 0.24, 0.27, 0.28]
    const stacks = this.stacks
    for (const [cx, ids] of [[5.75, [1, 3, 7, 4, 8, 6]], [10.75, [6, 8, 1, 4, 3, 7]]] as const) {
      let y = 0
      ids.forEach((n, i) => {
        const t = this.piece('books', 'b' + n, { at: [cx + (i % 2 ? 1.1 : 1.2), y + thick[n - 1] / 2, -2.05 + (i % 3) * 0.06], tilt: [0, 0, 90], mass: 1.4, price: 65, label: 'Encyclopedia', sound: 'cardboard', shape: 'box' })
        const h = t.half.x * 2; t.group.position.y = y + t.half.x; t.home.p.y = t.group.position.y; t.place(t.home.p.x, t.home.p.y, t.home.p.z, t.home.q); t.body!.sleep()
        y += h + 0.004; stacks.push(t)
      })
      this.top = Math.max(this.top, y)
    }
    const oak = this.shell.mats.get('panel')!.clone(); oak.lightMap = null; oak.onBeforeCompile = () => {}; oak.customProgramCacheKey = () => 'oak'
    this.plank = this.slab(7.7, 0.24, 1.45, oak, { at: [8.25, this.top + 0.005, -2], mass: 2.5, price: 40, label: 'Shelf, inside the shelf', sound: 'wood' })
    const at = [-7.54, -5.23, -2.8, -1.27, 0.16], mid = -3.69
    at.forEach((x, i) => this.letters.push(this.piece('w_name', 'L' + i, { at: [8.25 + (x - mid) * K, this.top + 0.255, -1.95], scale: K, mass: 0.9, price: 90, label: 'Letter, enamel', sound: 'metal', shape: 'hull' })))
    ;[3.15, 5.3, 7.44].forEach((x, i) => {
      const t = this.piece('w_name', 'L' + (i + 5), { at: [8.3 + (x - 5.3) * K, 0.003, -0.1], scale: K, mass: 0.7, price: 90, label: 'Letter, enamel', sound: 'metal', shape: 'hull' })
      this.letters.push(t); t.onTouch = () => this.topple()
    })
    // everything stands still until somebody touches the name
    for (const t of [...this.letters, ...stacks, this.plank]) { t.pin(); t.keep = true; t.onQuack = (p) => { if (p > 2) this.topple(); return true } }

    // lunch
    const boba = this.put('boba', { at: [13.1, 0, 0.1], mass: 0.7, price: 7, label: 'Bubble tea, large, less ice', sound: 'plastic', shape: 'cyl' })
    const wet = puddle(this.id, '#8a5a38', 4.2); this.extra.add(wet)
    const pearls = Array.from({ length: 16 }, () => this.put('pearl', { at: [13, 0, 0], hidden: true, mass: 0.06, shape: 'ball', bounce: 0.45, sound: 'none', blob: false, slip: 0.3 }))
    this.spill = () => {
      if (this.spilt || !boba.broken) return
      this.spilt = true; sound.hit('spill', boba.x); after(0.1, () => sound.hit('pearls', boba.x))
      once('boba', { wait: 5 })
      wet.visible = true; wet.position.x = boba.x + 0.6; wet.position.z = 0.3; this.wet = wet
      pearls.forEach((p, i) => after(i * 0.03, () => p.drop(boba.x + rnd(-0.2, 0.2), 0.7 + rnd(0, 0.4), boba.pos.z + rnd(-0.2, 0.2), rnd(-4, 5), rnd(2, 6), rnd(-1, 3))))
      const lid = boba.parts.lid; if (lid) lid.visible = false
    }
    this.put('wetfloor', { at: [15.0, 0, -2.6], turn: 14, mass: 0.6, price: 24, label: 'Wet floor sign (ironic)', sound: 'plastic', shape: 'hull' })

    // the phone that rings
    this.phone = this.put('phone', { at: [12.1, 0, -1.5], turn: 8, mass: 0.4, price: 999, label: 'Phone, screen now abstract', sound: 'glass' }); this.phone.pin(); this.phone.keep = true
    this.phone.onQuack = () => { this.phone!.loose(); return true }
    this.phoneScreen = print(380, 800); this.drawPhone('')
    for (const m of meshes(this.phone.group, 'screen')) show(m, this.phoneScreen.tex, 0.9)

    // the laptop types what is walked on
    const lap = this.put('laptop', { at: [16.9, 0, -0.55], mass: 8, price: 2499, label: 'Laptop (work)', sound: 'plastic', shape: { boxes: [[0, 0.27, 0, 1.72, 0.26, 1.2], [0, 1.65, -1.25, 1.65, 1.1, 0.14]] } })
    this.screen = print(1024, 720); this.drawCode()
    this.fitScreen(lap)
    lap.onStand = () => { if (Math.abs(duck.vx) > 0.5 && this.stepped !== duck.steps) { this.stepped = duck.steps; this.key() } }
    lap.onLand = () => { this.key(); this.key() }
    lap.onPoke = () => { this.key(); this.key(); return true }
    this.put('croissant', { at: [19.3, 0, -2.4], turn: 30, mass: 0.3, price: 5, label: 'Croissant', sound: 'cardboard', shape: 'hull' })
    this.put('glasses', { at: [14.2, 0, -3.4], turn: -20, mass: 0.2, price: 140, label: 'Glasses (reads diffs)', sound: 'glass' })

    this.esc = this.put('keycap', { at: [20.4, 0, 0], mass: 0.9, price: 12, label: 'Esc', sound: 'plastic', shape: 'hull' })
    for (const m of meshes(this.esc.group, 'print')) show(m, print(256, 256, (g, w, h) => { g.fillStyle = '#c4201f'; g.fillRect(0, 0, w, h); text(g, 'esc', 40, 110, 96, { color: '#fff', weight: 600 }) }).tex)
    const esc = () => { if (this.escDown < 0.4) { this.escDown = 1; sound.hit('key', this.esc!.x, 1.2, 0.7); once('esc') } }
    this.esc.onLand = esc; this.esc.onPoke = esc; this.esc.onTouch = esc

    // cookies
    const jar = this.put('jar', { at: [25.0, 0, -1.7], mass: 3, price: 38, label: 'Cookie jar', sound: 'glass', shape: 'cyl' })
    const holder = new THREE.Group()
    for (let i = 0; i < 9; i++) { const c = this.cookie(i, false); c.position.set(rnd(-0.45, 0.45), 0.16 + i * 0.2, rnd(-0.42, 0.42)); c.rotation.set(rnd(-0.5, 0.5), rnd(0, 6), rnd(-0.5, 0.5)); holder.add(c) }
    jar.group.add(holder)
    for (let i = 0; i < 34; i++) { const g = new THREE.Group(); g.add(this.cookie(i, true)); this.cookies.push(this.put('cookie', { at: [24, 0, 0], hidden: true, mass: 0.16, price: 2, label: 'Cookie, accepted', sound: 'cookie', shape: 'cyl', bounce: 0.25, slip: 0.7, blob: false }, g)) }
    button(this, 23.0, 0, '#2f9e44', 'ACCEPT ALL', () => {
      if (!once('cookie-yes', { urgent: true })) sound.hit('ding', this.x0 + 23)
      once('cookie-awkward', { wait: 12 }); this.rain = 34
      const l = jar.parts.lid; if (l) { sound.hit('lid', jar.x); this.pop(l) }
    })
    button(this, 27.1, 0, '#8d8d88', 'reject', () => {
      once('cookie-no', { urgent: true }); sound.hit('aww', this.x0 + 27); jar.kick(-2.5, 3, 1.5, 1.2); after(1.1, () => jar.kick(-1.5, 4, 5.5, 1.5))
    })
    this.robot = this.put('robot', { at: [26.0, 0, -3.3], turn: -12, mass: 3.4, price: 220, label: 'A.I., wind-up', sound: 'metal', shape: { boxes: [[0, 0.35, 0, 0.45, 0.35, 0.3], [0, 1.1, 0, 0.62, 0.45, 0.32], [0, 1.75, 0, 0.6, 0.32, 0.35]] } })
    this.robot.group.position.set(28.9 + this.x0 - 1.3, 0, -1.5); this.robot.home.p.copy(this.robot.group.position); this.robot.place(this.robot.home.p.x, 0, -1.5); this.robot.body!.sleep()
    this.visage = print(512, 256); this.drawFace(0)
    for (const m of meshes(this.robot.group, 'screen')) show(m, this.visage.tex, 1.1)
    this.robot.onPoke = () => { this.onBot(); return true }
    this.robot.onTouch = () => { if (this.visits < 99) { this.visits = 99; this.onBot() } }

    // the back of the shelf
    this.put('lamp', { at: [21.9, 0, -3.5], turn: 20, mass: 5, price: 85, label: 'Desk lamp', sound: 'metal', shape: { boxes: [[0, 0.15, 0, 0.7, 0.15, 0.7], [0, 2.4, 0, 0.25, 2.1, 0.25]] } })
    this.put('succulent', { at: [2.2, 0, -3.2], mass: 1.6, price: 18, label: 'Plant (was fine)', sound: 'ceramic', shape: 'hull' })
    this.put('penpot', { at: [19.9, 0, -3.7], mass: 0.8, price: 9, label: 'Pencil cup', sound: 'plastic', shape: 'cyl' })
    for (let i = 0; i < 4; i++) this.put('pencil', { at: [19.75 + i * 0.1, 0.15, -3.75 + (i % 2) * 0.14], tilt: [0, i * 40, 80 + i * 4], mass: 0.08, price: 1, label: 'Pencil', sound: 'tiny', shape: 'box', blob: false })

    const boss = await pic('boss')
    this.card('poster', print(720, 864, (g, w, h) => { cover(g, boss, 0, 0, w, h, 0.5, 0.35) }))
    this.card('notes', print(1120, 704, (g, w, h) => {
      g.fillStyle = '#b98a5a'; g.fillRect(0, 0, w, h)
      for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${Math.random() < 0.5 ? '70,40,15' : '235,190,130'},${rnd(0.08, 0.4)})`; g.fillRect(rnd(0, w), rnd(0, h), rnd(1, 4), rnd(1, 3)) }
      const note = (x: number, y: number, ww: number, hh: number, a: number, tone: string, f: () => void) => { g.save(); g.translate(x, y); g.rotate(rad(a)); g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 14; g.shadowOffsetY = 7; g.fillStyle = tone; g.fillRect(0, 0, ww, hh); g.shadowColor = 'transparent'; f(); g.beginPath(); g.arc(ww / 2, 16, 11, 0, 7); g.fillStyle = '#c4201f'; g.fill(); g.beginPath(); g.arc(ww / 2 - 3, 12, 4, 0, 7); g.fillStyle = 'rgba(255,255,255,.7)'; g.fill(); g.restore() }
      note(70, 70, 430, 540, -2.5, '#f3ead6', () => { text(g, 'COOKIE POLICY', 34, 84, 44, { font: F.type }); g.font = `400 34px ${F.type}`; g.fillStyle = '#2b2620'; let y = 144; for (const s of ['1. They are in the jar.', '2. We both know you will press the green one.', '3. The other button works. It just makes everybody sad.']) y = wrap(g, s, 34, y, 370, 42) + 18 })
      note(560, 90, 250, 250, 3, '#ffe27a', () => { text(g, 'npm run', 26, 96, 44, { font: F.type }); text(g, 'fix-duck', 26, 150, 44, { font: F.type }); text(g, '(not found)', 26, 204, 28, { font: F.type, weight: 400 }) })
      note(850, 60, 210, 210, -4, '#a9dcf0', () => { text(g, 'YOU ARE', 24, 100, 38, { font: F.type }); text(g, 'HERE ↓', 24, 150, 38, { font: F.type }) })
      note(600, 390, 440, 230, -1.5, '#f7f3ea', () => { text(g, 'It depends.', 30, 116, 72, { font: F.serif, italic: true, weight: 400 }); text(g, 'every senior engineer', 32, 176, 28, { font: F.type, weight: 400 }) })
    }))
  }
  private top = 0
  private wet?: THREE.Mesh
  private stepped = -1
  spill: () => void = () => {}
  private lidT = 0; private lidO?: THREE.Object3D
  private pop(l: THREE.Object3D) { this.lidO = l; this.lidT = 1 }
  private cookie(i: number, centred: boolean) {
    const src = this.prop('cookie', 0, 0, 0); this.extra.remove(src)
    const g = src.getObjectByName('abc'[i % 3]) ?? src; g.position.set(0, 0, 0); if (!centred) g.scale.setScalar(0.95)
    g.removeFromParent(); return g
  }
  /** The scan's screen has no flat of its own: lay one on it. */
  private fitScreen(lap: Thing) {
    const s = lap.parts.screen
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2.42, 1.88), new THREE.MeshStandardMaterial({ roughness: 0.25, color: '#000' }))
    const uv = m.geometry.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i))
    show(m, this.screen.tex, 0.85); m.position.set(0, 1.27, 0.165); s.add(m); m.name = 'live'; this.live3d = m
  }
  live3d?: THREE.Mesh
  private drawCode() {
    this.screen.draw((g, w, h) => {
      g.fillStyle = '#10130f'; g.fillRect(0, 0, w, h)
      let n = this.typed, y = 74
      for (let i = 0; i < CODE.length; i++) {
        const s = CODE[i], k = clamp(n, 0, s.length); n -= s.length
        text(g, String(i + 1), 34, y, 34, { font: F.type, weight: 400, color: '#47513f' })
        text(g, s.slice(0, k), 100, y, 38, { font: F.type, color: i % 3 === 1 ? '#ffcf7a' : i % 3 === 2 ? '#8fd6a1' : '#d9e3cf' })
        if (k < s.length || i === CODE.length - 1) { g.fillStyle = '#ff9a2e'; g.font = `700 38px ${F.type}`; g.fillRect(100 + g.measureText(s.slice(0, k)).width + 4, y - 30, 20, 38); if (k < s.length) break }
        y += 66
      }
      if (n >= 0) { g.fillStyle = '#1f7a3a'; g.fillRect(0, h - 96, w, 96); text(g, '0 errors, 1 duck', 40, h - 34, 46, { font: F.type, color: '#fff' }) }
    })
  }
  private key() {
    const all = CODE.join('').length
    if (this.typed >= all + 1) return
    this.typed = Math.min(all, this.typed + 9 + Math.floor(rnd(0, 5))); sound.hit('key', this.x0 + 16.9, 0.9)
    once('typing', { wait: 5 })
    if (this.typed >= all) { this.typed = all + 1; sound.hit('ding', this.x0 + 16.9); once('ship', { wait: 5 }) }
    this.drawCode()
  }
  private drawPhone(who: string) {
    this.phoneScreen!.draw((g, w, h) => {
      const bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, who ? '#24344a' : '#0a0c10'); bg.addColorStop(1, '#07080b'); g.fillStyle = bg; g.fillRect(0, 0, w, h)
      if (!who) { text(g, '9:41', w / 2, 210, 110, { align: 'center', color: '#dfe6ee', weight: 500 }); return }
      text(g, who, w / 2, 220, 62, { align: 'center', color: '#fff', weight: 600 }); text(g, 'about a job he has', w / 2, 272, 28, { align: 'center', color: '#a9b7c8', weight: 400 })
      for (const [x, c] of [[95, '#e5383b'], [285, '#2fb457']] as const) { g.fillStyle = c; g.beginPath(); g.arc(x, 650, 52, 0, 7); g.fill() }
    })
  }
  private mouth = -1
  private drawFace(open: number) {
    const k = Math.round(open * 4); if (k === this.mouth) return; this.mouth = k
    this.visage.draw((g, w, h) => {
      g.fillStyle = '#071310'; g.fillRect(0, 0, w, h); g.fillStyle = '#7dffc0'; g.shadowColor = '#3dffa0'; g.shadowBlur = 18
      for (const x of [150, 362]) { g.beginPath(); g.roundRect(x - 26, 58, 52, 70, 14); g.fill() }
      g.beginPath(); g.roundRect(166, 176 - k * 5, 180, 12 + k * 12, 10); g.fill()
    })
  }

  topple() {
    if (this.fallen) return
    this.fallen = true
    const [, , , , , y, e, n] = this.letters
    for (const t of [...this.letters, ...this.stacks, this.plank]) t.loose()
    y.kick(3.4, 1.4, 0.2, 0.7); after(0.12, () => e.kick(3.4, 1.8, 0.3, 0.7)); after(0.24, () => n.kick(4.4, 2, 0.5, 0.8))
    // the right stack goes, the plank follows, and the rest of him slides down it
    after(0.4, () => { sound.hit('dominoes', this.x0 + 9); this.stacks.forEach((b, i) => { if (i > 5) b.kick(4 + i * 0.4, 1.5, -1 + (i % 3), 0.5) }) })
    after(0.62, () => this.letters.slice(0, 5).forEach((l, i) => after(i * 0.07, () => l.kick(1.6, 1.6, 2.6 + (i % 2), 0.8))))
    after(1.0, () => { this.stacks.forEach((b, i) => { if (i < 6 && i > 1) b.kick(-1.5, 1, 3, 0.4) }) })
    after(1.1, () => { once('name', { urgent: true }); fact('years') })
    after(3.2, () => once('name2', { wait: 6 }))
    after(12.5, () => this.ring())
  }
  ring() {
    if (!this.live || this.dx < 6) { if (this.live) after(3, () => this.ring()); return }
    if (this.buzz) return
    this.buzz = 2.4; this.phone!.loose(); this.drawPhone('Recruiter'); sound.hit('vibrate', this.phone!.x); after(1.2, () => sound.hit('vibrate', this.phone!.x))
    after(2.3, () => { once('recruiter', { wait: 10, done: () => { once('recruiter-d', { wait: 4 }); this.drawPhone('') } }) })
  }
  tick(h: number) {
    if (this.buzz > 0) { this.buzz -= h; const p = this.phone!; if (Math.sin(this.buzz * 5) > -0.4 && p.pos.y < 0.4) p.kick(rnd(-0.25, 0.3), 0.55, rnd(-0.15, 0.25), 0.25) }
    this.spill()
    if (this.rain > 0 && (this.rainT -= h) < 0) {
      this.rainT = 0.075; const c = this.cookies[34 - this.rain]; this.rain--
      c.drop(this.x0 + rnd(20.6, 28), rnd(9, 11), rnd(-1.6, 1.4), rnd(-2, 2), -4, 0); c.broken = true
    }
    if (!this.jarSaid && this.near(21.6, 1.6)) { this.jarSaid = true; once('jar', { wait: 4 }) }
  }
  private rainT = 0; private jarSaid = false
  frame(dt: number, t: number) {
    if (this.wet?.visible) { const s = this.wet.scale.x; this.wet.scale.setScalar(s + (1 - s) * ease(1.6, dt)) }
    if (this.lidO && this.lidT > 0) { this.lidT -= dt * 0.7; const k = 1 - this.lidT; this.lidO.position.y = 2.2 + Math.sin(k * Math.PI) * 3; this.lidO.rotation.x = k * Math.PI * 4 }
    if (this.esc) { this.escDown = Math.max(0, this.escDown - dt * 2.5); this.esc.group.scale.y = 1 - Math.sin(this.escDown * Math.PI) * 0.22 }
    const bot = sound.speaking?.who === 'bot', r = this.robot.parts
    this.drawFace(bot ? sound.level() : 0)
    if (r.key) r.key.rotation.z += dt * (bot ? 7 : 0.7)
    if (r.head) r.head.rotation.y = bot ? Math.sin(t * 5) * 0.18 : clamp((duck.x - this.robot.x) * 0.12, -0.6, 0.6)
    if (r.arm_l) { r.arm_l.rotation.x = bot ? Math.sin(t * 9) * 0.5 - 0.6 : 0; r.arm_r.rotation.x = bot ? -Math.sin(t * 9) * 0.5 - 0.6 : 0 }
  }
  tidy() { this.fallen = this.spilt = false; this.typed = 0; this.drawCode(); if (this.wet) { this.wet.visible = false; this.wet.scale.setScalar(0.01) } this.rain = 0; this.jarSaid = false; this.buzz = 0 }
}
void paper; void Thing
