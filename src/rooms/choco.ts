// 2014 to 2015. An app company that sounds like a sweet shop: a wall of ten squares (nine wrapped), a record to ride, and an Express train.
import { Room } from '../stage'
import { after, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { people, type Flock } from '../flock'
import { sound } from '../sound'
import { F, print, text, type Print } from '../prints'
import { view } from '../gfx'
import { burst, puff, smoke } from '../fx'
import { breathe } from '../warm'
import { clamp, coarse, ease, lerp, rnd } from '../util'

const DECK = 11.3, K = 0.62, LOCO = 18.5, STOP = 24.0
export class Choco extends Room {
  models = ['w_choco', 'choc', 'foil', 'turntable', 'headphones', 'boombox', 'loco', 'car', 'pawn', 'oldphone']
  noises = ['foil1', 'snap', 'crunch', 'scratch', 'boing', 'horn', 'rails', 'heavy', 'party', 'cheer', 'smash']
  label: [string, string] = ['CHOCOLABS', 'R&D Intern · 2014 to 2015']
  title: [string, string] = ['CHOCOLABS', '2014 to 2015']
  music = 'caper'
  lines = ['choco', 'coverage', 'imusee', 'listeners', 'express']
  spots: [number, number, string][] = [[1.7, 1.7, 'choco']]
  private tiles: Thing[] = []; private wall = false
  private deck!: Thing; private heard = 1000; private riding = 0; private speed = 1; private angle = 0; private cool = 0
  private folk!: Flock; private pour = 0; private pourT = 0; private beat = 0; private party = 0
  private cars: Thing[] = []; private run = 0; private v = 0; private off = 0; private wait = 0
  private box!: Thing

  async build() {
    this.word('w_choco', 5.6, 0, -3.4, 0.8, { sound: 'cardboard' })
    this.folk = await people(this.id)

    await breathe()
    // ninety percent wrapped
    for (let y = 0; y < 2; y++) for (let x = 0; x < 5; x++) {
      const bare = y === 1 && x === 3
      const t = this.put(bare ? 'choc' : 'foil', { at: [3.7 + x * 1.03, y * 0.83 + 0.4, 0.0], tilt: [90, 0, 0], mass: 0.4, sound: bare ? 'cardboard' : 'none', blob: false })
      t.group.position.z = -t.half.y; t.home.p.z = -t.half.y; t.place(t.home.p.x, t.home.p.y, t.home.p.z, t.home.q); t.body!.sleep(); this.tiles.push(t)
      if (bare) t.onLand = () => this.snap(t); else t.onTouch = () => this.test()
    }

    await breathe()
    // iMusee: get on the record
    this.deck = this.put('turntable', { at: [DECK, 0, -0.35], kind: 'fixed', mass: 8, sound: 'wood', shape: { boxes: [[0, 0.36, 0, 2.2, 0.36, 1.75]] } }); this.deck.solid = true
    this.face(this.deck, 'print', print(300, 300, (g, w, h) => { g.fillStyle = '#ffb3c7'; g.fillRect(0, 0, w, h); text(g, 'iMusee', w / 2, 178, 92, { align: 'center', color: '#4a2414', weight: 850, max: w - 40 }) }))
    this.deck.onPoke = () => { sound.hit('scratch', this.deck.x); this.crowd(8); this.speed = 3; return true }
    this.put('headphones', { at: [14.4, 0, -2.8], turn: -20, mass: 0.7, sound: 'plastic', shape: 'hull' })
    this.box = this.put('boombox', { at: [21.6, 0, -3.2], turn: -8, mass: 4, sound: 'plastic' }); this.box.onPoke = () => { this.thump(1.6); return false }

    await breathe()
    // Express: all aboard
    ;['loco', 'car'].forEach((n, i) => {
      const t = this.put(n, { at: [LOCO - i * 5.44 * K, 0.02, 0], scale: K, kind: 'moved', mass: 9, sound: 'metal' }); t.solid = true; this.cars.push(t)
      const go = () => this.leave(); t.onStand = go; t.onPoke = () => { go(); return true }
    })

    this.menu = print(792, 711); this.card('menu', this.menu); this.chalk()
  }
  private menu!: Print; private wrote = 0
  private chalk() {
    const n = Math.round(this.heard / 500) * 500; if (n === this.wrote) return; this.wrote = n
    this.menu.draw((g, w, h) => {
      g.fillStyle = '#24211f'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${0.005 + (i % 7) * 0.004})`; g.fillRect((i * 173) % w, (i * 97) % h, 60 + ((i * 59) % 240), 20 + ((i * 31) % 70)) }
      text(g, 'We make apps', w / 2, 118, 112, { font: F.serif, italic: true, weight: 400, align: 'center', color: '#ffb3c7', max: w - 80 })
      ;[['Node.js', 'yes'], ['Express', 'yes'], ['MongoDB', 'yes'], ['Chocolate', 'no']].forEach(([a, b], i) => { text(g, a, 70, 224 + i * 80, 64, { color: '#f3ece0', weight: 700 }); text(g, b, w - 70, 224 + i * 80, 62, { font: F.serif, italic: true, weight: 400, color: b === 'no' ? '#ff8f8f' : '#a8f0a0', align: 'right' }) })
      text(g, n.toLocaleString('en-US'), w / 2, 618, 138, { align: 'center', color: '#ffd257', weight: 850 }); text(g, 'iMusee listeners', w / 2, 676, 50, { align: 'center', color: '#ffb3c7', weight: 700 })
    })
  }
  private test() {
    if (this.wall) return
    this.wall = true; sound.hit('foil1', this.x0 + 6); view.punch = 0.03; burst(this.x0 + 6, 1, 0.3, 40, 8, ['#ffe9a8', '#fff', '#d9b777'], 0.9, 0.13)
    this.tiles.forEach((t) => t.kick(rnd(1, 6), rnd(3, 9), rnd(-2, 4), 1.4)); after(0.45, () => { fact('coverage'); once('coverage', { wait: 5 }) })
  }
  private snap(t: Thing) { sound.hit('snap', t.x); burst(t.x, t.pos.y + 0.3, 0.2, 18, 4, ['#5b301a', '#3a1d0f'], 0.6, 0.12, -20); t.hide(); this.test() }
  private crowd(n: number) { this.pour += n; this.party = Math.max(this.party, 6) }
  private thump(k: number) { sound.hit('heavy', this.box.x, 0.5 * k, 1.4); this.folk.each((b, p) => { if (p.y < 1.2) { const v = b.linvel(); b.setLinvel({ x: v.x + rnd(-1, 1), y: rnd(4, 7) * k, z: v.z + rnd(-0.6, 0.6) }, true) } }) }
  private ride() {
    this.riding = 0.001; this.r0 = clamp(duck.x - (this.x0 + DECK), -1.25, 1.25); duck.mode = 'ride'
    sound.hit('scratch', this.deck.x); once('imusee', { wait: 6 }); this.crowd(coarse ? 40 : 90)
    duck.carried = (h) => {
      this.riding += h
      const a = (this.riding * this.speed) * 2.1, r = Math.max(0.55, Math.abs(this.r0)), a0 = this.r0 < 0 ? Math.PI : 0
      duck.x = this.x0 + DECK + Math.cos(a0 + a) * r; duck.z = -0.35 + Math.sin(a0 + a) * r * -1; duck.y = 0.62 + 0.72
      duck.yaw += h * 2.1 * this.speed; duck.vx = 0; this.heard = Math.min(10000, this.heard + h * 2700); this.chalk()
      const out = Math.cos(a0 + a) > 0.86 && this.riding > 3.4
      if (out) {
        duck.carried = null; duck.mode = ''; this.riding = 0; this.cool = 2.5; this.heard = 10000; this.chalk(); fact('listeners'); once('listeners', { wait: 5 }); sound.hit('boing', duck.x); sound.hit('cheer', duck.x, 0.8); this.party = 9; babies.dance = 4
        duck.y += 0.1; duck.body.setTranslation({ x: duck.x, y: duck.y, z: 0 }, true); duck.launch(8.5, 16)
      }
    }
  }
  private r0 = 1
  private leave() {
    if (this.run || duck.carried || duck.mode === 'held') return
    this.run = 0.01; this.v = 0; this.wait = 0; sound.hit('horn', this.cars[0].x, 1.1); once('express', { urgent: true }); fact('express')
    const on = this.cars.reduce((a, c) => (Math.abs(c.x - duck.x) < Math.abs(a.x - duck.x) ? c : a)); if (Math.abs(on.x - duck.x) > 2.4 || !duck.grounded) return
    const d = clamp(duck.x - on.x, -1.2, 1.2); duck.mode = 'ride'; babies.lure = null
    duck.carried = () => { duck.x = on.x + d; duck.y = 1.62 * K + 0.62 + Math.abs(Math.sin(this.off * 3)) * 0.12; duck.face = 1; if (!this.run) { duck.carried = null; duck.mode = '' } }
  }
  private arrive() {
    const x = this.cars[0].x; this.run = 0; this.wait = 5; sound.hit('smash', x, 0.8); sound.hit('heavy', x, 1.2); view.shake = 0.3; view.punch = 0.06; puff(x + 1.6, 0.6, 0.2, 16, 0.7, '#fff', 5, 0.5); burst(x + 1.6, 0.8, 0.2, 50, 10, ['#ffd257', '#fff', '#ff5d73'], 1, 0.15); babies.burst(3, x, 1.6, 0, 12)
    if (duck.mode === 'ride' && duck.carried) { duck.carried = null; duck.mode = ''; duck.teleport(duck.x, duck.y + 0.3); duck.launch(11, 17); sound.bark('whee', duck.x, 1) }
  }
  tick(h: number) {
    this.cool = Math.max(0, this.cool - h)
    if (!this.riding && this.cool <= 0 && duck.grounded && duck.ground === this.deck && this.near(DECK, 1.3) && !duck.carried) this.ride()
    if (this.pour > 0 && (this.pourT -= h) < 0) { this.pourT = 0.03; this.pour--; const s = Math.random() < 0.5 ? -1 : 1; this.folk.drop(this.x0 + DECK + s * rnd(2, 5), rnd(5, 8), rnd(-2.2, 1.5), -s * rnd(0, 3), -2, 0) }
    if (this.party > 0) { this.party -= h; if ((this.beat -= h) < 0) { this.beat = 0.42; this.thump(1) } }
    // the train
    if (this.run) {
      this.run += h; if (this.run > 0.5) { this.v = Math.min(13, this.v + h * 9); this.off += this.v * h }
      const x = this.cars[0].x; if (Math.random() < h * 40) smoke.add(x + 0.95, 1.15, 0, -this.v * 0.3, 2.4, 0, 0.9, 0.35, '#fff', { grow: 1.2, a: 0.6 })
      if (this.v > 3) for (const c of this.folk.all) if (c.on && Math.abs(c.b.x - x - 1.6) < 0.7 && Math.abs(c.b.z) < 1) c.body.setLinvel({ x: rnd(5, 14), y: rnd(6, 13), z: Math.sign(c.b.z || 1) * rnd(2, 6) }, true)
      if (Math.floor(this.off * 1.4) !== Math.floor((this.off - this.v * h) * 1.4)) sound.hit('rails', x, 0.5, 0.8 + this.v * 0.05)
      if (LOCO + this.off >= STOP) { this.off = STOP - LOCO; this.arrive() }
    } else if (this.off > 0) { this.wait -= h; if (this.wait < 0 && !this.near(20, 7)) this.off = Math.max(0, this.off - h * 5) }
    this.cars.forEach((t, i) => t.move(this.x0 + LOCO - i * 5.44 * K + this.off, 0.02 + (this.run > 0.5 ? Math.abs(Math.sin(this.off * 3)) * 0.05 : this.run ? Math.random() * 0.03 : 0), 0))
    if (this.near(15.6, 0.9) && !this.run && !this.off && !this.called) { this.called = true; sound.hit('horn', this.cars[0].x, 0.7) }
  }
  private called = false
  frame(dt: number, t: number) {
    const on = this.riding > 0, p = this.deck.parts
    // the duck is heavy: the tune drops when it lands on the record, then runs away
    this.speed += ((on ? 1 + this.riding * 0.42 : 1) - this.speed) * ease(3, dt)
    this.angle -= dt * 2.1 * this.speed; if (p.platter) p.platter.rotation.y = -this.angle
    if (p.arm) p.arm.rotation.y = 0.42 + Math.sin(t * 2.2) * 0.012 + (on ? Math.sin(t * 21) * 0.03 : 0)
    const rate = on ? (this.riding < 0.5 ? lerp(1, 0.55, this.riding * 2) : lerp(0.55, 1.55, clamp((this.riding - 0.5) / 3))) : 1
    if (on || Math.abs(sound.rate - 1) > 0.01 && this.wasOn) sound.speed(on ? rate : lerp(sound.rate, 1, ease(4, dt)))
    this.wasOn = on || Math.abs(sound.rate - 1) > 0.01 && this.wasOn
    this.box.group.scale.y = 1 + (this.party > 0 && !this.box.broken ? Math.max(0, Math.sin(t * 15)) * 0.09 : 0)
  }
  private wasOn = false
  tidy() { this.wall = this.called = false; this.heard = 1000; this.chalk(); this.pour = this.party = this.run = this.off = this.v = 0; if (this.riding || duck.mode === 'ride') { duck.carried = null; duck.mode = ''; this.riding = 0 } }
}
