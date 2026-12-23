// 2013 to 2015. Night. Three hundred users, a clock, three bells, a pop-up, and a watch that takes a second off.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once, state } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, cover, paper, pic, print, text, type Print } from '../prints'
import { view } from '../gfx'
import { button } from '../gadgets'
import { burst, puff, type Sheets } from '../fx'
import { ease, rnd } from '../util'

interface Snap { p: [Thing, number, number, number, THREE.Quaternion][]; x: number; y: number }
export class Dcard extends Room {
  models = ['w_dcard', 'pawn', 'pawnb', 'button', 'mantel', 'bell', 'watch', 'plane', 'notebook']
  noises = ['pop', 'chime', 'deal', 'cards', 'bell', 'ding', 'whoosh', 'whoosh2', 'tick', 'ticks', 'heavy', 'horn', 'tape', 'crickets']
  label: [string, string] = ['DCARD', 'Founding Engineer · 2013 to 2015']
  music = 'waddle'
  lines = ['dcard', 'pawns', 'midnight', 'bells', 'modal', 'watch']
  spots: [number, number, string][] = [[1.6, 1.6, 'dcard'], [4.6, 1.6, 'pawns']]
  private crowd: Thing[] = []; private out = 0; private outT = 0
  private clock!: Thing; private struck = false; private cards!: Sheets; private dealing = 0; private dealT = 0
  private bells: { t: Thing; hit: number }[] = []; private rung = false
  private pops: Thing[] = []; private popP: Print[] = []; private wait = 0; private shut = 0; private views = 1
  private watch!: Thing; private hist: Snap[] = []; private back = -1; private cool = 0; private n = 0

