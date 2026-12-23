// The end, which is next to the beginning. A phone that rings, three cups, his tools, an envelope, the bill.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, money, once, state, tween } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, paper, print, text, type Print } from '../prints'
import { meshes, plain } from '../gfx'
import { button } from '../gadgets'
import { ui, read } from '../hud'
import { clamp, ease, rad, rnd } from '../util'

const MAIL = 'mailto:davidyen1124@gmail.com?subject=About%20your%20duck'
export class End extends Room {
  models = ['payphone', 'envelope', 'clipboard', 'trophy', 'rosette', 'deskframe', 'toolchest', 'till', 'button', 'succulent', 'biro', 'phone', 'bulb', 'plunger']
  noises = ['ring', 'hangup', 'drawer', 'ching', 'printer', 'clap', 'paper', 'clunk', 'metal', 'whoosh']
  label: [string, string] = ['THE END', 'say hello · davidyen1124@gmail.com']
  music = 'credits'
  lines = ['end', 'ring', 'mom', 'mom-d', 'awards', 'tools', 'mail', 'bill']
  spots: [number, number, string][] = [[8.6, 2.4, 'end'], [13.6, 1.8, 'mail'], [19.4, 2.4, 'awards'], [26.0, 1.8, 'tools']]
  private phone!: Thing; private ringing = 0; private ringT = 0; private answered = false
  private till!: Thing; private slip!: THREE.Mesh; private slipP!: Print; private out = 0; private billed = false
  private chest!: Thing; private letter!: Thing

