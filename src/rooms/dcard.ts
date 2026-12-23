// 2013 to 2015. Night, and nobody at college is asleep: ten times the users, one new friend at midnight, three bells, a post that never ends, a second saved.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { people, type Flock } from '../flock'
import { sound } from '../sound'
import { cover, pic, print, text, type Print } from '../prints'
import { view } from '../gfx'
import { button } from '../gadgets'
import { burst, puff, type Sheets } from '../fx'
import { breathe } from '../warm'
import { coarse, pick, rnd } from '../util'

interface Snap { p: [Thing, number, number, number, THREE.Quaternion][]; x: number; y: number }
const POSTS: [string, string, string][] = [['Is my roommate a duck?', '#2f8fdc', '👀'], ['Free noodles!!!', '#e0332f', '🍜'], ['Who took my bike', '#22a35a', '🚲'], ['I like somebody', '#e0508f', '💌'], ['Exam tomorrow. HELP', '#8a4bff', '😱'], ['It WAS a duck.', '#f6a21c', '🦆']]
export class Dcard extends Room {
  models = ['w_dcard', 'pawn', 'pawnb', 'button', 'mantel', 'bell', 'watch', 'plane']
  noises = ['pop', 'chime', 'deal', 'cards', 'bell', 'ding', 'whoosh', 'whoosh2', 'tick', 'ticks', 'heavy', 'horn', 'tape', 'party', 'cheer']
  label: [string, string] = ['DCARD', 'Founding Engineer · 2013 to 2015']
  title: [string, string] = ['Dcard', '2013 to 2015']
  music = 'waddle'
  lines = ['dcard', 'growth', 'midnight', 'push', 'modal', 'second']
  spots: [number, number, string][] = [[1.6, 1.6, 'dcard']]
  private folk!: Flock; private out = 0; private outT = 0; private users = 300; private sign1!: Print; private shown = 0
  private clock!: Thing; private struck = 0; private cards!: Sheets; private dealing = 0; private dealT = 0
  private bells: { t: Thing; hit: number }[] = []; private rung = false
  private posts: Thing[] = []; private at = 0; private wait = 0; private views = 1; private board!: Print; private falling = false
  private watch!: Thing; private hist: Snap[] = []; private back = -1; private cool = 0; private n = 0

