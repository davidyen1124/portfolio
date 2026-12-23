// After hours: ten things he built because nobody stopped him. Three rooms, spotlights, no supervision.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, charge, fact, once, tween } from '../game'
import { blast, type Thing } from '../phys'
import { duck } from '../duck'
import { sound } from '../sound'
import { F, cover, paper, pic, print, text, wrap, type Print } from '../prints'
import { meshes, plain, view } from '../gfx'
import { button } from '../gadgets'
import { burst, puff, smoke, sparks } from '../fx'
import { clamp, ease, lerp, pick, rad, rnd, smooth } from '../util'

const Q = new THREE.Quaternion(), E = new THREE.Euler()
abstract class Night extends Room { music = 'after' }

// ——— the train that has just left, the televisions, the gong
const ORGANS: [string, number, number, number, number][] = [['brain', 18.35, 0, 0.62, 1], ['eye', 20.75, 0, 0.5, -1], ['heart', 18.4, 0, 0, 1], ['lungs', 20.8, 0, 0, -1]]
export class After1 extends Night {
  models = ['loco', 'car', 'track', 'tube', 'gong', 'trashbag', 'cat', 'crate']
  noises = ['rails', 'horn', 'static', 'heart', 'click', 'gong', 'hum', 'whoosh2']
  label: [string, string] = ['AFTER HOURS', 'nobody stopped him']
  lines = ['after', 'organ', 'train', 'gong']
  spots: [number, number, string][] = [[3.2, 3, 'after']]
  real: [number, number, string][] = [[10, 6, 'train'], [19, 3, 'organ'], [26, 3, 'gong']]
  private cars: Thing[] = []; private at = 0; private v = 0; private run: 'in' | 'go' | 'gone' = 'in'; private wait = 0; private board!: Print
  private tubes: { p: Print; name: string; img?: HTMLImageElement; t: Thing; snow: number; beat: number }[] = []; private tubeT = 0; private seen = false
  private gong!: Thing; private swing = 0; private swingV = 0; private rung = 0