  build() {
    // for you, always
    this.phone = this.put('payphone', { at: [3.4, 0, -1.9], turn: 8, kind: 'fixed', mass: 12, sound: 'metal', label: 'Payphone' }); this.phone.solid = true
    const pick = () => this.answer(); this.phone.onPoke = () => { pick(); return true }; this.phone.onQuack = (f) => { if (f > 1.5) pick(); return false }

    // write to him
    this.letter = this.put('envelope', { at: [14.0, 0, -1.35], turn: -5, kind: 'fixed', mass: 3, sound: 'paper', label: 'Envelope' }); this.letter.solid = true
    this.face(this.letter, 'print', print(850, 550, (g, w, h) => {
      paper(g, w, h, '#e7cfa2', 0.6); text(g, 'David Yen', 250, 268, 92, { font: F.serif, italic: true, weight: 400 }); text(g, 'davidyen1124@gmail.com', 250, 338, 40, { font: F.type, max: 560 }); text(g, 'Sunnyvale, California', 250, 390, 36, { font: F.type, weight: 400 })
      g.fillStyle = '#f7f1e2'; g.fillRect(w - 170, 34, 128, 152); g.fillStyle = '#f6b22c'; g.fillRect(w - 158, 46, 104, 128); text(g, '1 QUACK', w - 106, 160, 22, { font: F.type, align: 'center' }); g.fillStyle = '#fff3d0'; g.beginPath(); g.ellipse(w - 106, 114, 32, 24, 0, 0, 7); g.arc(w - 88, 84, 17, 0, 7); g.fill()
    }))
    const write = () => { fact('hello'); location.href = MAIL }
    this.letter.onPoke = () => { write(); return true }; this.letter.onQuack = (f) => { if (f > 2) fact('hello'); return false }
    const board = this.put('clipboard', { at: [11.4, 0.98, -3.9], tilt: [72, 0, 0], kind: 'fixed', mass: 1, sound: 'wood', label: 'Résumé', blob: false }); board.solid = true
    board.onPoke = () => { read(true); return true }
    void rad

    // the shelf of honour: nothing on it is priced, on purpose
    ;[[17.1, 'TYPEFACE', 'Hackathon 2024'], [19.1, 'IDEAS SHOW', '1st · 2013'], [21.1, 'MOBILE HERO', '1st · 2012']].forEach(([x, a, b], i) => {
      const t = this.put('trophy', { at: [x as number, 0.8, -2.7], scale: 0.86, turn: [6, 0, -8][i], mass: 3, price: 0, label: 'Cup', sound: 'metal', shape: 'hull' })
      this.face(t, 'print', print(420, 150, (g, w, h) => { g.fillStyle = '#c9a45a'; g.fillRect(0, 0, w, h); text(g, a as string, w / 2, 66, 48, { align: 'center', max: 390 }); text(g, b as string, w / 2, 126, 42, { align: 'center', max: 390 }) }))
    })
    this.card('diploma', print(960, 648, (g, w, h) => {
      paper(g, w, h, '#f6efdc', 0.7); g.strokeStyle = '#a98a4e'; g.lineWidth = 6; g.strokeRect(34, 34, w - 68, h - 68); g.lineWidth = 2; g.strokeRect(46, 46, w - 92, h - 92)
      text(g, 'Tamkang University', w / 2, 158, 74, { font: F.serif, weight: 400, align: 'center' }); text(g, 'David Yen', w / 2, 306, 116, { font: F.serif, italic: true, weight: 400, align: 'center' }); text(g, 'B.S. Computer Science', w / 2, 404, 52, { font: F.serif, weight: 400, align: 'center' }); text(g, '2015', w / 2, 480, 46, { font: F.serif, weight: 400, align: 'center' })
      g.fillStyle = '#b3261e'; g.beginPath(); for (let i = 0; i < 40; i++) { const a = (i / 40) * 6.283, r = i % 2 ? 46 : 54; g.lineTo(w - 150 + Math.cos(a) * r, h - 140 + Math.sin(a) * r) } g.fill(); text(g, 'OK', w - 150, h - 124, 44, { align: 'center', color: '#f6efdc' })
    }))
    this.card('thanks', print(1120, 718, (g, w, h) => {
      paper(g, w, h, '#fbf5e6', 0.5); text(g, 'That was David.', 70, 180, 128, { max: w - 140 })
      g.font = `400 54px ${F.type}`; g.fillStyle = '#2b2620'; ['Everything you broke', 'can be fixed by him.', '', 'He does this for a living.'].forEach((s, i) => g.fillText(s, 74, 296 + i * 68))
      text(g, 'Write to him  →', 74, 640, 72, { color: '#c4161c' })
    }))

    this.chest = this.put('toolchest', { at: [25.8, 0, -2.6], scale: 0.72, turn: -6, kind: 'fixed', mass: 14, sound: 'metal', label: 'Tools' }); this.chest.solid = true
    const tools = ['TypeScript', 'React', 'Next.js', 'Node.js', 'Python', 'AWS', 'one duck']
    tools.forEach((n, i) => { const p = print(300, 76, (g, w, h) => { paper(g, w, h, i === 6 ? '#ffd257' : '#f7f1e2', 0.3); text(g, n, w / 2, 54, 50, { font: F.type, align: 'center', max: w - 20 }) }); const t = this.sign(1.35, 0.34, 0.05, p.tex, { at: [23.4 + (i % 4) * 1.42 + (i > 3 ? 0.7 : 0), 0.0, 0.95 + (i > 3 ? 0.62 : 0)], tilt: [-68, rnd(-9, 9), 0], mass: 0.15, price: 0, label: 'Tool label', sound: 'tiny', blob: false }, 0, '#d8ccb0'); t.body?.sleep() })

    // the bill
    this.till = this.put('till', { at: [30.2, 0, -2.7], turn: -8, kind: 'fixed', mass: 14, sound: 'metal', label: 'Till', shape: { boxes: [[0, 1.9, -0.3, 1.8, 1.9, 1.3]] } }); this.till.solid = true
    this.slipP = print(420, 900); const g = new THREE.PlaneGeometry(1.5, 3.2, 1, 24), uv = g.getAttribute('uv'), pos = g.getAttribute('position')
    for (let i = 0; i < uv.count; i++) { uv.setY(i, 1 - uv.getY(i)); const y = pos.getY(i) / 3.2; pos.setZ(i, Math.pow(Math.max(0, y + 0.1), 2) * 0.9) }
    g.translate(0, 1.6, 0); g.computeVertexNormals()
    this.slip = new THREE.Mesh(g, plain(this.id, { map: this.slipP.tex, side: THREE.DoubleSide, roughness: 0.85 })); this.slip.position.set(this.x0 + 29.6, 3.4, -1.6); this.slip.rotation.y = rad(-8); this.slip.castShadow = true; this.slip.visible = false; this.extra.add(this.slip)
    this.till.onPoke = () => { this.bill(); return true }; this.till.onQuack = (f) => { if (f > 2) this.bill(); return false }
    button(this, 31.4, 0, '#f0c419', 'TIDY UP', () => { sound.hit('whoosh', duck.x); after(0.3, () => ui.tidy()) })
    this.put('succulent', { at: [22.9, 0, -3.8], mass: 1.6, price: 18, label: 'Plant (forgiving)', sound: 'ceramic', shape: 'hull' })
    this.put('biro', { at: [12.0, 0, 1.2], turn: 24, mass: 0.06, price: 1, label: 'Biro', sound: 'tiny', blob: false })
  }
  private answer() {
    if (this.answered || !this.ringing) { if (!this.ringing) { this.ringing = 1; this.answered = false } if (this.answered) return }
    this.answered = true; this.ringing = 0; sound.hit('clunk', this.phone.x)
    once('mom', { urgent: true, done: () => { sound.hit('hangup', this.phone.x); after(0.8, () => once('mom-d', { wait: 5 })) } })
  }
  private bill() {
    if (this.out > 0) return
    this.slipP.draw((g, w, h) => {
      g.fillStyle = '#fffdf6'; g.fillRect(0, 0, w, h); text(g, 'DAMAGES', w / 2, 66, 58, { font: F.type, align: 'center' }); text(g, 'Career of David Yen', w / 2, 104, 26, { font: F.type, weight: 400, align: 'center' })
      const list = [...state.bill].sort((a, b) => b[1].n * b[1].price - a[1].n * a[1].price); let y = 168
      for (const [name, { n, price }] of list.slice(0, 12)) { text(g, `${n > 1 ? n + '× ' : ''}${name}`, 22, y, 25, { font: F.type, weight: 400, max: 282 }); text(g, money(n * price), w - 22, y, 25, { font: F.type, align: 'right' }); y += 44 }
      if (list.length > 12) { text(g, `and ${list.length - 12} more`, 22, y, 25, { font: F.type, weight: 400 }); y += 44 }
      if (!list.length) { text(g, 'nothing. Suspicious.', w / 2, y + 30, 30, { font: F.type, align: 'center' }); y += 80 }
      g.fillStyle = '#1b1814'; g.fillRect(22, y - 12, w - 44, 3); text(g, 'TOTAL', 22, y + 42, 44, { font: F.type }); text(g, money(state.total), w - 22, y + 42, 44, { font: F.type, align: 'right', color: '#c4161c' })
      text(g, 'Fixing it: free,', w / 2, y + 118, 32, { font: F.type, align: 'center' }); text(g, 'if you hire him', w / 2, y + 156, 32, { font: F.type, align: 'center' })
    })
    this.out = 0.001; this.slip.visible = true; sound.hit('ching', this.till.x); sound.hit('printer', this.till.x)
    const d = this.till.parts.drawer; if (d) { const z = (d.userData.z ??= d.position.z); tween(0.3, (k) => (d.position.z = z + 0.9 * k)); after(5, () => tween(0.4, (k) => (d.position.z = z + 0.9 * (1 - k)))) }
    if (!this.billed) { this.billed = true; after(0.8, () => once('bill', { wait: 8 })) }
  }
  enter() { if (!this.answered) { this.ringing = 1; this.ringT = 0.4 } }
  private heard = false
  tick(h: number) {
    if (this.ringing && (this.ringT -= h) < 0) { this.ringT = 3; if (this.near(5, 14)) sound.hit('ring', this.phone.x, 0.8) }
    if (this.ringing && this.near(4.6, 2.6) && !this.heard) { this.heard = true; once('ring', { wait: 2, done: () => this.answer() }) }
    if (this.near(19.4, 2.4)) fact('school'); if (this.near(26, 2)) fact('tools'); if (this.near(14.0, 1.4)) fact('hello')
    if (!this.billed && this.near(29, 1.4)) this.bill()
  }
  frame(dt: number, t: number) {
    this.phone.group.rotation.z = this.ringing && this.ringT > 1.7 ? Math.sin(t * 70) * 0.008 : 0
    if (this.out) { this.out = Math.min(1, this.out + dt * 0.4); const k = Math.floor(this.out * 30) / 30; this.slip.scale.y += (clamp(k, 0.02) - this.slip.scale.y) * ease(20, dt) }
    void meshes
  }
  tidy() { this.out = 0; this.slip.visible = false; this.billed = this.answered = this.heard = false }
}
