// 2025 to now. Highly classified, so everybody is muted, nobody has a camera on, and the page is mostly black bars.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once, state, tween } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, paper, print, text, type Print } from '../prints'
import { feed, isPhone, meshes, plain } from '../gfx'
import { button } from '../gadgets'
import { burst } from '../fx'
import { clamp, ease, rnd } from '../util'

const PEOPLE = [['Camera Broken', '#7a5cff', 'CB'], ['Also Camera Broken', '#1f9d74', 'AC'], ['iPad (4)', '#d9622b', 'i4'], ['Rubber Duck', '#f6b22c', 'RD']]
const V = new THREE.Vector3(), W = new THREE.Vector3()

export class Zoom extends Room {
  models = ['w_zoom', 'mic', 'button', 'webcam', 'folder', 'camera', 'glasses', 'biro', 'notebook', 'penpot']
  noises = ['click', 'zap', 'shutter', 'pages', 'spring', 'pop', 'button', 'paper', 'aww', 'hum']
  label: [string, string] = ['ZOOM', '████████ Engineer · 2025 to now']
  music = 'office'
  spots: [number, number, string][] = [[11, 3.4, 'tile-a'], [12, 5, 'tile-b'], [12, 6, 'tile-c'], [12.5, 6.5, 'tile-d'], [14, 5.5, 'sdk'], [16.4, 3, 'cam-yes']]
  lines = ['zoom-in', 'zoom-out', 'zoom-out2', 'tile-a', 'tile-b', 'tile-c', 'tile-d', 'sdk', 'redact', 'folder', 'cam-yes', 'cam-no']
  private muted = false
  private mic!: Thing
  private tiles: { p: Print; t: Thing; on: number; drawn: string }[] = []
  private cam!: Thing
  private eye = feed(isPhone ? 256 : 448, isPhone ? 128 : 224)
  private aired = 0; private snap = 0; private shut = 0; private shutT = 0
  private bars: Thing[] = []
  private book!: Thing; private open = false
  private spy!: THREE.Group