  async build() {
    this.word('w_dcard', 5.2, 0, -3.5, 0.8)
    this.folk = await people(this.id)
    for (let i = 0; i < 3; i++) this.put(i ? 'pawn' : 'pawnb', { at: [3.3 + i * 0.62, 0, -1.5 + (i % 2) * 0.3], mass: 0.4, sound: 'wood', shape: 'cyl' })
    this.sign1 = print(640, 260); this.count(); this.sign(3.4, 1.38, 0.12, this.sign1.tex, { at: [8.9, 2.1, -4.7], mass: 2, kind: 'fixed', sound: 'plastic', blob: false }, 0.8).solid = true
    button(this, 6.6, 0, '#2f8fdc', '× 10', () => { this.out = coarse ? 55 : 120; if (this.users >= 3000) this.users = 300; sound.hit('horn', this.x0 + 6.6, 0.5); once('growth', { wait: 3 }); babies.burst(2, this.x0 + 6.6, 1.4, 0, 10) }, { again: 1.4 })

    await breathe()
    // midnight: everybody is dealt somebody
    this.clock = this.put('mantel', { at: [11.4, 0, -2.5], turn: 4, mass: 7, sound: 'wood', kind: 'fixed' }); this.clock.solid = true; this.clock.onPoke = () => { this.midnight(); return true }
    const boss = await pic('boss')
    this.cards = this.leaves(print(210, 300, (g, w, h) => {
      g.fillStyle = '#fff'; g.beginPath(); g.roundRect(0, 0, w, h, 22); g.fill(); g.fillStyle = '#2f8fdc'; g.fillRect(0, 0, w, 70); text(g, 'NEW FRIEND', w / 2, 47, 32, { color: '#fff', align: 'center', weight: 800, max: w - 16 })
      g.save(); g.beginPath(); g.arc(w / 2, 152, 66, 0, 7); g.clip(); cover(g, boss, w / 2 - 66, 86, 132, 132, 0.5, 0.25); g.restore(); text(g, 'likes bread', w / 2, 262, 36, { align: 'center', weight: 700, max: w - 16 })
    }).tex, 0.8, 1.14, coarse ? 60 : 110)

    await breathe()
    // one notification, three zones
    ;[14.0, 15.3, 16.6].forEach((x) => {
      const t = this.put('bell', { at: [x, 0, 0], kind: 'fixed', scale: 1.15, mass: 2, sound: 'metal', shape: 'cyl' }); t.solid = true
      const b = { t, hit: 0 }; this.bells.push(b)
      const go = () => { if (this.rung) { this.ring(b); return } this.rung = true; for (let k = 0; k < 3; k++) after(k * 0.2, () => this.ring(this.bells[(this.bells.indexOf(b) + k) % 3])); after(0.7, () => { fact('push'); once('push', { wait: 5 }) }) }
      this.bouncy(t, 14, go, 11); t.onStand = () => { if (!b.hit) go() }; t.onPoke = () => { go(); return true }; t.onQuack = (f) => { if (f > 2) go() }
    })

    await breathe()
    // the post viewer: close one and the next is there already
    this.board = print(640, 220); this.sign(3.6, 1.24, 0.12, this.board.tex, { at: [21.5, 4.6, -4.6], mass: 2, kind: 'fixed', sound: 'plastic', blob: false }, 0.85).solid = true; this.seen()
    POSTS.forEach(([s, c, e], i) => {
      const p = print(760, 600, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = c; g.fillRect(0, 0, w, 96); g.strokeStyle = '#fff'; g.lineWidth = 11; g.beginPath(); g.moveTo(w - 80, 30); g.lineTo(w - 42, 68); g.moveTo(w - 42, 30); g.lineTo(w - 80, 68); g.stroke(); text(g, 'Dcard', 36, 68, 54, { color: '#fff', weight: 800 }); g.font = '210px sans-serif'; g.textAlign = 'center'; g.fillText(e, w / 2, 340); text(g, s, w / 2, 478, 78, { align: 'center', max: w - 60, weight: 800 }); g.fillStyle = '#d8d8d8'; g.fillRect(130, 530, w - 260, 14) })
      const t = this.sign(3.5, 2.76, 0.14, p.tex, { at: [20.6, 0, -0.1], turn: -5, mass: 2.4, sound: 'plastic', hidden: i > 0 }, 0.78, '#e9e4da'); t.pin(); t.keep = true; this.posts.push(t)
      t.onTouch = () => { if (t.pinned) this.close(i, 1) }; t.onPoke = () => { if (!t.pinned) return false; this.close(i, 1); return true }; t.onQuack = (f) => { if (t.pinned && f > 2) this.close(i, 1.6); return !t.pinned }
    })
    this.watch = this.put('watch', { at: [24.2, 0.0, 0], mass: 1, kind: 'fixed', sound: 'metal', scale: 1.2, shape: 'cyl' }); this.watch.solid = true
    const w = () => this.rewind(); this.watch.onTouch = w; this.watch.onLand = w; this.watch.onPoke = () => { w(); return true }
    this.put('plane', { at: [8.9, 0, -1.6], turn: 20, mass: 0.12, sound: 'paper', shape: 'hull' }); this.put('plane', { at: [22.9, 0, -3.2], turn: 200, mass: 0.12, sound: 'paper', shape: 'hull' })
    const night = await pic('night')
    this.card('night', print(900, 900, (g, w, h) => cover(g, night, 0, 0, w, h)), 0.8)
  }
  private count() {
    const n = Math.round(this.users / 10) * 10; if (n === this.shown) return; this.shown = n
    this.sign1.draw((g, w, h) => { g.fillStyle = '#0d1a2c'; g.fillRect(0, 0, w, h); text(g, n.toLocaleString('en-US'), w / 2, 162, 170, { align: 'center', color: '#fff', weight: 850, max: w - 40 }); text(g, 'users', w / 2, 232, 62, { align: 'center', color: '#79c8ff', weight: 700 }) })
  }
  private seen() { this.board.draw((g, w, h) => { g.fillStyle = '#0d1a2c'; g.fillRect(0, 0, w, h); text(g, `${this.views}×`, 34, 160, 150, { color: '#ffd257', weight: 850 }); text(g, 'page', w - 34, 96, 72, { align: 'right', color: '#fff', weight: 750 }); text(g, 'views', w - 34, 170, 72, { align: 'right', color: '#fff', weight: 750 }) }) }
  private ring(b: { t: Thing; hit: number }) { b.hit = 1; b.t.jiggle(0.8); sound.hit('ding', b.t.x, 1.1, 1 + this.bells.indexOf(b as never) * 0.19, 0); burst(b.t.x, 1.3, 0.2, 14, 7, ['#ffe9a8', '#fff', '#79c8ff'], 0.5, 0.12); babies.blast(b.t.x, 0, 0, 3.4, 9); this.folk.blast(b.t.x, 0, 0, 3, 6) }
  private midnight() {
    if (this.dealing) return
    this.struck++; sound.hit('chime', this.clock.x, 1.1); this.dealing = coarse ? 60 : 110; this.clock.jiggle(1.2); view.punch = 0.03; after(0.4, () => { once('midnight', { wait: 6 }); babies.burst(4, this.clock.x, 3.2, -1.6, 10); })
  }
  private close(i: number, k: number) {
    const t = this.posts[i]
    if (!t.pinned || this.falling) return
    this.falling = true; sound.hit('whoosh', t.x); t.loose(duck.face * 3 * k, 5 * k, -3 * k, 0.4); t.body!.setAngvel({ x: -3, y: rnd(-2, 2), z: rnd(-2, 2) }, true); this.views = Math.min(64, this.views * 2); this.seen(); burst(t.x, 1.6, 0.2, 16, 7, [POSTS[i][1], '#fff'], 0.6, 0.13)
    if (this.views === 2) { fact('modal'); once('modal', { wait: 4 }) }
    after(0.24, () => {
      this.falling = false; const q = i + 1; if (q >= POSTS.length) { sound.hit('party', t.x); sound.hit('cheer', t.x, 0.7); babies.burst(6, t.x, 1.5, 0, 12); view.punch = 0.05; return }
      const n = this.posts[q]; n.away = false; n.group.visible = true; n.body!.setEnabled(true); n.place(n.home.p.x + q * 0.12, 0, n.home.p.z, n.home.q); n.pin(); n.jiggle(1.2); sound.hit('pop', n.x, 1, 0.9 + q * 0.1); this.at = q; puff(n.x, 0.1, 0.3, 5, 0.4, '#9fb7d6', 2, 0.2)
      if (duck.grounded && Math.abs(duck.x - n.x) < 1.9 && !duck.carried) duck.launch(-3, 9)
    })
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
      this.outT = 0.022; this.out--; this.users = Math.min(3000, this.users + 2700 / (coarse ? 55 : 120)); this.count()
      this.folk.drop(this.x0 + 6.6 + rnd(-0.5, 0.5), rnd(1.5, 2), rnd(-0.6, 0.6), rnd(-7, 7), rnd(9, 17), rnd(-3, 3)); if (this.out % 3 === 0) sound.hit('pop', this.x0 + 6.6, 0.4, rnd(0.8, 1.6))
      if (!this.out) { this.users = 3000; this.count(); fact('growth'); sound.hit('cheer', this.x0 + 7, 0.7); view.punch = 0.03 }
    }
    if (!this.struck && this.near(11.2, 1)) this.midnight()
    if (this.dealing > 0 && (this.dealT -= h) < 0) { this.dealT = 0.03; this.dealing--; this.cards.emit(1, this.clock.x + rnd(-0.4, 0.4), 2.6, -2, rnd(-10, 10), rnd(9, 16), rnd(0, 6), 1.5); if (this.dealing % 4 === 0) sound.hit('deal', this.clock.x, 0.6) }
    if (++this.n % 2 === 0 && this.near(23, 4)) {
      const p: Snap['p'] = []; for (const t of this.things) if (!t.away && t.body?.isDynamic() && !t.pinned) p.push([t, t.b.p.x, t.b.p.y, t.b.p.z, t.b.q.clone()])
      this.hist.push({ p, x: duck.x, y: duck.y }); if (this.hist.length > 31) this.hist.shift()
    }
  }
  frame(dt: number, t: number) {
    for (const b of this.bells) { b.hit = Math.max(0, b.hit - dt * 2.4); const p = b.t.parts; if (p.dome) p.dome.rotation.z = Math.sin(t * 60) * 0.05 * b.hit; if (p.pin) p.pin.position.y = (p.pin.userData.y ??= p.pin.position.y) - 0.09 * Math.max(0, b.hit * 3 - 2) }
    this.watch.group.rotation.z = this.back < 0 ? Math.sin(t * 2) * 0.04 : 0
    if (this.back < 0) return
    // one second, backwards, in half of one
    this.back -= dt * 58; const i = Math.max(0, Math.round(this.back)), s = this.hist[i]
    if (s) { for (const [th, x, y, z, q] of s.p) if (!th.away) { th.place(x, y, z, q); th.body?.setLinvel({ x: 0, y: 0, z: 0 }, false); th.body?.setAngvel({ x: 0, y: 0, z: 0 }, false) } if (!duck.carried) duck.teleport(s.x, s.y) }
    this.watch.group.rotation.y -= dt * 20; view.shake = 0.03
    if (this.back <= 0) { this.back = -1; this.hist = []; this.watch.group.rotation.y = 0; fact('second'); once('second', { wait: 5 }); burst(this.watch.x, 1, 0.3, 30, 8, ['#79c8ff', '#fff', '#ffd257'], 0.8, 0.13); sound.hit('ding', this.watch.x) }
  }
  tidy() { this.out = this.dealing = this.struck = 0; this.rung = this.falling = false; this.back = -1; this.wait = 0; this.views = 1; this.at = 0; this.users = 300; this.count(); this.seen(); void this.wait; void this.at; void pick }
}