  async build() {
    for (let i = 0; i < 9; i++) this.prop('track', i * 2 - 0.4, 0, -2.3)
    ;['loco', 'car', 'car'].forEach((n, i) => { const t = this.put(n, { at: [12.6 - i * 5.36, 0.28, -2.3], turn: i ? 0 : 180, kind: 'moved', mass: 9, label: 'Train', sound: 'metal' }); t.solid = true; this.cars.push(t); t.onPoke = () => { this.leave(); return true } })
    // the loco leads into the tunnel, so it stands at the left
    this.cars.forEach((t, i) => { t.home.p.x = this.x0 + 3.1 + i * 5.36; t.place(t.home.p.x, 0.28, -2.3, t.home.q) })
    this.board = print(700, 250); this.drawBoard('NEXT TRAIN', 'now')
    this.sign(3.6, 1.28, 0.16, this.board.tex, { at: [15.6, 0, -3.9], mass: 2, price: 140, label: 'Departure board', sound: 'metal' }, 1)

    // a body made of televisions
    for (const [name, x, , up, turn] of ORGANS) {
      const y = up ? 1.98 : 0
      const t = this.put('tube', { at: [x, y, -2.5 - (up ? 0 : 0.1)], scale: 0.62, turn: turn * 5, mass: 3, price: 130, label: `Television, ${name}`, sound: 'glass' }); t.pin(); t.keep = true
      const o = { p: print(384, 300), name, t, snow: 0, beat: 0, img: undefined as HTMLImageElement | undefined }; this.tubes.push(o); this.face(t, 'screen', o.p, 1.2)
      t.onPoke = () => { this.zap(o); return true }; t.onQuack = (f) => { this.zap(o); if (f > 9) t.loose(rnd(-1, 1), 1, 3); return f > 9 }
      void pic('organ-' + name).then((i) => { o.img = i; this.drawTube(o) })
    }

    this.gong = this.put('gong', { at: [26.0, 0, -0.75], kind: 'fixed', mass: 9, sound: 'metal', label: 'Gong', shape: { boxes: [[0, 1.9, 0, 1.3, 1.9, 0.22]] } }); this.gong.solid = true
    const hit = () => this.strike(); this.gong.onPoke = () => { hit(); return true }; this.gong.onQuack = (f) => { if (f > 2 && f < 90) hit(); return false }
    this.put('trashbag', { at: [23.2, 0, -3.4], mass: 1.2, price: 0, label: 'Bag of old ideas', sound: 'soft', shape: 'hull' })
    this.put('cat', { at: [28.4, 0, -3.3], turn: -24, mass: 4, price: 48, label: 'Concrete cat', sound: 'ceramic', shape: 'hull' })
    this.put('crate', { at: [13.6, 0, 1.45], turn: 12, scale: 0.62, mass: 0.8, price: 9, label: 'Crate', sound: 'plastic' })
  }
  private drawBoard(a: string, b: string) {
    this.board.draw((g, w, h) => { g.fillStyle = '#0b0b0c'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 6) { g.fillStyle = 'rgba(255,255,255,.02)'; g.fillRect(0, y, w, 2) } text(g, a, 34, 86, 54, { font: F.type, color: '#ffb03a' }); text(g, b, 34, 196, 96, { font: F.type, color: '#ffb03a', max: w - 60 }) })
  }
  private leave() {
    if (this.run !== 'in') return
    this.run = 'go'; this.v = 0; sound.hit('horn', this.cars[0].x); sound.hit('rails', this.cars[0].x, 1); this.drawBoard('LAST TRAIN', 'just now'); fact('train'); after(1.2, () => once('train', { wait: 6 }))
  }
  private strike() {
    if (this.rung > 0) return
    this.rung = 2.2; this.swingV = 7; sound.hit('gong', this.gong.x, 1.5); view.shake = 0.34; fact('gong')
    blast(this.gong.x, 1.8, -0.5, 15, 13, this.gong); duck.launch(-6, 13); puff(this.gong.x, 1.8, 0, 16, 0.8, '#d8b36a', 7, 0.2); after(1.5, () => once('gong', { urgent: true }))
  }
  private zap(o: { snow: number }) { o.snow = 0.5; sound.hit('static', this.x0 + 19, 0.7) }
  private drawTube(o: { p: Print; name: string; img?: HTMLImageElement; snow: number }) {
    o.p.draw((g, w, h) => {
      if (o.snow > 0 || !o.img) { const d = g.createImageData(w, h); for (let i = 0; i < d.data.length; i += 4) { const v = Math.random() * 210; d.data[i] = d.data[i + 1] = v; d.data[i + 2] = v * 1.08; d.data[i + 3] = 255 } g.putImageData(d, 0, 0); return }
      cover(g, o.img, 0, 0, w, h); g.fillStyle = 'rgba(0,0,0,.16)'; for (let y = 0; y < h; y += 4) g.fillRect(0, y, w, 1.6)
    })
  }
  tick(h: number) {
    if (this.run === 'in' && this.near(8.6, 2.4)) this.leave()
    if (this.run === 'go') { this.v = Math.min(15, this.v + h * 6.5); this.at -= this.v * h; if (this.at < -26) { this.run = 'gone'; this.wait = 9 } }
    else if (this.run === 'gone') { this.wait -= h; if (this.wait < 0 && !this.near(8, 9)) { this.run = 'in'; this.at = 0; this.drawBoard('NEXT TRAIN', 'now') } }
    this.cars.forEach((t) => { const x = t.home.p.x + this.at, gone = x < this.x0 - 6; t.group.visible = !gone; t.move(x, 0.28 + (this.run === 'go' ? Math.abs(Math.sin(this.at * 1.6)) * 0.015 : 0), -2.3) })
    this.rung = Math.max(0, this.rung - h)
    // running into it counts
    if (this.near(26, 0.5) && Math.abs(duck.vx) > 3 && duck.grounded && !this.rung && !this.ran) { this.ran = true; this.strike() }
    if (!this.near(26, 3)) this.ran = false
    if (!this.seen && this.near(19, 1.8)) { this.seen = true; fact('organ'); once('organ', { wait: 5 }); for (const o of this.tubes) after(rnd(0, 0.6), () => this.zap(o)) }
  }
  private ran = false
  frame(dt: number, t: number) {
    this.swingV += (-this.swing * 40 - this.swingV * 1.1) * dt; this.swing += this.swingV * dt
    const d = this.gong.parts.disc; if (d) d.rotation.x = -this.swing * 0.12
    for (const m of this.cars.length ? meshes(this.cars[0].group, 'glow') : []) (m.material as THREE.MeshStandardMaterial).emissiveIntensity = this.run === 'gone' ? 0 : 2.5
    if ((this.tubeT -= dt) < 0) { this.tubeT = 0.06; for (const o of this.tubes) if (o.snow > 0) { o.snow -= 0.06; if (o.snow <= 0) o.snow = 0; this.drawTube(o) } }
    for (const o of this.tubes) {
      const k = o.name === 'heart' ? Math.pow(Math.max(0, Math.sin(t * 5.2)), 6) + 0.6 * Math.pow(Math.max(0, Math.sin(t * 5.2 - 0.9)), 8) : o.name === 'lungs' ? Math.sin(t * 1.4) * 0.5 + 0.5 : 0
      for (const m of meshes(o.t.group, 'screen')) (m.material as THREE.MeshStandardMaterial).emissiveIntensity = o.t.broken ? 0.12 : 0.95 + k * 0.6 + Math.sin(t * 50 + o.t.home.p.x) * 0.03
      if (o.name === 'heart' && k > 0.98 && t - o.beat > 0.6 && this.near(18.5, 4)) { o.beat = t; sound.hit('heart', o.t.x, 0.5) }
    }
  }
  tidy() { this.run = 'in'; this.at = this.v = 0; this.seen = false; this.drawBoard('NEXT TRAIN', 'now') }
}