  build() {
    for (const [i, t] of this.word('w_zoom', 5.3, 0, -3.2, 0.8, { label: 'Letter, blue', price: 110 }).entries()) if (i === 1 || i === 2) t.body!.setAngularDamping(0.1)
    this.mic = this.put('mic', { at: [3.2, 0, -1.5], mass: 7, price: 0, sound: 'heavy', label: 'Microphone', shape: 'cyl' }); this.mic.pin(); this.mic.solid = true
    button(this, 7.6, 0, '#d42a2a', 'UNMUTE', () => this.unmute())

    // the meeting: three cameras that are off, and one that is not
    PEOPLE.forEach((_, i) => {
      const p = print(720, 344), t = this.sign(4.16, 1.98, 0.14, p.tex, { at: [10.85 + (i % 2) * 4.3, i < 2 ? 4.32 : 2.26, -4.55], mass: 3, price: 180, label: 'Colleague, camera off', sound: 'glass', blob: false }, 0.85)
      t.pin(); t.keep = true; t.onQuack = (f) => { if (f > 7.5) t.loose(rnd(-1, 1), 1, 5, 0.5); return f <= 7.5 ? false : undefined }
      this.tiles.push({ p, t, on: 0, drawn: '' }); this.drawTile(i)
    })
    this.cam = this.put('webcam', { at: [17.0, 0, 1.45], turn: 180, scale: 0.72, mass: 0.7, price: 129, label: 'Webcam', sound: 'plastic', shape: 'hull' })
    const no = () => { if (!this.shut) { this.shut = 1; this.shutT = 7; sound.hit('shutter', this.cam.x); after(0.3, () => sound.hit('aww', this.cam.x, 0.7)); once('cam-no', { wait: 5 }) } }
    this.cam.onPoke = () => { no(); return true }
    this.cam.onQuack = (f) => { if (f > 2) no() }

    // the job description
    const page = print(840, 980, (g, w, h) => {
      paper(g, w, h, '#efe9da', 0.6)
      text(g, 'TOP SECRET', w / 2, 108, 74, { font: F.type, align: 'center', color: '#c4161c', spacing: 6 })
      text(g, 'What David does at Zoom:', 74, 210, 42, { font: F.type })
      for (const [y, a, b] of [[300, 0, 690], [420, 0, 610], [540, 0, 690], [660, 0, 330]]) { g.fillStyle = '#0c0c0e'; g.fillRect(74 + a, y, b, 66) }
      text(g, 'and it went really well.', 74, 800, 42, { font: F.type }); text(g, 'Page 1 of ██', w - 74, 912, 30, { font: F.type, weight: 400, align: 'right' })
    })
    this.sign(3.6, 4.2, 0.08, page.tex, { at: [20.4, 0.02, -2.75], tilt: [-5, -7, 0], mass: 2, price: 5, label: 'Job description', sound: 'paper', blob: false }).pin()
    ;[2.72, 2.2, 1.7].forEach((y, i) => {
      const b = this.slab([3.0, 2.66, 3.0][i], 0.36, 0.22, { color: '#08080a', roughness: 0.35 }, { at: [20.42 - i * 0.03, y, -2.46 + i * 0.04], tilt: [-5, -7, 0], mass: 1.4, price: 60, label: 'Redaction', sound: 'heavy', blob: false })
      b.pin(); b.keep = true; b.onQuack = (f) => { if (f > 1.5) this.reveal(); return !b.pinned }; this.bars.push(b)
    })

    // page one
    this.book = this.put('folder', { at: [23.9, 0, 0], mass: 4, price: 0, label: 'Folder', kind: 'fixed', sound: 'paper', shape: { boxes: [[0, 0.13, 0, 1.12, 0.13, 1.5]] } }); this.book.solid = true
    this.face(this.book, 'print', print(560, 780, (g, w, h) => { paper(g, w, h, '#d9b777', 0.9); text(g, 'David’s work', w / 2, 330, 70, { font: F.type, align: 'center' }); g.strokeStyle = '#c4161c'; g.lineWidth = 9; g.save(); g.translate(w / 2, 500); g.rotate(-0.12); g.strokeRect(-210, -58, 420, 104); text(g, 'CLASSIFIED', 0, 20, 68, { font: F.type, align: 'center', color: '#c4161c', max: 390 }); g.restore() }))
    const inside = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 2.8), plain(this.id, { map: print(560, 784, (g, w, h) => { paper(g, w, h, '#f6f1e6', 0.3); text(g, 'nice try.', w / 2, h / 2 - 20, 104, { font: F.serif, italic: true, weight: 400, align: 'center' }) }).tex, roughness: 0.8 }))
    const uv = inside.geometry.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i))
    inside.rotation.x = -Math.PI / 2; inside.position.y = 0.232; inside.receiveShadow = true; this.book.group.add(inside); inside.visible = false; this.inside = inside
    const secret = this.leaves(print(200, 280, (g, w, h) => { paper(g, w, h, '#f6f1e6', 0.3); for (let i = 0; i < 9; i++) { g.fillStyle = '#101012'; g.fillRect(24, 40 + i * 24, rnd(70, 152), 13) } }).tex, 0.7, 0.98, 40)
    const go = () => {
      if (this.open) return
      this.open = true; inside.visible = true; sound.hit('spring', this.book.x); sound.hit('pages', this.book.x)
      secret.emit(28, this.book.x, 0.6, 0, -2, 12, 1, 5); duck.launch(-3.2, 15)
      const c = this.book.parts.cover; tween(0.42, (k) => { if (c) c.rotation.z = Math.sin(Math.min(1, k * 1.12) * Math.PI * 0.5) * 2.86 })
      once('folder', { wait: 5 })
    }
    this.book.onLand = go; this.book.onStand = go; this.book.onPoke = () => { go(); return true }

    this.spy = this.prop('camera', 2.0, 4.1, -3.7, 0, 1)
    this.put('notebook', { at: [12.9, 0, -3.2], turn: 24, mass: 0.6, price: 12, label: 'Meeting notes (empty)', sound: 'paper' })
    this.put('biro', { at: [13.2, 0.26, -3.1], turn: -30, mass: 0.05, price: 1, label: 'Biro', sound: 'tiny', blob: false })
    this.put('glasses', { at: [15.0, 0, -2.6], turn: 14, mass: 0.2, price: 140, label: 'Glasses', sound: 'glass' })
  }
  private inside?: THREE.Mesh

  private drawTile(i: number) {
    const T = this.tiles[i], [name, col, ini] = PEOPLE[i], key = `${T.on > 0.05}`
    if (T.drawn === key || (i === 3 && this.aired)) return
    T.drawn = key
    T.p.draw((g, w, h) => {
      g.fillStyle = '#1b1f2b'; g.fillRect(0, 0, w, h)
      g.fillStyle = col; g.beginPath(); g.roundRect(w / 2 - 68, 66, 136, 136, 34); g.fill(); text(g, ini, w / 2, 158, 70, { color: '#fff', align: 'center' })
      text(g, name, w / 2, 272, 44, { color: '#e9edf6', align: 'center', weight: 600, max: w - 80 })
      if (T.on > 0.05) { g.strokeStyle = '#3ddc84'; g.lineWidth = 16; g.strokeRect(8, 8, w - 16, h - 16) }
    })
  }
  private unmute() {
    if (!this.muted) { if (!state.said.has('zoom-in')) once('zoom-in', { done: () => this.mute() }); return }
    this.muted = duck.mime = false; sound.hit('click', this.mic.x)
    once('zoom-out', { urgent: true, done: () => after(0.7, () => once('zoom-out2', { wait: 6 })) })
  }
  private mute() { if (!this.live0) return; this.muted = duck.mime = true; sound.hit('click', this.mic.x) }
  private get live0() { return this.near(9, 12) }
  private reveal() {
    if (!this.bars[0].pinned) return
    this.bars.forEach((b, i) => after(0.12 + i * 0.22, () => b.loose(rnd(-1.5, 1.5), 1.6, 5.5 - i, 0.7)))
    after(1, () => once('redact', { wait: 6 }))
  }
  tick(h: number) {
    if (this.dx > 2.6 && this.dx < 9 && !state.said.has('zoom-in') && !sound.busy) once('zoom-in', { wait: 2, done: () => this.mute() })
    if (this.muted && !this.near(9, 13)) this.muted = duck.mime = false
    if (this.near(20.2, 0.9) && this.bars[0]?.pinned) this.reveal()
    const s = sound.speaking?.id ?? ''
    if (s === 'tile-a') fact('meeting')
    if (s === 'tile-d' && !this.aired) this.air()
    this.tiles.forEach((T, i) => { T.on += ((s === 'tile-' + 'abc'[i] || (s === 'tile-d' && i === 0) ? 1 : 0) - T.on) * ease(12, h); this.drawTile(i) })
    if (this.shut) { this.shutT -= h; if (this.shutT < 0) this.shut = 0 }
  }
  private air() {
    this.aired = 1; fact('video'); sound.hit('pop', this.x0 + 15)
    const m = this.tiles[3].t.group.children[0] as THREE.Mesh, s = (m.material as THREE.Material[])[0] as THREE.MeshStandardMaterial
    s.emissiveMap = this.eye.tex; s.emissiveIntensity = 1; s.needsUpdate = true
  }
  frame(dt: number, t: number) {
    for (const m of meshes(this.mic.group, 'glow')) { const s = m.material as THREE.MeshStandardMaterial; s.emissive.set(this.muted ? '#ff2417' : '#35ff8a'); s.emissiveIntensity = this.muted ? 1.4 + Math.sin(t * 9) * 0.8 : 1.1 }
    const head = this.cam.parts.head, sh = this.cam.parts.shutter
    if (sh) sh.position.x += ((sh.userData.x ??= sh.position.x) + (this.shut ? 0.5 : 0) - sh.position.x) * ease(14, dt)
    if (head && !this.cam.broken) {
      const p = head.getWorldPosition(V), dx = duck.x - p.x, dz = 0 - p.z, a = clamp(Math.atan2(-dx, -dz), -1.25, 1.25)
      head.rotation.y += ((this.shut ? 0 : a) - head.rotation.y) * ease(6, dt); head.rotation.x += ((this.shut ? 0.5 : 0) - head.rotation.x) * ease(4, dt)
    }
    this.spy.lookAt(W.set(duck.x, 1, 0))
    // the feed runs at a webcam's rate
    if (this.aired && (this.snap -= dt) < 0 && this.tiles[3].t.group.visible && head) {
      this.snap = 1 / 14
      const c = this.eye.cam; head.getWorldPosition(c.position); c.position.y += 0.1
      if (this.shut) c.position.y = -20
      else c.lookAt(duck.x, duck.root.position.y + 0.62, 0)
      this.cam.group.visible = false; this.eye.take(); this.cam.group.visible = true
    }
    if (Math.random() < 0.004) burst(this.x0 + 13, 6.7, -4.6, 3, 1.2, ['#8fb4ff'], 0.4, 0.08)
  }
  tidy() { this.open = false; this.muted = duck.mime = false; this.shut = 0; if (this.inside) this.inside.visible = false; const c = this.book?.parts.cover; if (c) c.rotation.z = 0 }
}
