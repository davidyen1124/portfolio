// 2021 to 2023. Homes: a sofa to jump on, a search box that finds everything, one kitchen piece used everywhere, and a wall with an A and a B.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once, tween } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { sound } from '../sound'
import { cover, paper, pic, print, text, type Print } from '../prints'
import { plain, view } from '../gfx'
import { button } from '../gadgets'
import { burst, puff } from '../fx'
import tiles from '../tiles.json'
import { breathe } from '../warm'
import { clamp, ease, rnd } from '../util'

const LOOT = ['lemon', 'gnome', 'plunger', 'bulb', 'pillow', 'plant', 'croissant', 'gnome', 'lemon', 'frame', 'pillow', 'glasses', 'bulb', 'cat', 'lamp', 'plunger', 'avocado', 'succulent']
export class Houzz extends Room {
  models = ['w_houzz', 'sofa', 'pillow', 'plant', 'drawers', 'box', 'frame', 'island', 'house', 'button', ...new Set(LOOT)]
  noises = ['spring', 'boing', 'drawer', 'drawer2', 'shutter', 'whoosh', 'heavy', 'smash', 'key', 'squeak', 'pop', 'party', 'inflate', 'laugh']
  label: [string, string] = ['HOUZZ', 'Software Engineer · 2021 to 2023']
  title: [string, string] = ['Houzz', '2021 to 2023']
  music = 'waddle'
  lines = ['houzz', 'sofa', 'search', 'feed', 'ab', 'lcp']
  spots: [number, number, string][] = [[1.6, 1.6, 'houzz']]
  private sofa!: Thing; private dip = 0; private bounces = 0
  private chest!: Thing; private pull: number[] = [0, 0, 0, 0, 0, 0]; private loot: Thing[] = []; private found = 0
  private field!: Print; private typed = 0; private box!: Thing
  private frames: { p: Print; x: number; name: string; on: boolean; flash: number; img?: HTMLImageElement }[] = []
  private isles: Thing[] = []; private rain = 0; private rainT = 0
  private group = 0; private pop: Thing[] = []