  async build() {
    this.word('w_dcard', 5.2, 0, -3.5, 0.8, { label: 'Letter', price: 70 })
    for (let i = 0; i < 3; i++) this.put('pawn', { at: [3.5 + i * 0.62, 0, -1.5 + (i % 2) * 0.3], mass: 0.4, price: 3, label: 'User', sound: 'wood', shape: 'cyl' })
    for (let i = 0; i < 27; i++) this.crowd.push(this.put(i % 3 ? 'pawn' : 'pawnb', { at: [5, 0, 0], hidden: true, mass: 0.35, price: 3, label: 'User', sound: 'wood', shape: 'cyl', blob: false }))
    button(this, 6.6, 0, '#2f8fdc', '× 10', () => { if (this.out) return; this.out = 27; fact('growth'); sound.hit('horn', this.x0 + 6.6, 0.5) })

    this.clock = this.put('mantel', { at: [11.6, 0, -2.5], turn: 4, mass: 7, price: 480, label: 'Mantel clock', sound: 'wood' })
    const face = print(210, 300, (g, w, h) => {
      g.fillStyle = '#fff'; g.beginPath(); g.roundRect(0, 0, w, h, 22); g.fill(); g.fillStyle = '#2f8fdc'; g.fillRect(0, 0, w, 74); text(g, 'Today’s card', w / 2, 48, 28, { color: '#fff', align: 'center', weight: 600 })
      g.fillStyle = '#ffd9b8'; g.beginPath(); g.arc(w / 2, 142, 44, 0, 7); g.fill(); g.fillStyle = '#1b1814'; for (const x of [-16, 16]) { g.beginPath(); g.arc(w / 2 + x, 138, 5, 0, 7); g.fill() } g.lineWidth = 5; g.beginPath(); g.arc(w / 2, 146, 18, 0.4, 2.7); g.stroke()
      text(g, 'Somebody', w / 2, 226, 34, { align: 'center' }); text(g, 'likes noodles', w / 2, 262, 24, { font: F.type, weight: 400, align: 'center' })
    })
    this.cards = this.leaves(face.tex, 0.66, 0.94, 80)

    // one notification, three zones
    ;[14.0, 15.25, 16.5].forEach((x, i) => {
      const t = this.put('bell', { at: [x, 0, 0], kind: 'fixed', mass: 2, sound: 'metal', label: 'Bell', shape: 'cyl' }); t.solid = true
      const b = { t, hit: 0 }; this.bells.push(b)
      const go = () => {
        if (this.rung) { this.ring(b); return }
        this.rung = true; for (let k = 0; k < 3; k++) after(k * 0.24, () => this.ring(this.bells[(i + k) % 3])); after(0.8, () => { fact('push'); once('bells', { wait: 5 }) })
      }
      t.onLand = go; t.onStand = () => { if (!b.hit) go() }; t.onPoke = () => { go(); return true }; t.onQuack = (f) => { if (f > 2) go() }
    })

    // the pop-up. There are two of them, that is the point
    for (let i = 0; i < 2; i++) {
      const p = print(840, 640); this.popP.push(p)
      const t = this.sign(4.2, 3.2, 0.16, p.tex, { at: [20.1 + i * 0.35, 0, -0.05 - i * 0.55], turn: -8, mass: 4, price: 99, label: 'Pop-up', sound: 'plastic', hidden: i > 0 }, 0.72, '#e9e4da'); t.solid = false
      t.pin(); t.keep = true; this.pops.push(t); this.drawPop(i)
      t.onTouch = () => { if (!t.pinned) return; this.wait += 1 / 60; once('modal', { wait: 3 }); if (this.wait > 1.5) this.close(i) }
      t.onPoke = () => { if (!t.pinned) return false; this.close(i); return true }
      t.onQuack = (f) => { if (t.pinned && f > 2) this.close(i); return false }
    }
    this.watch = this.put('watch', { at: [23.9, 0.0, 0], mass: 1, kind: 'fixed', sound: 'metal', label: 'Watch', shape: 'cyl' }); this.watch.solid = true
    const w = () => this.rewind(); this.watch.onTouch = w; this.watch.onLand = w; this.watch.onPoke = () => { w(); return true }
    this.put('plane', { at: [8.9, 0, -1.6], turn: 20, mass: 0.12, price: 0, label: 'Paper plane', sound: 'paper', shape: 'hull' }); this.put('plane', { at: [22.4, 0, -3.2], turn: 200, mass: 0.12, price: 0, label: 'Paper plane', sound: 'paper', shape: 'hull' })
    const night = await pic('night')
    this.card('night', print(900, 900, (g, w, h) => cover(g, night, 0, 0, w, h)), 0.8)
  }
  private ring(b: { t: Thing; hit: number }) { b.hit = 1; sound.hit('ding', b.t.x, 1.1, 1 + this.bells.indexOf(b as never) * 0.19, 0); burst(b.t.x, 1.1, 0.2, 5, 3, ['#ffe9a8'], 0.35, 0.09) }
  private drawPop(i: number) {
    this.popP[i].draw((g, w, h) => {
      paper(g, w, h, '#fffdf7', 0.1); g.fillStyle = '#2f8fdc'; g.fillRect(0, 0, w, 92); text(g, i ? 'And one more thing' : 'Before you go!', 36, 64, 50, { color: '#fff' })
      g.strokeStyle = '#fff'; g.lineWidth = 9; g.beginPath(); g.moveTo(w - 78, 28); g.lineTo(w - 40, 66); g.moveTo(w - 40, 28); g.lineTo(w - 78, 66); g.stroke()
      text(g, i ? 'This one, too.' : 'You were not going.', w / 2, 242, 74, { align: 'center', max: w - 80 }); text(g, `Page views: ${this.views * (i + 1)}`, w / 2, 336, 46, { font: F.type, align: 'center' })
      g.fillStyle = '#f6b22c'; g.beginPath(); g.roundRect(w / 2 - 200, 402, 400, 118, 16); g.fill(); text(g, 'Quack to close', w / 2, 476, 46, { align: 'center' })
    })
  }
  private close(i: number) {
    const t = this.pops[i]
    if (!t.pinned) return
    this.wait = 0; sound.hit('whoosh', t.x); fact('modal'); t.loose(rnd(-0.5, 0.5), 2, -3.4, 0.3); t.body!.setAngvel({ x: -2.6, y: 0.2, z: 0 }, true)
    after(0.7, () => { sound.hit('heavy', t.x, 0.8); view.shake = 0.07; puff(t.x, 0.1, -2, 8, 0.5, '#9fb7d6', 3, 0.2) })
    if (i === 0) after(0.85, () => { const n = this.pops[1]; n.reset(); n.away = false; n.group.visible = true; n.body!.setEnabled(true); n.place(n.home.p.x, n.home.p.y, n.home.p.z, n.home.q); n.pin(); this.drawPop(1); sound.hit('pop', n.x) })
  }
  /** Everything in the room goes back to where it was a second ago. */
  private rewind() {
    if (this.back >= 0 || this.cool > 0 || this.hist.length < 20) return
    this.back = this.hist.length - 1; this.cool = 6; sound.hit('tape', this.watch.x); sound.hit('tick', this.watch.x)
  }
  tick(h: number) {
    this.cool = Math.max(0, this.cool - h)
    if (this.back >= 0) return
    if (this.out > 0 && (this.outT -= h) < 0) {
      this.outT = 0.05; const i = 27 - this.out--, t = this.crowd[i]
      t.drop(this.x0 + rnd(2.6, 10.6), rnd(3, 7), rnd(-2.6, 1.6), rnd(-1, 1), 0, 0); sound.hit('pop', t.x, 0.4, rnd(0.8, 1.6))
    }
    if (!this.struck && this.near(11.2, 1)) { this.struck = true; sound.hit('chime', this.clock.x, 1.1); this.dealing = 60; after(0.6, () => once('midnight', { wait: 6 })) }
    if (this.dealing > 0 && (this.dealT -= h) < 0) { this.dealT = 0.05; this.dealing--; this.cards.emit(1, this.clock.x + rnd(-0.4, 0.4), 2.1, -2, rnd(-9, 9), rnd(9, 15), rnd(0, 6), 1.5); if (this.dealing % 3 === 0) sound.hit('deal', this.clock.x, 0.6) }
    if (++this.n % 2 === 0 && this.near(23, 4)) {
      const p: Snap['p'] = []; for (const t of this.things) if (!t.away && t.body?.isDynamic() && !t.pinned) p.push([t, t.b.p.x, t.b.p.y, t.b.p.z, t.b.q.clone()])
      this.hist.push({ p, x: duck.x, y: duck.y }); if (this.hist.length > 31) this.hist.shift()
    }
  }
  frame(dt: number, t: number) {
    for (const b of this.bells) { b.hit = Math.max(0, b.hit - dt * 2.4); const p = b.t.parts; if (p.dome) p.dome.rotation.z = Math.sin(t * 60) * 0.05 * b.hit; if (p.pin) p.pin.position.y = (p.pin.userData.y ??= p.pin.position.y) - 0.09 * Math.max(0, b.hit * 3 - 2) }
    if (this.back < 0) return
    // one second, backwards, in half of one
    this.back -= dt * 58; const i = Math.max(0, Math.round(this.back)), s = this.hist[i]
    if (s) { for (const [th, x, y, z, q] of s.p) if (!th.away) { th.place(x, y, z, q); th.body?.setLinvel({ x: 0, y: 0, z: 0 }, false); th.body?.setAngvel({ x: 0, y: 0, z: 0 }, false) } duck.teleport(s.x, s.y) }
    this.watch.group.rotation.y -= dt * 20; view.shake = 0.02
    if (this.back <= 0) { this.back = -1; this.hist = []; this.watch.group.rotation.y = 0; fact('second'); once('watch', { wait: 5 }) }
    void ease; void state
  }
  tidy() { this.out = this.dealing = 0; this.struck = this.rung = false; this.back = -1; this.wait = 0; void this.shut }
}