// ——— the vegetables, the beaver, the neck
const BAND: [string, number, number, number][] = [['avocado', -1.6, 1.0, 0], ['onion', -0.5, 1.02, 0.5], ['sweetpotato', 0.55, 1.0, 0.25], ['lemon', 1.6, 1.0, 0.75]]
export class After2 extends Night {
  models = ['woodcrate', 'avocado', 'onion', 'sweetpotato', 'lemon', 'button', 'beaver', 'bust', 'crate', 'bulb']
  noises = ['button', 'cheer', 'party', 'squeak', 'boing', 'pop', 'creak', 'spring', 'plastic']
  label: [string, string] = ['LIVE TONIGHT', 'no refunds']
  lines = ['band', 'beaver', 'corner', 'neck']
  spots: [number, number, string][] = [[17.0, 2.6, 'beaver']]
  real: [number, number, string][] = [[9.2, 3.8, 'goodchoice'], [17, 3.4, 'beaver'], [25.4, 3.6, 'neck']]
  private band: { t: Thing; mouth: THREE.Mesh; ph: number }[] = []; private playing = false; private set = 0
  private beaver!: THREE.Group; private b = { x: 17, y: 4, vx: 2.1, vy: 1.55 }; private aim = -1; private hits = 0; private happy = 0; private tone = new THREE.Color('#ff5fa8'); private dye = { value: new THREE.Color('#ff5fa8') }
  private neck = { v: { value: 0 } }; private head = 0; private long = false

