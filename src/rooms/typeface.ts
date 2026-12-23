// 2023 to 2025. Everything here gets smaller, faster or stamped.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once, tween } from '../game'
import { RAPIER, type Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, paper, print, text, wrap, type Print } from '../prints'
import { meshes, plain, view } from '../gfx'
import { burst, puff } from '../fx'
import { clamp, ease, lerp, rad, rnd, smooth } from '../util'

const CX = 14.6, JAW = -1.38, FULL = 2.3, SMALL = 0.35
export class Typeface extends Room {
  models = ['w_typeface', 'cursor', 'keycap', 'clock', 'plug', 'socket', 'clamp', 'bundle', 'stamp', 'trophy', 'rosette', 'megaphone', 'box', 'crate', 'biro']
  noises = ['ratchet', 'crunch', 'ticks', 'tick', 'bell', 'zap', 'spark', 'hum', 'stamp', 'squeak', 'cheer', 'horn', 'cardboard', 'creak', 'clap']
  label: [string, string] = ['TYPEFACE', 'Senior Software Engineer · 2023 to 2025']
  music = 'office'
  lines = ['tf', 'crush1', 'crush', 'webpack', 'build', 'stamp', 'stamped', 'plug', 'hack']
  spots: [number, number, string][] = [[2.6, 2, 'tf'], [17.4, 1.6, 'stamp']]
  private key!: Thing; private keyT = 0
  private clock!: Thing; private spin = 0; private built = false
  private plug!: Thing; private socket!: Thing; private on = false
  private rig!: Thing; private bundle!: Thing; private tag!: Print; private turn = 0; private shown = -1; private click = 0
  private stamp!: Thing; private stampAt = 0; private inks: THREE.Mesh[] = []; private stamped = 0
  private lamp = 0.8

