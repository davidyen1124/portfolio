// 2025 to now. A room that zooms, meetings that turn up inside other things, a video wall with its own buttons, and a page nobody may read.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { sound } from '../sound'
import { F, cover, paper, pic, print, text, type Print } from '../prints'
import { developed, feed, isPhone, meshes, plain, view } from '../gfx'
import { button } from '../gadgets'
import { burst } from '../fx'
import { breathe } from '../warm'
import { clamp, ease, rnd } from '../util'

const V = new THREE.Vector3()
const NAMES = ['Duck', 'Also Duck', 'Duck (phone)', 'Duck 4', 'The Duck', 'Duck, Inc.', 'Ducky', 'Mr. Duck', 'Duck 9', 'Real Duck', 'Quack', 'Duck’s iPad', 'New Duck', 'Duck Jr.', 'Duckling', 'Host']
const TINT = ['#ffffff', '#ff8fbd', '#79f0ff', '#a8ff8a', '#ffb44a', '#c49bff']
const N = [1, 2, 3, 4]

export class Zoom extends Room {
  models = ['w_zoom', 'mic', 'button', 'webcam', 'tube', 'laptop', 'phone']
  noises = ['click', 'zap', 'pop', 'button', 'paper', 'hum', 'inflate', 'squeal', 'heavy', 'pages', 'party']
  label: [string, string] = ['ZOOM', '████████ Engineer · 2025 to now']
  title: [string, string] = ['Zoom', '2025 to now']
  music = 'office'
  spots: [number, number, string][] = [[1.6, 1.6, 'zoom'], [9.4, 1.6, 'video'], [22.2, 1.6, 'secret']]
  lines = ['zoom', 'big', 'small', 'meeting', 'video', 'me', 'unmute', 'secret', 'secret2']
  private sized = 0
  private calls: { t: Thing; m: THREE.Mesh | null; on: boolean; off: Print; m4: THREE.MeshStandardMaterial | null }[] = []
  private wall!: THREE.Mesh; private wallMat!: THREE.MeshStandardMaterial; private grid!: Print; private n = 0; private flip = 0; private turned = 0; private hue = 0; private wallT!: Thing; private host = 0; private hostT = 0
  private mic!: Thing; private quiet = 0
  private cam!: Thing
  private eye = feed(isPhone ? 448 : 768, isPhone ? 224 : 384); private snap = 0
  private bars: Thing[] = []