  build() {
    this.put('woodcrate', { at: [9.2, 0, -2.6], kind: 'fixed', mass: 9, sound: 'wood', label: 'Stage' }).solid = true
    for (const [n, x, , ph] of BAND) {
      const t = this.put(n, { at: [9.2 + x, 1.8, -2.4], mass: 0.6, price: 2, label: 'Musician', sound: 'soft', shape: 'hull', slip: 0.9, blob: false })
      // a mouth, painted on, that opens on the beat
      const g = new THREE.CircleGeometry(0.17, 20), m = new THREE.Mesh(g, plain(this.id, { color: '#3a0f12', roughness: 0.4 })); m.position.set(0, t.half.y * 0.92, t.half.z * (n === 'avocado' ? 0.98 : 0.99) + 0.01); m.scale.y = 0.12; t.group.add(m)
      for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.075, 12, 10), plain(this.id, { color: '#120c08', roughness: 0.1 })); e.position.set(s * 0.2, t.half.y * 1.28, t.half.z * 0.93); t.group.add(e) }
      t.body!.setAngularDamping(7); this.band.push({ t, mouth: m, ph })
    }
    button(this, 6.0, 0, '#1f6fe0', 'DO NOT', () => this.start())

    this.beaver = this.prop('beaver', 17, 4, -4.0); this.beaver.scale.setScalar(0.78)
    this.beaver.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (!m) return
      m.emissive = new THREE.Color('#fff')
      // the ring changes color at every wall; its white bands stay white
      m.onBeforeCompile = (sh) => { sh.uniforms.uDye = this.dye; sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uDye;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = diffuseColor.rgb * .5;')      // the only one here with its own spotlight
        .replace('#include <map_fragment>', '#include <map_fragment>\nfloat hi = max(diffuseColor.r, diffuseColor.b), lo = diffuseColor.g; diffuseColor.rgb = mix(diffuseColor.rgb, uDye * hi * 1.15, smoothstep(.25, .5, (hi - lo) / max(hi, .01)) * step(diffuseColor.g, diffuseColor.b));') }
    })
    this.put('bust', { at: [25.4, 0, -1.9], turn: -8, mass: 12, price: 1900, label: 'Bust', sound: 'heavy', shape: 'cyl' }); const bust = this.things.at(-1)!; bust.solid = true; bust.pin()
    bust.group.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.material = this.stretch((m.material as THREE.MeshStandardMaterial).clone()); m.customDepthMaterial = this.stretch(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking })); m.frustumCulled = false } })
    this.put('crate', { at: [13.4, 0, -3.6], turn: 20, scale: 0.8, mass: 1, price: 9, label: 'Crate', sound: 'plastic' })
  }
  /** Everything above the collar goes up by as much neck as it takes. */
  private stretch<T extends THREE.Material>(m: T): T {
    m.onBeforeCompile = (s) => {
      s.uniforms.neck = this.neck.v
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float neck;').replace('#include <project_vertex>', `
        vec4 wp0 = modelMatrix * vec4(transformed, 1.); float q0 = clamp((wp0.y + .35 * (wp0.z - modelMatrix[3].z - .4) - 1.5) / .27, 0., 1.);
        transformed += inverse(mat3(modelMatrix)) * vec3(0., q0 * q0 * (3. - 2. * q0) * neck, 0.);
        #if defined(STANDARD) && !defined(FLAT_SHADED)
          float a0 = 6. * q0 * (1. - q0) / .27 * neck; vec3 n0 = inverseTransformDirection(vNormal, viewMatrix);
          vNormal = normalize((viewMatrix * vec4(n0.x, n0.y / (1. + a0), n0.z - .35 * a0 / (1. + a0) * n0.y, 0.)).xyz);
        #endif
        #include <project_vertex>`)
    }
    m.customProgramCacheKey = () => 'neck'; return m
  }
  private start() {
    if (this.playing) { return }
    this.playing = true; this.set = 24; void sound.play('hoedown'); sound.hit('cheer', this.x0 + 9, 0.7); fact('goodchoice'); after(2.6, () => once('band', { wait: 8 }))
  }
  private beat = 0
  tick(h: number) {
    if (this.playing) {
      this.set -= h; this.beat += h * 2.15
      this.band.forEach(({ t, ph }) => { const k = this.beat + ph; if (!t.broken && Math.floor(k) !== Math.floor(k - h * 2.15) && t.body && Math.abs(t.b.p.y - 1.8) < 0.1) { t.broken = false; const b = t.body; b.wakeUp(); b.setLinvel({ x: 0, y: 5.4, z: 0 }, true); b.setAngvel({ x: 0, y: rnd(-1.5, 1.5), z: rnd(-0.8, 0.8) }, true) } })
      if (this.set < 0 || !this.live) { this.playing = false; if (this.live) void sound.play(this.music) }
    }
    // the box the beaver bounces in; now and then it is let into the corner
    const b = this.b, X0 = 13.75, X1 = 20.85, Y0 = 2.95, Y1 = 6.2
    b.x += b.vx * h; b.y += b.vy * h
    let hit = 0
    if (b.x < X0 || b.x > X1) { b.vx *= -1; b.x = clamp(b.x, X0, X1); hit++ }
    if (b.y < Y0 || b.y > Y1) { b.vy *= -1; b.y = clamp(b.y, Y0, Y1); hit++ }
    if (hit) {
      this.hits++; this.tone.set(pick(['#ff5fa8', '#46c8ff', '#ffd23c', '#7be36a', '#c08bff', '#ff8a4a'])); sound.hit('squeak', this.x0 + b.x, this.near(17, 7) ? 0.35 : 0, 0.8)
      if (hit === 2 || this.aim === this.hits) { this.aim = -1; this.happy = 3; if (this.near(17, 9)) { fact('beaver'); once('corner', { urgent: true }); sound.hit('party', this.x0 + b.x); sound.hit('cheer', this.x0 + b.x); burst(this.x0 + b.x, b.y, -3.6, 90, 9, ['#ff5fa8', '#ffd23c', '#46c8ff', '#fff'], 1.8, 0.15) } }
      else if (this.near(17, 5) && this.aim < 0 && this.hits > 2) { const tx = b.vx > 0 ? X1 : X0, ty = b.vy > 0 ? Y1 : Y0, T = Math.max(Math.abs(tx - b.x) / 3.2, Math.abs(ty - b.y) / 3.2, 0.6); b.vx = (tx - b.x) / T; b.vy = (ty - b.y) / T; if (Math.abs(b.vx) > 0.4 && Math.abs(b.vy) > 0.4) this.aim = this.hits + 1; else { b.vx = Math.sign(b.vx || 1) * 2.1; b.vy = Math.sign(b.vy || 1) * 1.55 } }
      else if (Math.abs(b.vx) < 1.2 || Math.abs(b.vy) < 1) { b.vx = Math.sign(b.vx || 1) * 2.1; b.vy = Math.sign(b.vy || 1) * 1.55 }
    }
    // the neck
    const want = clamp((this.dx - 21.6) / 6.4) * 3.6
    if (this.near(25, 5)) { if (want > this.head + 0.05 && !this.long) sound.hit('creak', this.x0 + 25.4, 0.25, 1.4) ; if (want > 1.6 && !this.long) { this.long = true; fact('neck'); once('neck', { wait: 5 }) } }
    this.head += (want - this.head) * ease(4, h)
  }
  frame(dt: number, t: number) {
    this.neck.v.value = this.head
    const b = this.b; this.beaver.position.set(this.x0 + b.x, b.y - 0.3, -4.0); this.happy = Math.max(0, this.happy - dt)
    this.beaver.rotation.set(rad(62), Math.sin(t * 0.7) * 0.25 + this.happy * 6, 0)
    this.dye.value.lerp(this.tone, ease(8, dt))
    for (const { t: th, mouth, ph } of this.band) { const k = this.playing && !th.broken ? Math.pow(Math.max(0, Math.sin((this.beat * 2 + ph) * Math.PI)), 0.7) : 0.1; mouth.scale.y += (0.12 + k * 1.0 - mouth.scale.y) * ease(18, dt) }
    void Q; void E; void lerp; void smooth
  }
  tidy() { this.playing = this.long = false; this.hits = 0; this.aim = -1 }
}

