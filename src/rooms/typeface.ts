// 2023 to 2025. Ads come out of a machine; the page they are on gets smaller, faster, shared, and stamped.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once, tween } from '../game'
import { RAPIER, type Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { Flock } from '../flock'
import { sound } from '../sound'
import { F, cover, paper, pic, print, text, type Print } from '../prints'
import { meshes, plain, view } from '../gfx'
import { burst, puff, smoke, type Sheets } from '../fx'
import { button, keycap } from '../gadgets'
import { breathe } from '../warm'
import { clamp, coarse, ease, lerp, rad, rnd, smooth } from '../util'

const CX = 14.6, JAW = -1.38, FULL = 2.3, SMALL = 0.35
export class Typeface extends Room {
  models = ['w_typeface', 'cursor', 'keycap', 'clock', 'plug', 'socket', 'clamp', 'bundle', 'stamp', 'trophy', 'rosette', 'megaphone', 'box', 'button']
  noises = ['ratchet', 'crunch', 'ticks', 'tick', 'bell', 'zap', 'spark', 'hum', 'stamp', 'squeak', 'cheer', 'horn', 'cardboard', 'creak', 'clap', 'printer', 'pages', 'rocket', 'pop', 'splash', 'party']
  label: [string, string] = ['TYPEFACE', 'Senior Software Engineer · 2023 to 2025']
  title: [string, string] = ['Typeface', '2023 to 2025']
  music = 'office'
  lines = ['typeface', 'ads', 'squish', 'js', 'build', 'releases', 'stamped', 'canva', 'canvas', 'hackathon']
  spots: [number, number, string][] = [[1.4, 1.5, 'typeface'], [20.75, 1.4, 'canvas']]
  private ads: Sheets[] = []; private pouring = 0; private pourT = 0
  private pens: { m: THREE.Object3D; b: THREE.Object3D; x: number; y: number; tx: number; ty: number; c: string }[] = []; private art!: Print; private artT = 0; private artAll = 0
  private bits!: Flock; private race = 0; private raceX = 0; private raceV = 0
  private key!: Thing; private keyT = 0
  private clock!: Thing; private spin = 0; private built = false
  private plug!: Thing; private socket!: Thing; private on = false
  private rig!: Thing; private bundle!: Thing; private tag!: Print; private turn = 0; private shown = -1; private click = 0
  private stamp!: Thing; private stampAt = 0; private inks: THREE.Mesh[] = []; private stamped = 0
  private lamp = 0.8

  async build() {
    this.word('w_typeface', 6.5, 0, -3.5, 0.78, { mass: 1.4 })

    await breathe()
    // what the company sells: one press, all the ads
    const boss = await pic('boss')
    const tones: [string, string, string][] = [['#f6b22c', 'NEW DUCK', '#1b1814'], ['#e0232f', '50% DUCKIER', '#fff'], ['#2f74c0', 'DUCK DUCK SALE', '#fff']]
    this.ads = tones.map(([c, t, ink]) => this.leaves(print(300, 380, (g, w, h) => { g.fillStyle = c; g.fillRect(0, 0, w, h); cover(g, boss, 18, 18, w - 36, 250, 0.5, 0.3); text(g, t, w / 2, 340, 58, { align: 'center', color: ink, max: w - 30, weight: 850 }) }).tex, 0.95, 1.2, coarse ? 34 : 60))
    button(this, 2.7, 0, '#ffd257', 'MAKE AN AD', () => { this.pouring = coarse ? 60 : 110; sound.hit('printer', this.x0 + 2.7); once('ads', { wait: 4 }); babies.burst(2, this.x0 + 2.7, 1.4, -1, 10) }, { again: 1.6 })

    await breathe()
    // ENTER: an hour goes by
    this.key = this.put('keycap', { at: [5.6, 0, 0], mass: 5, tilt: [14, 0, 0], kind: 'fixed', sound: 'plastic', shape: { boxes: [[0, 0.5, 0, 0.78, 0.5, 0.7]] } }); this.key.solid = true
    keycap(this, this.key, 'build', '#c4201f', '#fff')
    this.key.onLand = () => this.make(); this.key.onStand = () => { if (!this.keyT) this.make() }; this.key.onPoke = () => { this.make(); return true }
    this.clock = this.put('clock', { at: [7.0, 3.25, -4.18], scale: 1.15, mass: 3, sound: 'glass', blob: false }); this.clock.pin(); this.clock.keep = true
    this.clock.onQuack = (f) => { if (f > 9) this.clock.loose(0, 1, 5); return f > 9 }

    await breathe()
    // the plug goes where it is pushed
    this.plug = this.put('plug', { at: [8.2, 0, 0], mass: 1.2, sound: 'none', slip: 0.35 }); this.plug.solid = true
    this.plug.body!.setEnabledRotations(false, false, false, false); this.plug.body!.setEnabledTranslations(true, true, false, false)
    this.socket = this.put('socket', { at: [11.3, 0, 0], kind: 'fixed', sound: 'metal' }); this.socket.solid = true

    await breathe()
    // the vice: walking past it turns the screw
    this.rig = this.put('clamp', { at: [CX, 0, -2.15], mass: 14, sound: 'heavy', shape: { boxes: [[0, 0.5, 0, 2.1, 0.5, 0.6], [-1.9, 1.8, 0, 0.26, 1.6, 0.6], [1.6, 1.9, 0, 0.5, 1.5, 0.6]] } }); this.rig.pin(); this.rig.solid = true
    this.bundle = this.put('bundle', { at: [CX + JAW + FULL / 2, 0.98, -2.15], kind: 'none', blob: false }); this.tag = print(512, 512); this.drawTag(1)
    this.face(this.bundle, 'print', this.tag)

    this.stamp = this.put('stamp', { at: [20.0, 0, -1.7], kind: 'moved', mass: 3, sound: 'wood', shape: 'hull' }); this.stamp.solid = true
    this.face(this.stamp, 'print', shipped())
    for (let i = 0; i < 4; i++) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.8), plain(this.id, { map: shipped(true).tex, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -3, depthWrite: false }))
      m.rotation.x = -Math.PI / 2; m.visible = false; m.renderOrder = 2; this.extra.add(m); this.inks.push(m)
    }

    await breathe()
    // the podium, two steps up
    const cup = this.put('trophy', { at: [25.2, 2, -0.95], mass: 3, sound: 'metal', shape: 'hull' })
    this.face(cup, 'print', print(420, 150, (g, w, h) => { g.fillStyle = '#c9a45a'; g.fillRect(0, 0, w, h); text(g, '1st · HACKATHON', w / 2, 66, 44, { align: 'center', max: 380 }); text(g, '2024', w / 2, 126, 50, { align: 'center' }) }))
    this.put('rosette', { at: [23.0, 1, -1.2], mass: 0.2, sound: 'paper' })
    const horn = this.put('megaphone', { at: [17.9, 0, -3.3], turn: 24, mass: 1.2, sound: 'plastic', shape: 'hull' })
    horn.onPoke = () => { if (duck.loud < 3) { duck.loud = 5; sound.hit('horn', horn.x, 0.8); duck.squashV = 6; burst(horn.x, 1.4, -2.4, 16, 5, ['#fff', '#ff5d73'], 0.6, 0.12) } return false }
    this.put('box', { at: [12.3, 0, -3.9], turn: 10, scale: 0.8, mass: 1, sound: 'cardboard' })
    this.put('box', { at: [22.6, 0, -4.1], turn: -14, scale: 0.6, mass: 0.6, sound: 'cardboard', blob: false })

    await breathe()
    // removed JavaScript, by the box
    this.bits = await Flock.of('box', this.id, coarse ? 24 : 44, { scale: 0.26, r: 0.72, mass: 0.12, bounce: 0.35, shadow: !coarse, life: 16 })

    await breathe()
    // one page, four hands
    this.art = print(1000, 620); this.wipe()
    this.board = this.sign(5.0, 3.1, 0.14, this.art.tex, { at: [20.75, 2.75, -4.66], mass: 6, kind: 'fixed', sound: 'wood', blob: false }, 0, '#e9e2d4', 0.5); this.board.solid = true
    this.board.onPoke = () => { this.splat(rnd(0.1, 0.9), rnd(0.15, 0.85), '#ffc21a', 1.5); return true }
    for (const [i, c] of ['#e0232f', '#2f74c0', '#22a35a'].entries()) {
      const m = this.prop('cursor', 18, 4, -4.3, 0, 0.5); m.traverse((o) => { const q = o as THREE.Mesh; if (q.isMesh) { q.material = (q.material as THREE.MeshStandardMaterial).clone(); (q.material as THREE.MeshStandardMaterial).color.set(c) } })
      const tag = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.34), plain(this.id, { map: print(200, 72, (g, w, h) => { g.fillStyle = c; g.beginPath(); g.roundRect(0, 0, w, h, 18); g.fill(); text(g, ['Ana', 'Sam', 'A.I.'][i], w / 2, 52, 48, { align: 'center', color: '#fff' }) }).tex, transparent: true, roughness: 0.5 })), uv = tag.geometry.getAttribute('uv')
      for (let j = 0; j < uv.count; j++) uv.setY(j, 1 - uv.getY(j)); this.extra.add(tag)
      this.pens.push({ m, b: tag, x: 0.2 + i * 0.3, y: 0.5, tx: rnd(0, 1), ty: rnd(0, 1), c })
    }
    this.card('poster', print(640, 800, (g, w, h) => { g.fillStyle = '#ffd257'; g.fillRect(0, 0, w, h); cover(g, boss, 40, 40, w - 80, 520, 0.5, 0.3); text(g, 'YOUR AD', w / 2, 676, 118, { align: 'center', weight: 850, max: w - 70 }); text(g, 'by a computer', w / 2, 752, 60, { align: 'center', weight: 700 }) }))
  }
  private board!: Thing
  private wipe() { this.art.draw((g, w, h) => { g.fillStyle = '#fdfaf3'; g.fillRect(0, 0, w, h); g.fillStyle = '#ddd5c5'; for (let y = 26; y < h; y += 40) for (let x = 26; x < w; x += 40) g.fillRect(x, y, 4, 4) }) }
  private splat(u: number, v: number, c: string, s = 1) {
    this.art.draw((g, w, h) => { g.fillStyle = c; for (let i = 0; i < 16; i++) { const a = rnd(0, 7), r = i ? rnd(20, 110) * s : 0, q = i ? rnd(5, 24) * s : 52 * s; g.beginPath(); g.arc(u * w + Math.cos(a) * r, v * h + Math.sin(a) * r, q, 0, 7); g.fill() } }); sound.hit('splash', this.x0 + 20, 0.6)
  }
  private drawTag(k: number) {
    const n = Math.round(k * 100)
    if (n === this.shown) return
    this.shown = n
    this.tag.draw((g, w, h) => { paper(g, w, h, '#f3ead8', 0.4); text(g, 'bundle.js', w / 2, 150, 92, { font: F.type, align: 'center', max: w - 60 }); text(g, `${n}%`, w / 2, 350, 190, { align: 'center', color: '#c4161c' }); text(g, 'JavaScript', w / 2, 452, 56, { font: F.type, weight: 700, align: 'center' }) })
  }
  private make() {
    if (this.keyT > 0) return
    this.keyT = 2.6; sound.hit('key', this.key.x, 1.3, 0.7); sound.hit('ticks', this.clock.x); babies.dance = 2; once('build', { wait: 6 })
    tween(2, (k) => { this.spin = smooth(k) }, () => {
      sound.hit('bell', this.clock.x); sound.hit('party', this.clock.x, 0.7); this.spin = 0; this.hours++; this.clock.jiggle(1.2); view.punch = 0.04
      burst(this.clock.x, 4.6, -3.8, 60, 9, ['#ffd257', '#fff', '#ff5d73'], 1.1, 0.14); babies.burst(3, this.clock.x, 4.2, -3, 8)
      if (!this.built) { this.built = true; fact('build') }
    })
  }
  private hours = 0

  tick(h: number) {
    this.keyT = Math.max(0, this.keyT - h)
    if (this.pouring > 0 && (this.pourT -= h) < 0) { this.pourT = 0.03; for (let i = 0; i < 2; i++) { this.pouring--; const s = this.ads[(Math.random() * 3) | 0]; s.emit(1, this.x0 + rnd(0.6, 9), rnd(7, 8.5), rnd(-2, 1.2), rnd(-3, 3), -3, 0, 2) } if (this.pouring % 12 < 2) sound.hit('pages', this.x0 + 4, 0.4) }
    // light and fast: what is left of the bundle does a lap
    if (this.race > 0) {
      this.race += h; this.raceV = Math.min(26, this.raceV + h * 60); const dir = this.race < 0.75 ? 1 : -1; this.raceX += dir * this.raceV * h * (dir < 0 ? 0.85 : 1)
      const x = this.x0 + this.raceX; smoke.add(x - dir * 0.5, 0.5, 0.2, -dir * 2, 0.6, 0, 0.6, 0.4, '#fff', { grow: 0.9, a: 0.5 }); burst(x, 0.6, 0.2, 1, 3, ['#ffd257', '#ff8a3d'], 0.4, 0.16)
      if (Math.floor(this.race * 12) !== Math.floor((this.race - h) * 12)) { babies.blast(x, 0, 0, 2, 9); if (Math.abs(duck.x - x) < 1 && duck.y < 1.6 && !duck.carried) duck.launch(dir * 6, 15) }
      if (this.race > 0.8 && this.raceX < CX) this.race = 0
    }
    // the shared page: everybody draws, and so does the duck
    if ((this.artT -= h) < 0 && this.near(20.75, 8)) {
      this.artT = 1 / 20; if (++this.artAll > 900) { this.artAll = 0; this.wipe() }
      const mine = this.near(20.75, 2.6)
      this.art.draw((g, w, H) => {
        g.lineCap = 'round'; g.lineWidth = 15
        for (const p of this.pens) { const ox = p.x, oy = p.y, dx = p.tx - ox, dy = p.ty - oy, d = Math.hypot(dx, dy); if (d < 0.05) { p.tx = rnd(0.06, 0.94); p.ty = rnd(0.1, 0.9) } else { const s = Math.min(d, 0.032); p.x += (dx / d) * s + Math.sin(this.artAll * 0.4) * 0.006; p.y += (dy / d) * s + Math.cos(this.artAll * 0.31 + ox * 9) * 0.012; g.strokeStyle = p.c; g.beginPath(); g.moveTo(ox * w, oy * H); g.lineTo(p.x * w, p.y * H); g.stroke() } }
        if (mine) { const u = (this.dx - 18.25) / 5, v = clamp(0.86 - duck.y / 5.5, 0.04, 0.96); if (this.mu >= 0) { g.strokeStyle = '#ffc21a'; g.lineWidth = 24; g.beginPath(); g.moveTo(this.mu * w, this.mv * H); g.lineTo(u * w, v * H); g.stroke() } this.mu = u; this.mv = v } else this.mu = -1
      })
      if (mine) fact('canvas')
    }
    // plug meets socket
    if (!this.on && this.plug.x > this.x0 + 9.55 && Math.abs(this.plug.pos.y) < 0.3) {
      this.on = true; this.plug.place(this.x0 + 9.9, 0, 0); this.plug.pin()
      sound.hit('zap', this.socket.x); sound.hit('clunk', this.socket.x); burst(this.x0 + 10.7, 0.9, 0.3, 40, 7, ['#fff3c0', '#ffd257', '#9fd0ff'], 0.7, 0.12)
      fact('canva'); once('canva', { wait: 6 }); babies.blast(this.x0 + 10.7, 0, 0, 7, 12); babies.burst(3, this.x0 + 10.7, 1, 0.3, 10)
    }
    // the screw follows the duck, one way
    if (this.near(CX, 3.4)) this.want = Math.max(this.want, clamp((this.dx - 12.2) / 3.6))
    if (this.want > this.turn) {
      this.turn = Math.min(this.want, this.turn + h * 0.8)
      if (Math.floor(this.turn * 13) !== this.click) { this.click = Math.floor(this.turn * 13); sound.hit('ratchet', this.rig.x, 0.7, 0.9 + this.turn * 0.3); if (this.click % 3 === 0) sound.hit('creak', this.rig.x, 0.5) }
      if (this.turn > 0.2) once('squish', { wait: 1.5 })
      if (Math.random() < h * 16) this.bits.drop(this.x0 + CX + rnd(-0.6, 0.6), 2.6, -1.4, rnd(-5, 5), rnd(5, 11), rnd(3, 7))
      if (this.turn >= 1) { sound.hit('crunch', this.rig.x, 1.2); sound.hit('cardboard', this.rig.x); puff(this.x0 + CX, 3.2, -1.6, 12, 0.6, '#d9c6a4', 3); fact('js'); once('js', { wait: 6, urgent: true }); this.race = 0.01; this.raceX = CX; this.raceV = 0; sound.hit('rocket', this.rig.x); for (let i = 0; i < this.bits.n * 0.7; i++) this.bits.drop(this.x0 + CX + rnd(-1, 1), rnd(1.4, 3), -1.2, rnd(-9, 9), rnd(7, 15), rnd(2, 8)) }
    }
    this.stamps(h)
    if (this.near(25.2, 1.2) && duck.y > 1.8 && !this.cheered) { this.cheered = true; fact('hackathon'); sound.hit('cheer', duck.x); burst(this.x0 + 25.2, 5, -0.5, 60, 7, ['#ffd257', '#ff5d73', '#fff'], 1.4, 0.13); babies.dance = 3.5; babies.burst(4, this.x0 + 25.2, 3.4, -0.4, 9); once('hackathon', { wait: 6 }) }
  }
  private cheered = false; private want = 0; private mu = -1; private mv = 0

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
      fact('releases'); once('releases', { wait: 2 }); babies.press(this.stamp.x, 1.7)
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
    if (this.race > 0) { this.bundle.group.position.set(this.x0 + this.raceX, 0.12 + Math.abs(Math.sin(t * 19)) * 0.3, 0.2); this.bundle.group.rotation.z -= dt * 14 * (this.race < 0.75 ? 1 : -1) } else { this.bundle.group.position.set(this.x0 + CX + JAW + w / 2, 0.98, -2.15); this.bundle.group.rotation.z = 0 }
    for (const p of this.pens) { const x = this.x0 + 18.25 + p.x * 5, y = 2.75 + (1 - p.y) * 3.1; p.m.position.set(x, y - 0.75, -4.35); p.b.position.set(x + 0.62, y - 0.95, -4.2) }
    for (const m of morphs(this.bundle.group)) m.morphTargetInfluences![0] += (k - m.morphTargetInfluences![0]) * ease(14, dt)
    if (this.shown !== Math.round(w / FULL * 100)) this.drawTag(w / FULL)
    // lights
    this.lamp += ((this.on ? 1.2 : 0.8) - this.lamp) * ease(this.on ? 5 : 3, dt)
    this.dim(this.on && t % 1 < 0.05 && this.lamp < 0.95 ? 0.7 : this.lamp)
    for (const m of meshes(this.socket.group, 'glow')) { const s = m.material as THREE.MeshStandardMaterial; s.emissive.set(this.on ? '#52ff8c' : '#ff3a22'); s.emissiveIntensity = this.on ? 2 : 0.8 + Math.sin(t * 5) * 0.5 }
  }
  tidy() {
    this.turn = this.click = this.hours = this.want = 0; this.on = this.built = this.cheered = this.hit = false; this.stamped = 0; this.keyT = this.pouring = this.race = 0; this.wipe()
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