  build() {
    this.word('w_typeface', 6.5, 0, -3.5, 0.78, { label: 'Letter, type metal', price: 65, mass: 1.4 })
    this.put('cursor', { at: [1.75, 0, -1.5], turn: 12, mass: 1.5, price: 45, label: 'Cursor', sound: 'metal' })

    // ENTER: an hour goes by
    this.key = this.put('keycap', { at: [5.2, 0, 0], mass: 5, kind: 'fixed', sound: 'plastic', shape: { boxes: [[0, 0.5, 0, 0.78, 0.5, 0.7]] } }); this.key.solid = true
    this.face(this.key, 'print', print(256, 256, (g, w, h) => { g.fillStyle = '#c4201f'; g.fillRect(0, 0, w, h); text(g, 'build', 34, 104, 82, { color: '#fff', weight: 600 }); text(g, '↵', 134, 226, 110, { color: '#fff', weight: 600 }) }))
    this.key.onLand = () => this.make(); this.key.onStand = () => { if (!this.keyT) this.make() }; this.key.onPoke = () => { this.make(); return true }
    this.clock = this.put('clock', { at: [7.0, 3.25, -4.18], mass: 3, price: 60, label: 'Clock', sound: 'glass', blob: false }); this.clock.pin(); this.clock.keep = true
    this.clock.onQuack = (f) => { if (f > 9) this.clock.loose(0, 1, 5); return f > 9 }

    // the plug goes where it is pushed
    this.plug = this.put('plug', { at: [8.2, 0, 0], mass: 1.2, price: 0, label: 'Plug', sound: 'none', slip: 0.35 }); this.plug.solid = true
    this.plug.body!.setEnabledRotations(false, false, false, false); this.plug.body!.setEnabledTranslations(true, true, false, false)
    this.socket = this.put('socket', { at: [11.3, 0, 0], kind: 'fixed', sound: 'metal' }); this.socket.solid = true

    // the vice: walking past it turns the screw
    this.rig = this.put('clamp', { at: [CX, 0, -2.15], mass: 14, price: 0, label: 'Clamp', sound: 'heavy', shape: { boxes: [[0, 0.5, 0, 2.1, 0.5, 0.6], [-1.9, 1.8, 0, 0.26, 1.6, 0.6], [1.6, 1.9, 0, 0.5, 1.5, 0.6]] } }); this.rig.pin(); this.rig.solid = true
    this.bundle = this.put('bundle', { at: [CX + JAW + FULL / 2, 0.98, -2.15], kind: 'none', blob: false }); this.tag = print(512, 512); this.drawTag(1)
    this.face(this.bundle, 'print', this.tag)

    this.stamp = this.put('stamp', { at: [20.0, 0, -1.7], kind: 'moved', mass: 3, price: 0, sound: 'wood', label: 'Stamp', shape: 'hull' }); this.stamp.solid = true
    this.face(this.stamp, 'print', shipped())
    for (let i = 0; i < 4; i++) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.8), plain(this.id, { map: shipped(true).tex, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -3, depthWrite: false }))
      m.rotation.x = -Math.PI / 2; m.visible = false; m.renderOrder = 2; this.extra.add(m); this.inks.push(m)
    }

    // the podium, two steps up
    const cup = this.put('trophy', { at: [25.2, 2, -0.95], mass: 3, price: 0, label: 'Hackathon cup', sound: 'metal', shape: 'hull' })
    this.face(cup, 'print', print(420, 150, (g, w, h) => { g.fillStyle = '#c9a45a'; g.fillRect(0, 0, w, h); text(g, '1st · HACKATHON', w / 2, 66, 44, { align: 'center', max: 380 }); text(g, '2024', w / 2, 126, 50, { align: 'center' }) }))
    this.put('rosette', { at: [23.0, 1, -1.2], mass: 0.2, price: 8, label: 'Rosette', sound: 'paper' })
    this.put('megaphone', { at: [22.4, 0, 1.75], turn: 30, mass: 1.2, price: 70, label: 'Megaphone', sound: 'plastic', shape: 'hull' })
    this.put('box', { at: [18.6, 0, -3.7], turn: 10, scale: 0.9, mass: 1, price: 4, label: 'Box of removed JavaScript', sound: 'cardboard' })
    this.put('box', { at: [18.4, 1.53, -3.7], turn: -14, scale: 0.7, mass: 0.6, price: 4, label: 'Box of removed JavaScript', sound: 'cardboard', blob: false })

    this.card('poster', print(640, 800, (g, w, h) => {
      paper(g, w, h, '#f3ead8', 0.4); g.fillStyle = '#e0232f'; g.fillRect(0, 0, w, 250)
      text(g, 'Aa', 44, 196, 210, { color: '#fff' }); text(g, 'Fast.', 44, 372, 128, {}); text(g, 'Faster.', 44, 498, 128, { max: 560 })
      g.font = `400 40px ${F.type}`; g.fillStyle = '#2b2620'; wrap(g, 'Where did all the JavaScript go? Do not ask.', 48, 596, 540, 52)
    }))
  }
  private drawTag(k: number) {
    const n = Math.round(k * 100)
    if (n === this.shown) return
    this.shown = n
    this.tag.draw((g, w, h) => { paper(g, w, h, '#f3ead8', 0.4); text(g, 'bundle.js', w / 2, 150, 92, { font: F.type, align: 'center', max: w - 60 }); text(g, `${n}%`, w / 2, 350, 190, { align: 'center', color: '#c4161c' }); text(g, 'FRAGILE (it was)', w / 2, 452, 40, { font: F.type, weight: 400, align: 'center' }) })
  }
  private make() {
    if (this.keyT > 0) return
    this.keyT = 2.6; sound.hit('key', this.key.x, 1.3, 0.7); sound.hit('ticks', this.clock.x)
    tween(2, (k) => { this.spin = smooth(k) }, () => {
      sound.hit('bell', this.clock.x); this.spin = 0; this.hours++
      if (!this.built) { this.built = true; fact('build') }
      once('build', { wait: 6 })
    })
  }
  private hours = 0

  tick(h: number) {
    this.keyT = Math.max(0, this.keyT - h)
    // plug meets socket
    if (!this.on && this.plug.x > this.x0 + 9.55 && Math.abs(this.plug.pos.y) < 0.3) {
      this.on = true; this.plug.place(this.x0 + 9.9, 0, 0); this.plug.pin()
      sound.hit('zap', this.socket.x); sound.hit('clunk', this.socket.x); burst(this.x0 + 10.7, 0.9, 0.3, 40, 7, ['#fff3c0', '#ffd257', '#9fd0ff'], 0.7, 0.12)
      fact('canva'); once('plug', { wait: 6 })
    }
    // the screw follows the duck, one way
    if (this.near(CX, 3.4)) this.want = Math.max(this.want, clamp((this.dx - 12.2) / 3.6))
    if (this.want > this.turn) {
      this.turn = Math.min(this.want, this.turn + h * 0.8)
      if (Math.floor(this.turn * 13) !== this.click) { this.click = Math.floor(this.turn * 13); sound.hit('ratchet', this.rig.x, 0.7, 0.9 + this.turn * 0.3); if (this.click % 3 === 0) sound.hit('creak', this.rig.x, 0.5) }
      if (this.turn > 0.42) once('crush1', { wait: 1.5 })
      if (this.turn >= 1) { sound.hit('crunch', this.rig.x, 1.2); sound.hit('cardboard', this.rig.x); puff(this.x0 + CX, 3.2, -1.6, 12, 0.6, '#d9c6a4', 3); fact('js'); once('crush', { wait: 6, done: () => after(0.6, () => once('webpack', { wait: 5 })) }) }
    }
    this.stamps(h)
    if (this.near(25.2, 1.2) && duck.y > 1.8 && !this.cheered) { this.cheered = true; fact('hackathon'); sound.hit('cheer', duck.x); burst(this.x0 + 25.2, 5, -0.5, 60, 7, ['#ffd257', '#ff5d73', '#fff'], 1.4, 0.13); once('hack', { wait: 6 }) }
  }
  private cheered = false; private want = 0

  // twice the releases: once beside the duck, once on it, and then it goes home
  private from = new THREE.Vector3(); private to = new THREE.Vector3()
  private stamps(h: number) {
    const s = this.stamp, HOP = 0.62
    if (this.stamped === 0) { if (this.near(19.6, 1.1)) { this.stamped = 1; this.stampAt = 0; this.from.set(20, 0, -1.7); this.to.set(clamp(this.dx + duck.face * 1.4, 17.4, 20.2), 0, -1.5); sound.hit('squeak', s.x) } return }
    if (this.stamped > 3) return
    this.stampAt += h
    const k = clamp(this.stampAt / HOP), n = this.stamped
    if (n === 2 && k < 0.72) this.to.set(clamp(this.dx, 16.6, 20.6), 0.02, 0)      // it aims
    const e = k * k * (3 - 2 * k), y = Math.sin(Math.pow(k, 0.8) * Math.PI) * (n === 2 ? 4.2 : 2.6)
    s.move(this.x0 + lerp(this.from.x, this.to.x, e), Math.max(this.to.y * k, y), lerp(this.from.z, this.to.z, e), Q.setFromEuler(E.set(rad(-14) * Math.sin(k * Math.PI), 0, rad(16) * Math.sin(k * 3.1))))
    if (k < 1) return
    if (this.stampAt < HOP + 0.34) { if (!this.hit) this.thud(n) ; return }
    this.hit = false; this.stampAt = 0; this.stamped++; this.from.copy(this.to)
    if (n === 1) this.to.set(this.dx, 0, 0); else this.to.set(20, 0, -1.7)
  }
  private hit = false
  private thud(n: number) {
    this.hit = true; sound.hit('stamp', this.stamp.x, 1.3); view.shake = Math.max(view.shake, n === 2 ? 0.16 : 0.08); puff(this.stamp.x, 0.1, this.stamp.pos.z + 0.4, 7, 0.4, '#d8cdbb', 2.6, 0.25)
    const m = this.inks[n - 1]; if (m) { m.visible = true; m.position.set(this.stamp.x, 0.014, this.stamp.pos.z); m.rotation.z = rnd(-0.12, 0.12) }
    if (n === 2) {
      fact('releases')
      if (Math.abs(duck.x - this.stamp.x) < 0.95 && duck.y < 1.6) { duck.stamp(); sound.hit('squeal', duck.x, 0.8); sound.hush(); after(1.5, () => once('stamped', { wait: 4 })) }
    }
  }

  frame(dt: number, t: number) {
    // the key, the clock
    this.key.group.scale.y = 1 - Math.max(0, Math.sin(clamp((2.6 - this.keyT) * 5, 0, 1) * Math.PI)) * 0.2
    const p = this.clock.parts, hour = this.hours + this.spin
    if (p.minute) { p.minute.rotation.z = -hour * Math.PI * 2; p.hour.rotation.z = -hour * Math.PI / 6; p.second.rotation.z = -Math.floor(t) * Math.PI / 30 }
    // the screw and what is left of the bundle
    const k = this.turn, w = lerp(FULL, FULL * SMALL, k), r = this.rig.parts
    if (r.screw) { const x0 = (r.screw.userData.x ??= r.screw.position.x); r.screw.position.x += (x0 - (1 - SMALL) * FULL * k - r.screw.position.x) * ease(16, dt); if (r.handle) r.handle.rotation.x = k * 26 }
    this.bundle.group.position.x = this.x0 + CX + JAW + w / 2
    for (const m of morphs(this.bundle.group)) m.morphTargetInfluences![0] += (k - m.morphTargetInfluences![0]) * ease(14, dt)
    if (this.shown !== Math.round(w / FULL * 100)) this.drawTag(w / FULL)
    // lights
    this.lamp += ((this.on ? 1.2 : 0.8) - this.lamp) * ease(this.on ? 5 : 3, dt)
    this.dim(this.on && t % 1 < 0.05 && this.lamp < 0.95 ? 0.7 : this.lamp)
    for (const m of meshes(this.socket.group, 'glow')) { const s = m.material as THREE.MeshStandardMaterial; s.emissive.set(this.on ? '#52ff8c' : '#ff3a22'); s.emissiveIntensity = this.on ? 2 : 0.8 + Math.sin(t * 5) * 0.5 }
  }
  tidy() {
    this.turn = this.click = this.hours = this.want = 0; this.on = this.built = this.cheered = this.hit = false; this.stamped = 0; this.keyT = 0
    this.plug.body?.setBodyType(RAPIER.RigidBodyType.Dynamic, false); this.plug.pinned = false; this.stamp.reset()
    for (const m of this.inks) m.visible = false
  }
}
const Q = new THREE.Quaternion(), E = new THREE.Euler()
function morphs(o: THREE.Object3D) { const a: THREE.Mesh[] = []; o.traverse((m) => { if ((m as THREE.Mesh).morphTargetInfluences) a.push(m as THREE.Mesh) }); return a }
function shipped(ink = false) {
  return print(680, 320, (g, w, h) => {
    if (!ink) { g.fillStyle = '#8f1418'; g.fillRect(0, 0, w, h) } else g.clearRect(0, 0, w, h)
    if (!ink) { g.translate(w, 0); g.scale(-1, 1) }
    g.strokeStyle = g.fillStyle = ink ? 'rgba(186,20,24,.86)' : '#d8393c'; g.lineWidth = 18; g.strokeRect(20, 20, w - 40, h - 40); g.font = `800 168px ${F.big}`; g.textAlign = 'center'; g.fillText('SHIPPED', w / 2, 220, w - 100)
    if (ink) { g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(0,0,0,${rnd(0.1, 0.7)})`; g.fillRect(rnd(0, w), rnd(0, h), rnd(1, 6), rnd(1, 4)) } }
  })
}