// ——— the cookie, the mushroom, the rockets, the pebble, the pile
const FORTUNES = ['You will hire a man with a loud duck.', 'It works on his machine.', 'A big thing will soon be small.', 'You will read a résumé by accident.', 'The bug was there the whole time.']
export class After3 extends Night {
  models = ['penpot', 'fortune', 'enoki', 'rocket', 'painter', 'easel', 'floppy', 'track', 'notebook']
  noises = ['crack', 'whoosh', 'splash', 'fuse', 'rocket', 'boom', 'boom2', 'rub', 'dominoes', 'plastic', 'paper', 'heavy']
  label: [string, string] = ['STILL AFTER HOURS', 'he should sleep']
  lines = ['fortune', 'enoki', 'rocket', 'pebble', 'pile']
  spots: [number, number, string][] = [[22.0, 1.5, 'pile']]
  real: [number, number, string][] = [[3.4, 2.6, 'fortune'], [8.2, 2, 'enoki'], [12.6, 2.4, 'fireworks'], [19, 3.4, 'pebbling']]
  private cookie!: Thing; private slip!: THREE.Mesh; private slipP!: Print; private up = 0; private opened = 0
  private enoki!: Thing; private trip = 0
  private rockets: { t: Thing; fuse: number; fly: number; vx: number }[] = []
  private canvas!: Print; private img?: HTMLImageElement; private done = 0; private drawn = -1; private painter!: Thing
  private disks: Thing[] = []; private fell = false