  async build() {
    this.word('w_zoom', 5.0, 0, -3.3, 0.8)
    await breathe()
    // the company, as two buttons
    button(this, 3.7, 0, '#2d6cff', 'ZOOM IN', () => this.zoom(2.25))
    button(this, 6.7, 0, '#ff9a2e', 'ZOOM OUT', () => this.zoom(0.42))

    await breathe()
    // Meeting SDK: a meeting, inside other people's things
    const idle = (w: number, h: number, name: string, c: string) => print(w, h, (g) => { const q = g.createLinearGradient(0, 0, w, h); q.addColorStop(0, c); q.addColorStop(1, '#10131c'); g.fillStyle = q; g.fillRect(0, 0, w, h); text(g, name, w / 2, h / 2 + 24, 64, { align: 'center', color: '#fff', max: w - 40, weight: 800 }) })
    const add = (name: string, x: number, z: number, turn: number, scale: number, label: string, c: string, shape?: { boxes: number[][] }) => {
      const t = this.put(name, { at: [x, 0, z], turn, scale, mass: 4, kind: 'fixed', sound: 'plastic', shape }), off = idle(name === 'phone' ? 300 : 512, name === 'phone' ? 640 : 288, label, c)
      t.solid = true
      let m: THREE.Mesh | null = null
      if (name === 'laptop') { m = new THREE.Mesh(new THREE.PlaneGeometry(2.42, 1.88), plain(this.id, { roughness: 0.25, color: '#000' })); const uv = m.geometry.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i)); m.position.set(0, 1.27, 0.165); t.parts.screen.add(m) } else m = meshes(t.group, 'screen')[0] ?? null
      const one = { t, m, on: false, off, m4: m ? developed(m.material as THREE.MeshStandardMaterial) : null }; off.tex.colorSpace = THREE.NoColorSpace; this.calls.push(one); this.screen(one)
      const go = () => this.call(one); t.onPoke = () => { go(); return true }; t.onQuack = (f) => { if (f > 2) go(); return false }
    }
    add('tube', 18.7, -3.3, 6, 0.78, 'CARTOONS', '#d8432f'); add('laptop', 21.0, -2.2, -6, 0.62, 'SHOP', '#1f8f5f', { boxes: [[0, 0.17, 0, 1.07, 0.16, 0.74]] }); add('phone', 19.75, -1.5, -8, 1.0, 'GAME', '#7b4fd0')

    await breathe()
    // Video SDK: the same video, your own buttons
    this.wallT = this.slab(8.4, 4.2, 0.16, { color: '#0a0b10', roughness: 0.3 }, { at: [13.0, 2.2, -4.7], mass: 9, kind: 'fixed', sound: 'glass', blob: false }); this.wallT.solid = true
    this.wallMat = developed(plain(this.id, { color: '#050506', emissive: '#ffffff', emissiveMap: this.eye.tex, emissiveIntensity: 1, roughness: 0.2 }))
    const face = new THREE.PlaneGeometry(8.2, 4.0)
    this.wall = new THREE.Mesh(face, this.wallMat); this.wall.position.set(0, 2.1, 0.09); this.wallT.group.add(this.wall)
    this.grid = print(isPhone ? 820 : 1230, isPhone ? 400 : 600)
    const over = new THREE.Mesh(face.clone(), new THREE.MeshBasicMaterial({ map: this.grid.tex, transparent: true, depthWrite: false })), ov = over.geometry.getAttribute('uv'); for (let i = 0; i < ov.count; i++) ov.setY(i, 1 - ov.getY(i))
    over.position.set(0, 2.1, 0.1); over.renderOrder = 3; this.wallT.group.add(over); this.drawGrid()
    this.wallT.onPoke = () => { this.more(); return true }
    button(this, 10.4, 0, '#22b35e', 'MORE', () => this.more())
    button(this, 13.0, 0, '#e0336b', 'FLIP', () => { this.flip++; sound.hit('whoosh', this.x0 + 13); once('video', { wait: 3 }) })
    button(this, 15.6, 0, '#8a4bff', 'COLOR', () => { this.hue = (this.hue + 1) % TINT.length; sound.hit('zap', this.x0 + 15.6, 0.6) })
    this.cam = this.put('webcam', { at: [11.7, 0, 1.75], turn: 180, scale: 0.62, mass: 0.7, sound: 'plastic', shape: 'hull' })

    await breathe()
    // the mute button of the whole room
    this.mic = this.put('mic', { at: [1.5, 0, -2.0], mass: 7, sound: 'heavy', shape: 'cyl' }); this.mic.pin(); this.mic.solid = true
    this.mic.onPoke = () => { this.mute(); return true }; this.mic.onQuack = (f) => { if (f > 2) this.mute(); return false }

    await breathe()
    // what he does here
    const boss = await pic('boss')
    const page = print(840, 980, (g, w, h) => {
      paper(g, w, h, '#efe9da', 0.6)
      text(g, 'TOP SECRET', w / 2, 116, 92, { align: 'center', color: '#c4161c', weight: 850 }); text(g, 'What David does here:', w / 2, 210, 52, { align: 'center', weight: 700, max: w - 80 })
      g.save(); g.beginPath(); g.roundRect(90, 260, w - 180, 610, 20); g.clip(); cover(g, boss, 90, 260, w - 180, 610, 0.5, 0.3); g.restore()
      text(g, 'a duck', w / 2, 944, 62, { align: 'center', weight: 800 })
    })
    this.sign(3.6, 4.2, 0.08, page.tex, { at: [23.6, 0.02, -2.9], tilt: [-5, -7, 0], mass: 2, sound: 'paper', blob: false }).pin()
    ;[2.68, 1.92, 1.16, 0.4].forEach((y, i) => {
      const b = this.slab(3.3, 0.8, 0.22, { color: '#08080a', roughness: 0.35 }, { at: [23.62 - i * 0.04, y - 0.3, -2.6 + i * 0.07], tilt: [-5, -7, 0], mass: 1.4, sound: 'heavy', blob: false })
      b.pin(); b.keep = true; b.onQuack = (f) => { if (f > 1.5) this.reveal(); return !b.pinned }; b.onPoke = () => { if (!b.pinned) return false; this.reveal(); return true }; this.bars.push(b)
    })
  }
  private zoom(s: number) {
    this.sized = 9; duck.grow(s); const big = s > 1
    sound.hit(big ? 'inflate' : 'squeal', duck.x, 1, big ? 0.8 : 1.4); once(big ? 'big' : 'small', { wait: 2, urgent: true })
    if (big) { babies.scatter(6); babies.blast(duck.x, 0, 0, 7, 9); view.punch = 0.06 } else view.punch = -0.05
    burst(duck.x, 0.8, 0.4, 24, 6, ['#8fb4ff', '#fff'], 0.7, 0.13)
  }
  private screen(c: Zoom['calls'][number]) {
    const m = c.m4; if (!m) return
    m.map = null; m.color.set('#050506'); m.emissive.set('#ffffff'); m.emissiveIntensity = c.on ? 1.05 : 0.8; m.emissiveMap = c.on ? this.eye.tex : c.off.tex; m.needsUpdate = true
  }
  private call(c: Zoom['calls'][number]) {
    c.on = !c.on; this.screen(c); c.t.jiggle(1.1); sound.hit(c.on ? 'pop' : 'click', c.t.x); if (!c.on) return
    burst(c.t.x, 1.4, -1.2, 22, 7, ['#2d6cff', '#fff', '#8fb4ff'], 0.7, 0.13); babies.burst(1, c.t.x, 1.4, c.t.pos.z + 0.8, 9)
    fact('meeting'); once('meeting', { wait: 5 })
  }
  private more() {
    this.n = (this.n + 1) % N.length; sound.hit('pop', this.x0 + 13, 1, 0.8 + this.n * 0.2); this.drawGrid(); this.wallT.jiggle(0.5); burst(this.x0 + 13, 4.3, -4.4, 30, 9, ['#3ddc84', '#fff', '#8fb4ff'], 0.8, 0.14)
    fact('video'); if (this.n > 1) once('me', { wait: 4 }); else once('video', { wait: 3 })
    if (N[this.n] === 4) { sound.hit('party', this.x0 + 13); babies.burst(4, this.x0 + 13, 3.4, -3.6, 9) }
  }
  private drawGrid() {
    const k = N[this.n], uv = this.wall.geometry.getAttribute('uv'); for (let i = 0; i < 4; i++) uv.setXY(i, (i % 2) * k, i < 2 ? 0 : k); uv.needsUpdate = true
    this.grid.draw((g, w, h) => {
      g.clearRect(0, 0, w, h); const cw = w / k, ch = h / k, s = Math.max(22, 60 / k)
      for (let y = 0; y < k; y++) for (let x = 0; x < k; x++) {
        const i = y * k + x; g.strokeStyle = '#0a0b10'; g.lineWidth = 12; g.strokeRect(x * cw, y * ch, cw, ch)
        if (i === this.host % (k * k)) { g.strokeStyle = '#3ddc84'; g.lineWidth = 9; g.strokeRect(x * cw + 9, y * ch + 9, cw - 18, ch - 18) }
        g.font = `700 ${s}px ${F.big}`; const tw = g.measureText(NAMES[i]).width; g.fillStyle = 'rgba(8,9,14,.72)'; g.beginPath(); g.roundRect(x * cw + 18, (y + 1) * ch - s * 1.9, tw + s * 0.9, s * 1.45, 8); g.fill(); text(g, NAMES[i], x * cw + 18 + s * 0.45, (y + 1) * ch - s * 0.85, s, { color: '#fff' })
      }
    })
  }
  private mute() {
    if (this.quiet > 0) return
    this.quiet = 3.4; duck.mime = true; sound.hit('click', this.mic.x); sound.hush(); sound.gag(true); babies.dance = 3.4
  }
  private reveal() {
    if (!this.bars[0].pinned) return
    this.bars.forEach((b, i) => after(0.05 + i * 0.16, () => { b.loose(rnd(-1.5, 1.5), 2.4, 6.5 - i, 0.9); sound.hit('heavy', b.x, 0.7) }))
    after(0.8, () => { sound.hit('party', this.x0 + 23.5); burst(this.x0 + 23.6, 3, -2, 50, 8, ['#ffd257', '#fff', '#ff5d73'], 1, 0.14); once('secret2', { wait: 6 }) })
  }
  tick(h: number) {
    if (this.sized > 0) { this.sized -= h; if (this.sized <= 0) { duck.grow(1); sound.hit('pop', duck.x, 0.7) } }
    if (this.quiet > 0) { this.quiet -= h; if (this.quiet <= 0) { duck.mime = false; sound.gag(false); once('unmute', { urgent: true }) } }
    for (const c of this.calls) if (!c.on && !c.t.userTouched && this.near(c.t.x - this.x0, 0.7)) { c.t.userTouched = true; this.call(c) }
    if (this.near(23.6, 1) && this.bars[0]?.pinned) this.reveal()
    if ((this.hostT -= h) < 0) { this.hostT = rnd(0.7, 2); this.host = (Math.random() * 16) | 0; if (this.near(13, 9)) this.drawGrid() }
  }
  frame(dt: number, t: number) {
    const mute = this.quiet > 0
    for (const m of meshes(this.mic.group, 'glow')) { const s = m.material as THREE.MeshStandardMaterial; s.emissive.set(mute ? '#ff2417' : '#35ff8a'); s.emissiveIntensity = mute ? 1.4 + Math.sin(t * 9) * 0.8 : 1.1 }
    this.turned += (this.flip * Math.PI - this.turned) * ease(9, dt); this.wallT.group.rotation.z = 0
    this.wall.rotation.z = this.turned; this.wallMat.emissive.lerp(C.set(TINT[this.hue]), ease(8, dt))
    const head = this.cam.parts.head
    if (head && !this.cam.broken) {
      const p = head.getWorldPosition(V), a = clamp(Math.atan2(-(duck.x - p.x), p.z), -1.25, 1.25)
      head.rotation.y += (a - head.rotation.y) * ease(6, dt)
    }
    // the feed runs at a webcam's rate
    if ((this.snap -= dt) < 0) {
      this.snap = 1 / 15
      // over the buttons and a little from the side, wherever the duck is
      const c = this.eye.cam, s = duck.size, y = duck.root.position.y + 0.66 * s; c.position.set(duck.x + 0.9 * s, y + 0.55 * s, 1.2 + 2.1 * s); c.lookAt(duck.x, y, 0)
      this.see(false); this.eye.take(); this.see(true)
    }
  }
  /** A camera can't film its own picture. */
  private see(on: boolean) { this.cam.group.visible = on && !this.cam.away; this.wallT.group.visible = on; for (const c of this.calls) if (c.m && c.on) c.m.visible = on }
  tidy() { this.quiet = this.sized = this.n = this.flip = this.hue = 0; duck.mime = false; sound.gag(false); this.drawGrid(); for (const c of this.calls) { c.on = false; c.t.userTouched = false; this.screen(c) } }
}
const C = new THREE.Color()
