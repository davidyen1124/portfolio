// 2014 to 2015. An intern among chocolate: a wall of ten squares, a record to stand on, something pink in the glassware.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, print, text } from '../prints'
import { view } from '../gfx'
import { burst, puddle, puff } from '../fx'
import { clamp, ease, lerp, rnd } from '../util'

const DECK = 13.0
export class Choco extends Room {
  models = ['w_choco', 'choc', 'foil', 'turntable', 'headphones', 'flask', 'beaker', 'boombox', 'cake', 'bulb']
  noises = ['foil1', 'snap', 'crunch', 'scratch', 'bubbles', 'splash', 'glass', 'squeak', 'static', 'boing', 'spill']
  label: [string, string] = ['CHOCOLABS', 'R&D Intern · 2014 to 2015']
  music = 'caper'
  lines = ['choco', 'foil', 'record', 'goo']
  spots: [number, number, string][] = [[1.7, 1.7, 'choco']]
  private tiles: Thing[] = []; private wall = false
  private deck!: Thing; private riding = 0; private rides = 0; private speed = 1; private angle = 0; private cool = 0
  private flask!: Thing; private goo?: THREE.Mesh; private spilt = false
  private box!: Thing; private cake!: Thing; private squash = 0

  build() {
    this.word('w_choco', 5.8, 0, -3.4, 0.8, { label: 'Letter, 70% cocoa', price: 12, sound: 'cardboard' })

    // ninety percent wrapped
    for (let y = 0; y < 2; y++) for (let x = 0; x < 5; x++) {
      const bare = y === 1 && x === 3
      const t = this.put(bare ? 'choc' : 'foil', { at: [5.2 + x * 1.03, y * 0.83 + 0.4, 0.0], tilt: [90, 0, 0], mass: 0.4, price: bare ? 3 : 0, label: 'Chocolate, untested', sound: bare ? 'cardboard' : 'none', blob: false })
      t.group.position.z = -t.half.y; t.home.p.z = -t.half.y; t.place(t.home.p.x, t.home.p.y, t.home.p.z, t.home.q); t.body!.sleep(); this.tiles.push(t)
      if (bare) t.onLand = () => this.snap(t); else t.onTouch = () => { if (!this.wall) { this.wall = true; sound.hit('foil1', t.x); after(0.5, () => { fact('coverage'); once('foil', { wait: 5 }) }) } }
    }

    // stand on the record
    this.deck = this.put('turntable', { at: [DECK, 0, -0.35], kind: 'fixed', mass: 8, sound: 'wood', label: 'Turntable', shape: { boxes: [[0, 0.36, 0, 2.2, 0.36, 1.75]] } }); this.deck.solid = true
    this.face(this.deck, 'print', print(300, 300, (g, w, h) => { g.fillStyle = '#f0a3b6'; g.fillRect(0, 0, w, h); text(g, 'iMusee', w / 2, 118, 62, { align: 'center', color: '#4a2414' }); text(g, '10,000 listeners', w / 2, 214, 30, { font: F.type, align: 'center', color: '#4a2414', max: 230 }) }))
    this.put('headphones', { at: [16.6, 0, -2.4], turn: -20, mass: 0.7, price: 210, label: 'Headphones', sound: 'plastic', shape: 'hull' })

    // the old database
    this.flask = this.put('flask', { at: [18.4, 0, -0.1], mass: 0.7, price: 28, label: 'Flask (old database)', sound: 'glass', shape: 'cyl' })
    this.put('beaker', { at: [19.8, 0, -1.7], mass: 0.4, price: 14, label: 'Beaker', sound: 'glass', shape: 'cyl' }); this.put('beaker', { at: [17.6, 0, -2.0], scale: 0.7, mass: 0.3, price: 14, label: 'Beaker', sound: 'glass', shape: 'cyl' })
    this.goo = puddle(this.id, '#ff5f9c', 6, 0.9); this.extra.add(this.goo)

    this.box = this.put('boombox', { at: [22.2, 0, -2.6], turn: -8, mass: 4, price: 160, label: 'Boombox', sound: 'plastic' })
    this.box.onQuack = () => { sound.hit('static', this.box.x, 0.7) }
    this.cake = this.put('cake', { at: [22.6, 0, 0], kind: 'fixed', mass: 2, price: 34, label: 'Cake', sound: 'soft', shape: 'cyl' }); this.cake.solid = true
    this.cake.onLand = () => { if (this.squash) return; this.squash = 1; sound.hit('splash', this.cake.x); puff(this.cake.x, 0.4, 0.3, 9, 0.3, '#f7d9df', 3, 0.8); burst(this.cake.x, 0.6, 0.4, 14, 4, ['#7a3b22', '#e63950'], 0.5, 0.1, -20) }

    this.card('menu', print(792, 711, (g, w, h) => {
      g.fillStyle = '#24211f'; g.fillRect(0, 0, w, h); for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(255,255,255,${rnd(0.005, 0.03)})`; g.fillRect(rnd(0, w), rnd(0, h), rnd(60, 300), rnd(20, 90)) }
      const c = '#f3ece0'
      text(g, 'Today', w / 2, 120, 116, { font: F.serif, italic: true, weight: 400, align: 'center', color: '#ffb3c7' })
      ;[['Node.js', 'all day'], ['Express', 'fast'], ['MongoDB', 'webscale'], ['Chocolate', 'none, sorry']].forEach(([a, b], i) => { text(g, a, 70, 236 + i * 92, 58, { color: c, weight: 600 }); text(g, b, w - 70, 236 + i * 92, 46, { font: F.serif, italic: true, weight: 400, color: c, align: 'right' }) })
      text(g, 'Tests: 90%. The rest is a surprise.', w / 2, 644, 38, { font: F.serif, italic: true, weight: 400, align: 'center', color: '#ffb3c7', max: w - 100 })
    }))
  }
  private snap(t: Thing) { sound.hit('snap', t.x); burst(t.x, t.pos.y + 0.3, 0.2, 18, 4, ['#5b301a', '#3a1d0f'], 0.6, 0.12, -20); t.hide() }
  private ride() {
    this.riding = 0.001; this.rides++; this.r0 = clamp(duck.x - (this.x0 + DECK), -1.25, 1.25)
    sound.hit('scratch', this.deck.x); once('record', { wait: 6 })
    duck.carried = (h) => {
      this.riding += h
      const a = (this.riding * this.speed) * 2.1, r = Math.max(0.55, Math.abs(this.r0)), a0 = this.r0 < 0 ? Math.PI : 0
      duck.x = this.x0 + DECK + Math.cos(a0 + a) * r; duck.z = -0.35 + Math.sin(a0 + a) * r * -1; duck.y = 0.62 + 0.72
      duck.yaw += h * 2.1 * this.speed; duck.vx = 0
      const out = Math.cos(a0 + a) > 0.86 && this.riding > 3.4
      if (out) { duck.carried = null; this.riding = 0; this.cool = 2.5; fact('listeners'); sound.hit('boing', duck.x); duck.y += 0.1; duck.body.setTranslation({ x: duck.x, y: duck.y, z: 0 }, true); duck.launch(8.5, 14) }
    }
  }
  private r0 = 1
  tick(h: number) {
    this.cool = Math.max(0, this.cool - h)
    if (!this.riding && this.cool <= 0 && duck.grounded && duck.ground === this.deck && this.near(DECK, 1.3) && !duck.carried) this.ride()
    if (!this.spilt && this.flask.broken) {
      this.spilt = true; sound.hit('spill', this.flask.x); sound.hit('bubbles', this.flask.x); this.goo!.visible = true; this.goo!.position.set(this.flask.x + 1.2, 0.012, 0.2); fact('express'); after(0.7, () => once('goo', { wait: 5 }))
    }
    // pink floor: feet slide
    if (this.goo?.visible && Math.abs(duck.x - this.goo.position.x) < 2.4 && duck.grounded && Math.abs(duck.vx) > 2 && Math.random() < h * 2) sound.hit('squeak', duck.x, 0.4)
  }
  frame(dt: number, t: number) {
    const on = this.riding > 0, p = this.deck.parts
    // the duck is heavy: the tune drops when it lands on the record, then runs away
    this.speed += ((on ? 1 + this.riding * 0.42 : 1) - this.speed) * ease(3, dt)
    this.angle -= dt * 2.1 * this.speed; if (p.platter) p.platter.rotation.y = -this.angle
    if (p.arm) p.arm.rotation.y = 0.42 + Math.sin(t * 2.2) * 0.012 + (on ? Math.sin(t * 21) * 0.03 : 0)
    const rate = on ? (this.riding < 0.5 ? lerp(1, 0.55, this.riding * 2) : lerp(0.55, 1.55, clamp((this.riding - 0.5) / 3))) : 1
    if (on || Math.abs(sound.rate - 1) > 0.01) sound.speed(on ? rate : lerp(sound.rate, 1, ease(4, dt)))
    if (this.goo?.visible) { const s = this.goo.scale.x; this.goo.scale.setScalar(s + (1 - s) * ease(1.1, dt)) }
    this.box.group.scale.y = 1 + (sound.heard && !this.box.broken ? Math.max(0, Math.sin(t * 12.5)) * 0.03 : 0)
    if (this.squash) this.cake.group.scale.y += (0.42 - this.cake.group.scale.y) * ease(14, dt)
    void view
  }
  tidy() { this.wall = this.spilt = false; this.squash = 0; this.cake.group.scale.y = 1; if (this.goo) { this.goo.visible = false; this.goo.scale.setScalar(0.01) } if (this.riding) { duck.carried = null; this.riding = 0 } }
}