  async build() {
    this.word('w_houzz', 4.7, 3.42, -4.55, 0.7, { blob: false }).forEach((t) => { t.pin(); t.keep = true; t.onQuack = (f) => { if (f > 7) t.loose(rnd(-1, 1), 1, 5, 0.8); return f > 7 } })
    this.sofa = this.put('sofa', { at: [5.6, 0, -0.4], kind: 'fixed', mass: 20, sound: 'soft', shape: { boxes: [[0, 0.5, 0.2, 2.3, 0.5, 1.0], [0, 1.1, -0.95, 2.6, 1.05, 0.32], [-2.55, 0.7, 0, 0.32, 0.7, 1.2], [2.55, 0.7, 0, 0.32, 0.7, 1.2]] } }); this.sofa.solid = true
    const pillows = [-1.3, 1.4].map((x, i) => this.put('pillow', { at: [5.6 + x, 1.06, -0.85], turn: i * 24 - 10, tilt: [-14, 0, 0], mass: 0.25, sound: 'soft', blob: false }))
    this.sofa.onLand = (v) => {
      if (v < 5) return
      this.bounces++; this.dip = 1; sound.hit('spring', this.sofa.x, 1, 0.9 + this.bounces * 0.05); sound.hit('soft', this.sofa.x)
      duck.launch(duck.vx, Math.min(25, 14 + this.bounces * 3)); once('sofa', { wait: 5 })
      babies.blast(this.sofa.x, 0.4, 0, 4, 10); view.punch = 0.02
      for (const p of pillows) p.kick(rnd(-2, 2), 4 + this.bounces, rnd(0.5, 3), 1.2)
    }

    this.pads.push({ x0: this.sofa.x - 2.2, x1: this.sofa.x + 2.2, y: 1.0, z0: -1.2, z1: 0.8, up: 12, hit: () => { this.dip = Math.max(this.dip, 0.5) } })

    await breathe()
    // the search box is a box
    this.box = this.put('box', { at: [11.2, 0, 0], kind: 'fixed', mass: 6, sound: 'cardboard',  }); this.box.solid = true
    this.field = print(640, 214); this.drawField()
    const sign = new THREE.Mesh(new THREE.PlaneGeometry(1.86, 0.62), plain(this.id, { map: this.field.tex, roughness: 0.5 })), uv = sign.geometry.getAttribute('uv')
    for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i)); sign.position.set(0, 0.88, this.box.half.z + 0.02); this.box.group.add(sign)
    const go = () => this.search()
    this.box.onTouch = go; this.box.onLand = go; this.box.onPoke = () => { go(); return true }
    this.chest = this.put('drawers', { at: [15.0, 0, -3.1], kind: 'fixed', mass: 20, sound: 'wood',  }); this.chest.solid = true
    const BIG = ['plant', 'lamp', 'frame', 'cat', 'gnome', 'plunger', 'succulent']
    this.loot = LOOT.map((n) => this.put(n, { at: [15, 0, 0], hidden: true, scale: n === 'plant' || n === 'lamp' ? 0.42 : n === 'frame' ? 0.6 : BIG.includes(n) ? 0.7 : 0.95, mass: BIG.includes(n) ? 0.9 : 0.35, sound: n === 'cat' || n === 'gnome' || n === 'succulent' ? 'ceramic' : n === 'bulb' || n === 'glasses' ? 'glass' : n === 'pillow' ? 'soft' : 'tiny', shape: 'hull', blob: false }))

    await breathe()
    // pictures that are there before you are
    await Promise.all((['kitchen-a', 'kitchen-b', 'kitchen-c'] as const).map(async (name, i) => {
      const x = 10.6 + i * 3.1, p = print(480, 344), f = this.put('frame', { at: [x, 4.3, -4.72], mass: 0.9, sound: 'wood', blob: false }); f.pin(); f.keep = true
      f.onQuack = (k) => { if (k > 7) f.loose(0, 1, 5); return k > 7 }
      const m = new THREE.Mesh(new THREE.PlaneGeometry(f.half.x * 1.62, f.half.y * 1.56), plain(this.id, { map: p.tex, roughness: 0.4 })), q = m.geometry.getAttribute('uv')
      for (let j = 0; j < q.count; j++) q.setY(j, 1 - q.getY(j)); m.position.set(0, f.half.y, f.half.z * 1 + 0.006); f.group.add(m)
      const one = { p, x, name, on: false, flash: 0, img: undefined as HTMLImageElement | undefined }; this.frames.push(one); this.drawFrame(one)
      one.img = await pic(name)
    }))
    this.frames.sort((a, b) => a.x - b.x)

    for (let i = 0; i < 13; i++) this.isles.push(this.put('island', { at: [20, 0, 0], hidden: true, mass: 1.5, sound: 'heavy', bounce: 0.2 }))
    button(this, 22.4, 0, '#f4f1ea', 'A / B', () => this.swap())
    const house = this.put('house', { at: [25.8, 0, -2.5], turn: -14, mass: 4, sound: 'wood', shape: 'hull' })
    this.put('plant', { at: [18.6, 0, -3.5], mass: 4, sound: 'ceramic', shape: { boxes: [[0, 0.6, 0, 0.6, 0.6, 0.6], [0, 2.4, 0, 0.4, 1.2, 0.4]] } })
    this.pop.push(house)
    const garden = await pic('garden')
    this.card('window', print(900, 830, (g, w, h) => cover(g, garden, 0, 0, w, h)), 0.75)
  }
  private drawField() {
    this.field.draw((g, w, h) => {
      paper(g, w, h, '#c9a77a', 0); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(14, 22, w - 28, h - 44, 70); g.fill(); g.strokeStyle = '#2c6e49'; g.lineWidth = 9; g.stroke()
      g.beginPath(); g.arc(88, h / 2 - 6, 26, 0, 7); g.lineWidth = 10; g.stroke(); g.beginPath(); g.moveTo(107, h / 2 + 14); g.lineTo(128, h / 2 + 36); g.stroke()
      const s = 'everything'.slice(0, this.typed); text(g, s || 'Search', 150, h / 2 + 24, 88, { weight: 750, max: w - 190, color: s ? '#1b1814' : '#6f695e' })
    })
  }
  private search() {
    if (this.found) return
    this.found = 1
    for (let i = 1; i <= 10; i++) after(i * 0.05, () => { this.typed = i; this.drawField(); sound.hit('key', this.box.x, 0.5) })
    after(0.72, () => {
      fact('search'); once('search', { wait: 6, urgent: true })
      for (let i = 0; i < 6; i++) after(i * 0.07, () => { this.pull[i] = 1; sound.hit(i % 2 ? 'drawer' : 'drawer2', this.chest.x, 1, 0.9 + i * 0.05) })
      const at = [[-1.6, 2.3], [0, 2.3], [1.6, 2.3], [-1.6, 1.2], [0, 1.2], [1.6, 1.2]]
      this.loot.forEach((t, i) => after(0.12 + i * 0.06, () => { const [x, y] = at[i % 6]; t.drop(this.chest.x + x, y + 0.9, -1.9, rnd(-4, 4), rnd(8, 13), rnd(3.5, 7)); t.broken = false }))
      view.shake = 0.08
    })
  }
  private drawFrame(f: { p: Print; on: boolean; img?: HTMLImageElement }) {
    f.p.draw((g, w, h) => {
      if (f.on && f.img) { cover(g, f.img, 0, 0, w, h); return }
      g.fillStyle = '#d6d2ca'; g.fillRect(0, 0, w, h); g.strokeStyle = '#aaa59b'; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, h / 2, 40, 0.4, 5.2); g.stroke()
    })
  }
  private swap() {
    this.group ^= 1; sound.hit('whoosh', this.x0 + 22); fact('ab'); once('ab', { wait: 5 }); babies.big = this.group ? 1.9 : 1; babies.burst(3, this.x0 + 22.4, 1.4, 0, 10); sound.hit(this.group ? 'inflate' : 'pop', duck.x, 0.9)
    for (const t of this.pop) t.group.scale.setScalar((t.opts.scale ?? 1) * (this.group ? 1.35 : 1))
    burst(this.x0 + 22.4, 2, 0, 50, 9, this.group ? ['#ff6a3d', '#ffd257', '#fff'] : ['#9be38a', '#fff', '#dfe6cf'], 1, 0.15); view.punch = 0.04
    const m = this.shell.mats.get('wall')!, mean = (tiles as unknown as Record<string, number[]>).quatrefoil_jacquard_fabric, c = new THREE.Color(this.group ? '#ff6a3d' : '#dfe6cf')
    c.setRGB(c.r / mean[0], c.g / mean[1], c.b / mean[2], THREE.LinearSRGBColorSpace)
    const from = m.color.clone(); tween(0.35, (k) => m.color.lerpColors(from, c, k))
  }
  tick(h: number) {
    // LCP: the picture has to be there before the duck is
    for (const f of this.frames) if (!f.on && f.img && Math.abs(this.dx - f.x) < 2.6) {
      f.on = true; f.flash = 1; this.drawFrame(f); sound.hit('shutter', this.x0 + f.x, 0.7)
      if (this.frames.every((q) => q.on)) { fact('lcp'); after(1.4, () => once('lcp', { wait: 4 })) }
    }
    if (!this.rain && !this.rained && this.near(18.6, 1.2)) { this.rain = this.isles.length; this.rained = true; fact('feed'); after(1.6, () => once('feed', { wait: 7 })) }
    if (this.rain > 0 && (this.rainT -= h) < 0) {
      const i = this.isles.length - this.rain--, t = this.isles[i]; this.rainT = i < 2 ? 0.55 : 0.2
      t.drop(this.x0 + (i === 0 ? clamp(this.dx + 2.4, 17, 25) : rnd(17.2, 26.4)), 11, i === 0 ? 0 : rnd(-2.6, 1.3), 0, -9, 0); t.broken = true
      after(0.62, () => { puff(t.x, 0.15, t.pos.z + 0.5, 5, 0.4, '#e8e0d2', 2.4, 0.25); view.shake = Math.max(view.shake, 0.05) })
    }
  }
  private rained = false
  frame(dt: number) {
    this.dip = Math.max(0, this.dip - dt * 3.2); this.sofa.group.scale.y = 1 - Math.sin(this.dip * Math.PI) * 0.16
    const p = this.chest.parts
    for (let i = 0; i < 6; i++) { const d = p['d' + (i + 1)]; if (d) { const z = (d.userData.z ??= d.position.z); d.position.z += (z + this.pull[i] * (i > 2 ? 1.25 : 0.95) - d.position.z) * ease(15, dt) } }
  }
  tidy() { babies.big = 1; this.found = this.typed = this.bounces = this.rain = 0; this.rained = false; this.pull.fill(0); this.drawField(); for (const f of this.frames) { f.on = false; this.drawFrame(f) } }
}
