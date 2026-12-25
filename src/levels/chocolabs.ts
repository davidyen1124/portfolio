// CHOCOLABS: a lane in Taipei, rain, and a box without chocolate.
import * as THREE from 'three'
import { Crowd } from '../crowd'
import { fx } from '../fx'
import { Level } from '../level'
import { drawn, fit, HAND, PLAIN, SERIF, sign } from '../print'
import { sound } from '../sound'
import { abs, clamp, damp, max, min, rand, sin, ss } from '../util'
import { faces, printed } from '../world'

/** The lane's signs: what is written, on what, in what. */
type Shop = [string, string, string, string]
const FLAT: Shop[] = [['FROG HARDWARE', '#f4f0e2', '#c8262c', PLAIN], ['Lucky Laundry', '#1f6fb0', '#ffffff', HAND], ['BEEF NOODLES', '#c8262c', '#ffe35a', PLAIN], ['Just Umbrellas', '#7a3fb0', '#ffffff', SERIF], ['NO PINEAPPLE', '#ffd23d', '#a3201c', HAND], ['Frog Books', '#2c8a4b', '#ffffff', SERIF]]
const TALL: Shop[] = [['PHONES', '#e8408f', '#ffffff', PLAIN], ['TUTOR', '#ffffff', '#1b4fa0', PLAIN], ['TEA', '#ffd23d', '#a3201c', HAND], ['SOUP', '#d9392c', '#fff6d8', HAND], ['GLASSES', '#137a86', '#ffffff', PLAIN], ['NO COCOA', '#5a2f1c', '#fff0d0', HAND]]
/** Where each stands on the one picture: x, y, w, h of 1024. */
const cell = (tall: boolean, i: number) => (tall ? [i * 170, 384, 168, 600] : [(i % 2) * 512, ((i / 2) | 0) * 126, 510, 124])
const board = () => drawn('shops', 1024, 1024, (c) => { for (const tall of [false, true]) (tall ? TALL : FLAT).forEach(([t, bg, ink, font], i) => { const [x, y, w, h] = cell(tall, i), down = !tall ? 0 : t === 'TEA' ? 0.36 : t === 'NO COCOA' ? 0.37 : 0 /* cables and a transformer hang in front of the top of these */, step = min(132, (h * (1 - down) - 24) / t.length); c.fillStyle = bg; c.fillRect(x, y, w, h); c.fillStyle = ink; if (tall) [...t].forEach((k, j) => fit(c, k, x + w / 2, y + (h * (1 + down)) / 2 + (j + 0.5 - t.length / 2) * step + step * 0.06, 128, step * 1.12, font, 800)); else fit(c, t, x + w / 2, y + h / 2 + 5, w * 0.9, 92, font, 800) }) })
export class Chocolabs extends Level {
  len = 196; floor = 'stone' as const
  make() {
    const G = this.go, R = G.run
    // ——— rain
    { const n = 340, g = new THREE.BufferGeometry(), p = new Float32Array(n * 6); for (let i = 0; i < n; i++) { const x = rand(-12, 12), y = rand(0, 13), z = rand(-7, 3); p.set([x, y, z, x - 0.05, y + 0.5, z], i * 6) } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const m = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#b9cbe0', transparent: true, opacity: 0.34, depthWrite: false })); m.frustumCulled = false; this.root.add(m); this.tick((dt) => { const a = g.attributes.position as THREE.BufferAttribute; m.position.x = Math.round(R.x / 24) * 0 + R.x; for (let i = 0; i < n; i++) { let y = a.getY(i * 2) - (15 + (i % 7)) * dt; let x = a.getX(i * 2) - R.vx * dt; if (y < 0) y += 13; if (x < -12) x += 24; if (x > 12) x -= 24; a.setXY(i * 2, x, y); a.setXY(i * 2 + 1, x - 0.05, y + 0.5) } a.needsUpdate = true; if (R.grounded && R.y < 0.1 && Math.random() < dt * 7) fx.burst('drop', R.x, 0.1, 2, { vy: 3, spread: 1.6, s: 0.7 }) }) }
    this.apron('#10131c')
    // ——— no chocolate
    const box = this.put('chocobox', 9.5, 0, -2.1), lid = box.getObjectByName('lid'); const f0 = this.actor('frog', 9.6, 0.35, -2, { scale: 1.25, yaw: -0.2 }); f0.mood('calm'); let l = 0; this.at(5.5, () => { this.tick((dt) => { l = damp(l, 1, 6, dt); if (lid) lid.rotation.z = 0.9 * l }); G.sfx('pop'); G.say('nochoc', { wait: 2.4 }); f0.thump(-4) })
    this.block('cone', 14, 0, 0); this.page(18.5, 0.85, 'coverage')
    // ——— ten awnings, nine of them tested. On the ground he runs along the front of their posts
    this.yards.push({ x0: 27.9, x1: 61.4, z: 1.45 })
    this.block('pot', 24, 0, 0, { top: 0.7, floor: 'stone' }); this.block('scooter', 26.6, 0, 0, { floor: 'metal', inset: 0.3 }); const top = this.world.size('awning_a').top ?? 2.7
    const tester = this.actor('frog', 29.6, top, -0.35, { scale: 1.15, hold: 'R', yaw: 0.4 }); let job = 0, jt = 0
    for (let i = 0; i < 10; i++) {
      const last = i === 9, x = 29.6 + i * 3.35, o = this.put(last ? 'awning_torn' : i % 2 ? 'awning_b' : 'awning_a', x, 0, 0), cloth = o.getObjectByName('cloth'); let s = 0, v = 0; this.world.bright(o, 3)
      const p = this.plat(x - 1.67, 3.34, top, 'cloth', last ? { on: () => { p.live = false; G.sfx('rip'); G.say('ninety', { over: true }); fx.burst('confetti', this.x0 + x, top, 12, {}) } } : { bounce: 7.4, on: () => { v = -9; G.sfx('awning'); fx.burst('drop', this.x0 + x, top, 7, { vy: 5 }) } }); this.tick((dt) => { v += (-s * 260 - v * 12) * dt; s += v * dt; if (cloth) cloth.scale.y = 1 - clamp(s, -0.5, 0.3) * 0.7; void last })
    }
    this.tick((dt) => { const x0 = this.x0 + 29.6; if (R.x > x0 - 7 && job < 9) { jt += dt; const to = x0 + job * 3.35, k = clamp(jt / 0.42), from = to - 3.35; tester.x = job ? from + (to - from) * k : to; tester.y = top + (job ? 5 * k * (1 - k) : 0); tester.mode = k < 1 && job ? 'air' : 'stand'; tester.vy = 3 - 6 * k; if (k >= 1 && jt > 0.42 && tester.x < R.x + 13) { job++; jt = 0; tester.thump(3); G.sfx('stamp', { v: 0.4, r: 1.7, x: tester.x }); fx.burst('star', tester.x, top + 0.3, 3, { s: 0.7 }) } } else if (job >= 9) { tester.mode = 'stand'; tester.x = damp(tester.x, x0 + 8 * 3.35, 4, dt); tester.mood('smug') } }); this.at(24, () => G.say('tested', { wait: 1.5 })); this.bananas(47, 5.1)
    this.at(55.4, () => G.say('nottested', { wait: 1.2 })) // the frog on the last one
    // ——— the express
    this.page(71.6, 0.85, 'express'); const cr = this.put('crossing', 72, 0, -1.9), bar = cr.getObjectByName('arm'); let bell = false, down = 0; this.at(64, () => { bell = true; G.loop('crossing', 0.5) }); this.at(100, () => { bell = false; G.loop('crossing', 0) }); this.tick((dt) => { down = damp(down, bell ? 1 : 0, 3, dt); if (bar) bar.rotation.z = 1.35 * (1 - down) })
    this.fall('umbrella', 77.5, { lead: 8, h: 9, top: this.world.size('umbrella').top ?? 0.8, inset: 0, wall: false, sound: 'awning', dust: false, plat: { step: true, bounce: 15.6, on: () => { G.sfx('awning'); G.bark('whee') } } })
    const cars = [0, 1, 2].map((i) => this.put(i === 2 ? 'train_nose' : 'train', 0, 0, 0)), roof = this.world.size('train').top ?? 3.3, L = 14, train = { x: this.x0 + 20, v: 0, st: 0, off: 0 }; for (const c of cars) c.visible = false
    this.at(74.5, () => { train.st = 1; train.x = R.x - 46; train.v = 26; G.sfx('horn'); G.loop('train', 0.5); for (const c of cars) c.visible = true })
    const deck = this.plat(0, 34, roof, 'metal', { live: false }); this.tick((dt) => {
      if (!train.st) return; if (train.st === 1) { train.v = damp(train.v, train.x > R.x - 30 ? 13 : 26, 3, dt); if (train.x + 33 > R.x + 7) train.v = min(train.v, 9) } else if (train.st === 2) train.v = damp(train.v, 13.5, 2, dt); else train.v = damp(train.v, 24, 1, dt)
      train.x += train.v * dt; cars.forEach((c, i) => { c.position.set(train.x + 7 + i * L - (i === 2 ? 3 : 0) /* the nose is shorter */, 0.02 * abs(sin(this.t * 21 + i)), -1.6) }); deck.x0 = train.x; deck.x1 = train.x + 34; deck.vx = train.v; deck.live = train.st < 3
      if (train.st === 1 && R.state !== 'swing' && R.y > roof - 0.6 && R.vy <= 0 && R.y < roof + 0.7 && R.x > train.x + 2 && R.x < train.x + 34) { train.st = 2; train.off = clamp(R.x - train.x, 12, 24); let off = R.x - train.x; this.tick((d) => { off = damp(off, train.off, 1.5, d) }); R.mount({ x: () => train.x + off, y: () => roof, pose: 'run', vx: () => train.v }); G.sfx('landmetal'); G.shake(0.4) }
      if (train.st === 1 && R.x > this.x0 + 92 && R.state === 'run' && R.y < 1) { R.fire(train.x + 22, roof + 0.6, 2.5, 0.8, { spin: true }) }
      if (train.st === 2 && R.x > this.x0 + 144) { train.st = 3; R.leap(9, 8); G.loop('train', 0); G.sfx('whoosh') }
    })
    const over = (x: number, i: number) => { const o = this.put('awning_a', x, 0, 0); o.visible = false; const s = i ? FLAT[4] : TALL[5], c = this.card(sign('duck' + i, 512, 190, s[1], s[2], i ? ['NO', 'PINEAPPLE'] : ['NO', 'CHOCOLATE'], HAND), 2.9, 1.08); c.position.set(0, -6.55, 0.05); const pole = new THREE.Mesh(new THREE.BoxGeometry(0.09, 6, 0.09), new THREE.MeshBasicMaterial({ color: '#2a2a33' })); pole.position.set(0, -3, 0); const h = new THREE.Group(); h.position.set(this.x0 + x, roof + 8, 0); h.add(c, pole); this.root.add(h); let v = 0; this.tick((dt) => { v += (-h.rotation.x * 9 - v * 1.1) * dt; h.rotation.x += v * dt }) /* whoever runs into it pushes it out of his way */; this.wall(x - 1.4, 2.8, roof + 0.88, roof + 2, { birds: true, hit: () => { v = 1.5; h.rotation.x = max(h.rotation.x, 0.09) } }) }; over(112, 0); over(131, 5); this.at(103, () => G.hint('slide', 'duck')); this.at(113, () => G.hint('')); this.bananas(122, roof + 2.4)
    // ——— ten times as many
    this.page(153, 0.85, 'imusee'); const fans = new Crowd(110, 'frog', (i) => { const row = i % 5, n = (i / 5) | 0; return [this.x0 + 155 + n * 1.25 + row * 0.6 + rand(-0.2, 0.2), row * 0.42 - 0.05, -2.4 - row * 0.75, rand(0.95, 1.2)] }); fans.count = 9; this.root.add(fans.mesh); this.more = () => { let n = 9; this.over(1.6, (k) => { const w = Math.round(9 + 101 * ss(0, 1, k)); if (w > n + 8) { n = w; G.sfx('croak', { v: 0.5 }) } fans.count = w }) }
    const pads = [158, 161.6, 165.2, 168.8, 172.4]; pads.forEach((x, i) => { const a = this.actor('frog', x, 0, 0, { scale: 1.5, glasses: true, yaw: 0 }, (q) => { q.y = 0.22 * abs(sin(sound.beat() * Math.PI)); q.mode = 'dance' } ); a.mood('joy'); const h = this.world.size('headphones').size[1]; void h; this.plat(x - 1, 2, 1.45, 'cloth', { bounce: 10.4, on: () => { a.thump(6); a.face('squint', 0.4); G.sfx('croak'); G.sfx('boing', { v: 0.5, r: 1 + i * 0.12 }); fx.burst('star', a.x, 1.8, 3, { vy: 4 }) } }) }); this.put('headphones', 151, 0, -2.4)
    // ——— V.S.
    const V = this.block('vs_v', 178.5, 0, 0, {}), S = this.block('vs_s', 183, 0, 0, {}); void S; const p1 = this.actor('frog', 179.6, 0, -1.9, { scale: 1.3, yaw: 0.9 }), p2 = this.actor('frog', 182.2, 0, -1.9, { scale: 1.3, yaw: -0.9 }); p1.mood('angry'); p2.mood('shout'); p1.look = p2.headAt; p2.look = p1.headAt; this.at(173.5, () => { G.say('pine1', { wait: 1.2 }); p1.face('shout', 1); this.after(0.9, () => { G.say('pine2', { wait: 1 }); p2.thump(-3) }) }); void V; void max; void drawn
  }
  private more = () => {}
  /** The houses have blank light boxes, all in one mesh: each gets its own piece of the sheet with the signs. */
  laid() {
    this.world.gain(1.5); const glow = printed(board(), 1.3), seen = new Set<THREE.BufferGeometry>(); let nf = 0, nt = 0
    for (const s of this.world.laid) for (const f of faces(s.o, /^print/)) {
      f.material = glow; const g = f.geometry; if (seen.has(g)) continue; seen.add(g)
      const P = g.attributes.position, I = g.index!, id = Array.from({ length: P.count }, (_, i) => i), root = (i: number): number => (id[i] === i ? i : (id[i] = root(id[i]))); for (let i = 0; i < I.count; i += 3) for (const k of [1, 2]) id[root(I.getX(i + k))] = root(I.getX(i))
      const box = new Map<number, number[]>(); for (let i = 0; i < P.count; i++) { const b = box.get(root(i)) ?? [1e9, 1e9, -1e9, -1e9], x = P.getX(i), y = P.getY(i); box.set(root(i), [min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)]) }
      const uv = new Float32Array(P.count * 2), at = new Map<number, number[]>(); for (const [r, b] of [...box].sort((p, q) => p[1][0] - q[1][0])) { const tall = b[3] - b[1] > b[2] - b[0]; at.set(r, cell(tall, (tall ? nt++ : nf++) % 6)) }
      for (let i = 0; i < P.count; i++) { const r = root(i), b = box.get(r)!, c = at.get(r)!; uv[i * 2] = (c[0] + (c[2] * (P.getX(i) - b[0])) / (b[2] - b[0])) / 1024; uv[i * 2 + 1] = 1 - (c[1] + (c[3] * (b[3] - P.getY(i))) / (b[3] - b[1])) / 1024 }
      g.setAttribute('uv', new THREE.BufferAttribute(uv, 2))
    }
  }
  fact(id: string) { const G = this.go; if (id === 'coverage') G.sfx('stamp'); if (id === 'express') G.say('express', { wait: 3 }); if (id === 'imusee') { G.say('imusee', { over: true }); this.more() } }
  leave() { this.go.loop('train', 0); this.go.loop('crossing', 0); this.go.loop('rain', 0) }
  enter() { this.go.loop('rain', 0.35) }
}