  async build() {
    this.cookie = this.put('fortune', { at: [3.4, 0, 0], kind: 'fixed', mass: 2, sound: 'cookie', label: 'Fortune cookie', shape: { boxes: [[0, 0.52, 0, 0.7, 0.52, 0.55]] } }); this.cookie.solid = true
    this.slipP = print(760, 190); this.slip = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 0.85, 12, 1), plain(this.id, { map: this.slipP.tex, side: THREE.DoubleSide, roughness: 0.8 })); this.slip.visible = false; this.slip.castShadow = true; this.extra.add(this.slip)
    const uv = this.slip.geometry.getAttribute('uv'); for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i))
    const open = () => {
      if (this.up > 0 && this.up < 5) return
      this.up = 0.01; const s = FORTUNES[this.opened++ % FORTUNES.length]; sound.hit('crack', this.cookie.x); sound.hit('paper', this.cookie.x); puff(this.cookie.x, 0.6, 0.4, 6, 0.3, '#e0b070', 2.4, 0.6); burst(this.cookie.x, 0.7, 0.4, 12, 4, ['#d99a4e', '#b97a35'], 0.5, 0.1, -22)
      this.slipP.draw((g, w, h) => { paper(g, w, h, '#fffaf0', 0.1); g.font = `400 54px ${F.serif}`; g.fillStyle = '#b3261e'; g.textAlign = 'center'; const two = g.measureText(s).width > w - 60; wrap(g, s, w / 2, two ? 80 : 112, w - 60, 62) })
      this.slip.visible = true; fact('fortune'); if (this.opened === 1) after(0.5, () => once('fortune', { wait: 5 }))
    }
    this.cookie.onLand = open; this.cookie.onTouch = () => { if (!this.opened) open() }; this.cookie.onPoke = () => { open(); return true }

    this.enoki = this.put('enoki', { at: [8.2, 0, 0], kind: 'moved', mass: 0.8, sound: 'soft', label: 'Enoki', shape: 'cyl' }); this.enoki.solid = true
    this.face(this.enoki, 'print', print(260, 160, (g, w, h) => { paper(g, w, h, '#f2e6c9', 0.4); text(g, 'See you', w / 2, 70, 50, { font: F.serif, italic: true, weight: 400, align: 'center' }); text(g, 'tomorrow', w / 2, 124, 50, { font: F.serif, italic: true, weight: 400, align: 'center' }) }))
    const bye = () => { if (this.trip) return; this.trip = 0.001; sound.hit('whoosh', this.enoki.x); fact('enoki'); after(0.4, () => once('enoki', { wait: 5 })) }
    this.enoki.onTouch = bye; this.enoki.onLand = bye; this.enoki.onPoke = () => { bye(); return true }

    for (let i = 0; i < 5; i++) {
      const X = 11.2 + i * 1.12, Z = -1.3 - (i % 2) * 0.5; this.prop('penpot', X, 0, Z, i * 50, 0.8)
      const t = this.put('rocket', { at: [X, 0.1, Z], turn: i * 70, mass: 0.6, price: 6, label: 'Rocket', sound: 'cardboard', shape: 'cyl' }); t.pin(); t.solid = true
      const r = { t, fuse: 0, fly: 0, vx: 0 }; this.rockets.push(r)
      const go = () => { if (!r.fuse && !r.fly) { r.fuse = 0.5 + Math.random() * 0.3; sound.hit('fuse', t.x, 0.6) } return true }
      t.onPoke = go; t.onQuack = (f) => { if (f > 1.5) go(); return false }
    }

    this.painter = this.put('painter', { at: [20.6, 0, -1.7], turn: -34, mass: 3, price: 0, label: 'Painter', sound: 'ceramic', shape: 'hull' }); this.painter.solid = true; this.painter.pin()
    const easel = this.put('easel', { at: [18.4, 0, -2.2], turn: 14, scale: 1.25, mass: 3, price: 0, label: 'Easel', sound: 'wood', shape: 'hull' }); easel.pin(); easel.solid = true
    this.canvas = print(680, 520, (g, w, h) => { g.fillStyle = '#efeae0'; g.fillRect(0, 0, w, h) }); this.face(easel, 'screen', this.canvas, 0.62)
    void pic('pebbles').then((i) => (this.img = i))

    // the other thirty: five high, six deep, holding each other up
    const names = ['tomb-raver', 'pebble-prime', 'taiko-nights', 'jiaobei', 'coffee-day', 'rainforest', 'suffer-with-me', 'taiwan-weather', 'unnecessary', 'Facebot', 'mrt-app', 'pixel-eyes', 'citrus-stare', 'cursed-face', 'loudness', 'beaveragent', 'ultra-short', 'totp', 'bug', 'misc'], tones = ['#2d6cdf', '#d8432f', '#1f8f5f', '#e6b32a', '#3a3a3f', '#7b4fd0']
    const labels = names.slice(0, 10).map((n) => print(200, 150, (g, w, h) => { paper(g, w, h, '#fbf7ec', 0.1); g.fillStyle = '#c94b3b'; g.fillRect(0, 0, w, 16); text(g, n, 14, 78, 38, { font: F.serif, italic: true, weight: 400, max: w - 26 }); g.fillStyle = '#9bb1c9'; g.fillRect(14, 96, w - 28, 2); g.fillRect(14, 124, w - 28, 2) }))
    for (let i = 0; i < 30; i++) {
      const col = i % 5, row = Math.floor(i / 5)
      const t = this.put('floppy', { at: [24.2 + col * 0.98 + (row % 2) * 0.12, row * 0.965 + 0.002, 0.0], scale: 1.02, turn: (i * 37) % 7 - 3, mass: 0.18, price: 3, label: 'Side project', sound: 'plastic', blob: false }); t.pin(); t.keep = true
      for (const m of meshes(t.group, 'tint')) (m.material as THREE.MeshStandardMaterial).color.set(tones[(i * 7) % 6])
      this.face(t, 'print', labels[i % 10]); this.disks.push(t)
      t.onTouch = () => this.collapse(); t.onQuack = (f) => { if (f > 1.5) this.collapse(); return !t.pinned }; t.onPoke = () => { this.collapse(); return false }
    }
  }
  private collapse() {
    if (this.fell) return
    this.fell = true; sound.hit('dominoes', this.disks[0].x); sound.hush(); for (const [i, d] of this.disks.entries()) after(rnd(0, 0.16) + Math.floor(i / 5) * 0.02, () => d.loose(rnd(0, 3), rnd(0, 3), rnd(-2.5, 3), 1)); void charge
  }
  tick(h: number) {
    // out on the right, back tomorrow on the left
    if (this.trip) {
      this.trip += h; const k = this.trip, q = Q
      if (k < 1.5) { const e = k / 1.5; this.enoki.move(this.x0 + 8.2 + e * 17, 4 * Math.sin(Math.min(1, e * 1.2) * Math.PI * 0.6) + e * 3.4, -0.6 * e, q.setFromEuler(E.set(0, 0, -k * 9))) }
      else if (k < 7) this.enoki.move(this.x0 - 9, 6, 0)
      else if (k < 8.6) { const e = (k - 7) / 1.6; this.enoki.move(this.x0 - 6 + e * 14.2, Math.abs(Math.cos(e * Math.PI * 1.5)) * 5 * (1 - e), 0, q.setFromEuler(E.set(0, 0, -(1 - e) * 9))) }
      else { this.trip = 0; this.enoki.move(this.x0 + 8.2, 0, 0, this.enoki.home.q); sound.hit('soft', this.enoki.x) }
    }
    if (this.near(12.6, 1.2) && !this.showed) { this.showed = true; this.rockets.forEach((r, i) => { r.fuse = 0.5 + i * 0.42 }); sound.hit('fuse', this.x0 + 13); after(2.4, () => once('rocket', { wait: 5 })) }
    for (const r of this.rockets) {
      if (r.fuse > 0) { r.fuse -= h; if (Math.random() < 0.5) sparks.add(r.t.x, 0.7, r.t.pos.z + 0.2, rnd(-1.5, 1.5), rnd(-1, 1), rnd(0, 2), 0.3, 0.1, '#ffd257', { g: -8 }); if (r.fuse <= 0) { r.fly = 0.001; r.vx = rnd(-1.6, 1.6); r.t.broken = true; sound.hit('rocket', r.t.x, 0.9, rnd(0.85, 1.2)) } }
      if (r.fly > 0) {
        r.fly += h; const y = r.fly * r.fly * 9 + r.fly * 2, x = r.t.home.p.x + r.vx * r.fly + Math.sin(r.fly * 14) * 0.08
        r.t.place(x, y, r.t.home.p.z, Q.setFromEuler(E.set(0, r.fly * 6, -r.vx * 0.09))); smoke.add(x, y - 0.1, r.t.home.p.z, rnd(-0.4, 0.4), -2, 0, 0.7, 0.3, '#b9b3ab', { grow: 0.8, a: 0.4 }); sparks.add(x, y, r.t.home.p.z, rnd(-1, 1), -6, 0, 0.35, 0.18, '#ffb04a')
        if (y > 5.6 + (r.vx + 1.6) * 0.4) { r.fly = 0; r.t.hide(); fact('fireworks'); sound.hit(Math.random() < 0.5 ? 'boom' : 'boom2', x); burst(x, y, -1.4, 110, 10, pick([['#ff5d73', '#ffd1d8', '#fff'], ['#ffd257', '#fff3c0', '#ff9a2e'], ['#6fd3ff', '#fff', '#9a8bff'], ['#8dff9a', '#fff', '#ffe36a']]), 1.7, 0.17, -5); view.shake = Math.max(view.shake, 0.05); after(7, () => { if (!r.t.away) return; r.t.reset(); r.t.pin() }) }
      }
    }
    // a painting that gets on with it while you walk
    const w = clamp((this.dx - 15.6) / 4); if (w > this.done && this.near(18, 4)) { this.done = Math.min(w, this.done + h * 0.5); if (Math.random() < h * 3) sound.hit('rub', this.x0 + 18.4, 0.35) }
    if (this.done > 0.55 && !this.happy) { this.happy = true; fact('pebbling'); once('pebble', { wait: 6 }) }
  }
  private happy = false; private showed = false
  frame(dt: number, t: number) {
    { // two halves while the fortune is out, whole again when nobody looks at the slip
      const { whole, l, r } = this.cookie.parts, o = this.up > 0 ? 1 - Math.pow(1 - clamp(this.up / 0.4), 3) : 0, back = smooth(this.up, 5.4, 6), q = o * (1 - back)
      if (whole && l && r) { whole.visible = q < 0.02; l.visible = r.visible = !whole.visible; l.position.x = -0.34 * q; r.position.x = 0.34 * q; l.rotation.z = 0.5 * q; r.rotation.z = -0.5 * q; l.position.y = r.position.y = 0.06 * q }
    }
    if (this.up > 0) {
      this.up += dt; const k = smooth(this.up / 0.7), out = smooth(this.up, 5, 6)
      this.slip.position.set(this.cookie.x + 0.2, lerp(0.5, 3.0, k) + Math.sin(t * 1.6) * 0.06, 0.5); this.slip.scale.setScalar(Math.max(0.001, lerp(0.15, 1, k) * (1 - out))); this.slip.rotation.set(Math.sin(t * 1.3) * 0.08, Math.sin(t * 0.9) * 0.14, Math.sin(t * 1.1) * 0.05 + (1 - k) * 2)
      if (this.up > 6) { this.up = 0; this.slip.visible = false }
    }
    this.painter.group.rotation.z = Math.sin(t * 6) * (this.near(18, 4) && this.done < 1 ? 0.05 : 0.01)
    const n = Math.round(this.done * 50)
    if (n !== this.drawn && this.img) { this.drawn = n; const i = this.img; this.canvas.draw((g, w, h) => { g.fillStyle = '#efeae0'; g.fillRect(0, 0, w, h); g.save(); g.beginPath(); for (let s = 0; s < n; s++) { const y = ((s % 10) + 0.5) * (h / 10), x = (Math.floor(s / 10) + 0.5) * (w / 5); g.moveTo(x + w / 8, y); g.ellipse(x, y, w / 7.4, h / 13, 0.1, 0, 7) } g.clip(); cover(g, i, 0, 0, w, h); g.restore() }) }
    void tween
  }
  tidy() { this.fell = this.happy = this.showed = false; this.done = 0; this.opened = 0; this.trip = 0; for (const r of this.rockets) { r.fuse = r.fly = 0; r.t.pin() } }
}
