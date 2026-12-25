// Houzz: moving day. The rooms come from above.
import * as THREE from 'three'
import type { Actor } from '../actor'
import { fx } from '../fx'
import { Level } from '../level'
import { drawn, PLAIN, sign } from '../print'
import { clamp, damp, max, min, rand, sin, ss, url } from '../util'

export class Houzz extends Level {
  len = 186; floor = 'stone' as const
  make() {
    const G = this.go, R = G.run
    // ——— the street: every house can turn round and be another house
    /* the lots of the strip: 10, 30, 50 … from where it begins, 7 m before the level */ const turns: { o: THREE.Object3D; goal: number }[] = []; for (let i = 0, x = 3; x < this.len + 8; x += 20, i++) { const k = 1 + (i % 3), g = new THREE.Group(); g.position.set(this.x0 + x, 0, -10.2); const a = this.world.piece('house_' + k), b = this.world.piece('house_' + k + 'b'), d = 2.6; g.position.z = -10 - d; a.position.z = d; b.position.z = -d; b.rotation.y = Math.PI; g.add(a, b); this.root.add(g); turns.push({ o: g, goal: 0 }) }
    this.tick((dt) => { for (const t of turns) t.o.rotation.y = damp(t.o.rotation.y, t.goal, 4.5, dt) })
    this.flip = () => { G.sfx('spin'); turns.forEach((t, i) => this.after(i * 0.03, () => { t.goal += Math.PI })) }
    this.block('hydrant', 9, 0, 0, { floor: 'metal' }); this.block('box_a', 14.5, 0, 0); this.page(18.5, 0.85, 'search')
    // ——— one search box, all the results
    const q = this.put('search', 24, 2.55, 0); const look = drawn('search', 1024, 208, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#3a3f45'; c.font = `500 92px ${PLAIN}`; c.textAlign = 'left'; c.fillText('sofa', 56, h / 2 + 6); c.fillStyle = '#3d8f3d'; c.fillRect(258, 50, 7, 108) }); this.face(q, 'print', look, 1); let bonk = 0
    this.tick((dt) => { if (!bonk && R.x > q.position.x - 0.2) { bonk = 1; G.sfx('button'); G.sfx('boing'); if (R.y > 0.6) { R.vy = min(R.vy, -3); fx.burst('star', R.x, 2.6, 8, {}) } } q.position.y = damp(q.position.y, 2.55, 5, dt); if (bonk === 1) { bonk = 2; q.position.y += 0.5 } })
    const seat = this.world.size('sofa').top ?? 0.8; const s1 = this.fall('sofa', 31.5, { lead: 8.5, top: seat, inset: 0.3, wall: false, sound: 'boing', plat: { bounce: 11.5, on: () => { G.sfx('springs'); G.bark('whee') } } }); void s1
    this.fall('tub', 36.6, { lead: 9.6, inset: 0.25, floor: 'metal', sound: 'landmetal', land: () => fx.burst('drop', this.x0 + 36.6, 1.2, 16, { vy: 7 }) }); this.fall('dresser', 40.2, { lead: 10, sound: 'crash' }); this.fall('fridge', 42.9, { lead: 10.6, floor: 'metal', sound: 'crash' })
    const cp = this.world.size('chandelier').points?.hook ?? [0, -1.6, 0]; const lamp = (x: number, y: number) => { const o = this.put('chandelier', x, y - cp[1] + 12, 0), h = this.hook(x, y, undefined, (a) => { o.rotation.z = a * 0.5; if (Math.abs(a) > 0.9) G.sfx('chandelier', { v: 0.6 }) }); let on = false, v = 0; h.live = false; this.at(x - 10, () => { on = true; G.sfx('chandelier') }); this.tick((dt, t) => { if (!on) return; const e = y - cp[1]; if (o.position.y > e || Math.abs(v) > 0.05) { v += (e - o.position.y) * 60 * dt; v *= Math.exp(-5 * dt); o.position.y += v * dt } h.live ||= Math.abs(o.position.y - e) < 0.6; if (!R.grounded && R.state !== 'swing') return; if (R.state !== 'swing') o.rotation.z = damp(o.rotation.z, 0.04 * sin(t * 2 + x), 2, dt) }) }
    lamp(47.4, 5.4)
    // ——— furnished rooms, with movers in them
    const room = (n: string, x: number, lead: number) => { const b = this.fall(n, x, { lead, h: 16, z: -0.5, top: this.world.size(n).top ?? 3.3, inset: 0.15, wall: false, floor: 'wood', sound: 'thud' }), a = this.actor('moose', x + 0.9, 0, -0.7, { scale: 0.92, mode: 'sit', yaw: -0.25, hold: 'R' }, (m) => { m.y = b.o.position.y + 0.55; m.x = b.o.position.x + 0.9 }); a.mood('calm'); return b }
    room('room_living', 55.5, 11); room('room_bath', 62.6, 11); this.page(66.4, 4.05, 'feed'); this.bananas(59, 4.3)
    // ——— make it once
    const isle = this.world.size('island'), h = isle.top ?? 1.1, w = isle.size[0]; let n = 0; const stairs: ((d: number) => void)[] = []
    ;[[0, 1], [1, 2], [2, 3], [3, 3], [4, 3]].forEach(([c, k]) => { const step = this.wall(72.6 + c * (w + 0.55) - w / 2 + 0.05, 0.6, 0, k * h - 0.12); step.live = false; for (let j = 0; j < k; j++) { const x = 72.6 + c * (w + 0.55), y = j * h, b = this.block('island', x, y, 0, { wall: false, inset: 0.05 }), top = j === k - 1; b.o.position.y = y + 14; b.o.visible = false; b.p.live = false; let v = 0, on = false; this.tick((dt) => { if (!on || b.o.position.y <= y) return; v -= 60 * dt; b.o.position.y += v * dt; if (b.o.position.y <= y) { b.o.position.y = y; b.p.live = top; if (top) step.live = true; G.sfx('thud', { x: b.o.position.x, r: 1.2 + 0.08 * n++ }); G.shake(0.3) } }); stairs.push((d) => this.after(d, () => { on = true; b.o.visible = true })) } })
    this.copy = () => stairs.forEach((s, i) => s(0.1 + i * 0.13)); this.at(64.5, () => this.copy()); const m1 = this.actor('moose', 70, 0, -2.6, { yaw: 0.2, hold: 'R' }); this.at(68.5, () => { m1.face('happy', 3); G.say('same', { wait: 1.6 }) }); this.bananas(84, 4.5); for (let i = 0; i < 5; i++) this.tumble(i % 2 ? 'box_b' : 'box_a', 90 + (i % 3) * 0.92, i > 2 ? 0.82 : 0, rand(-0.2, 0.2), { mass: 0.15, turn: rand(-0.3, 0.3) })
    // ——— a photo that takes its time
    this.page(95, 0.85, 'lcp'); const ph = this.put('photo', 103, 0, -2.7), pics = [10, 22, 60, 0].map((n) => this.photo(n)); this.face(ph, 'print', pics[0], 1); let step = 0; const to = (i: number) => { if (i <= step) return; step = i; this.face(ph, 'print', pics[i], 1); G.sfx(i === 3 ? 'snap' : 'tap') }
    this.sharp = () => { this.after(0.6, () => to(1)); this.after(1.1, () => to(2)); this.after(1.75, () => { to(3); fx.burst('star', ph.position.x, 3, 14, { z: -2, vy: 4, spread: 5 }) }) }; this.at(100, () => this.sharp())
    // ——— careful
    const so = this.fall('sofa', 110.5, { lead: 9, top: seat, inset: 0.3, wall: false, sound: 'boing', plat: { bounce: 12, on: () => G.sfx('springs') } }), m2 = this.actor('moose', 110.5, 0, -0.35, { mode: 'sit', scale: 0.9, yaw: 0, hold: 'R' }, (m) => { m.x = so.o.position.x + 0.7; m.y = so.o.position.y + seat - 0.1; m.dir = 1 }); m2.mood('calm'); this.at(105, () => G.say('sign', { wait: 1 }))
    this.at(115.2, () => G.say('piano', { wait: 0.6 })); this.fall('piano', 121.5, { lead: 5.6, h: 15, sound: 'piano', land: () => { G.sfx('piano'); fx.burst('puff', this.x0 + 121.5, 0.5, 12, { spread: 5 }) } })
    // ——— A or B
    this.page(127, 0.85, 'ab'); let k = 0; for (const x of [131.5, 137.5, 143.5]) { const o = this.put('lever', x, 0, -1), arm = o.getObjectByName('arm'); let a = 0.7, goal = 0.7; if (arm) arm.rotation.z = a; this.at(x - 0.2, () => { goal = -0.7; G.sfx('lever'); this.flip(); if (k++ === 1) G.say('abab', { wait: 1.6 }); fx.burst('star', this.x0 + x, 1.5, 5, {}) }); this.tick((dt) => { a = damp(a, goal, 16, dt); if (arm) arm.rotation.z = a }) } this.block('box_a', 134.6, 0, 0); this.block('box_a', 140.6, 0, 0)
    // ——— by bathtub
    this.fall('bed', 149.5, { lead: 9, wall: false, inset: 0.25, floor: 'cloth', sound: 'boing', plat: { bounce: 14.6, on: () => { G.sfx('springs'); G.bark('whee') } } }); const T = this.block('truck', 157.2, 0, 0, { wall: true, floor: 'metal', inset: 0.15 }), th = this.world.size('truck').top ?? 3.4
    const tub = this.put('tub', 158.6, th, 0), top = this.world.size('tub').top ?? 1.1; let go = 0, v = 0, vy = 0; const tp = this.plat(157.4, 2.4, th + 0.5, 'metal', { birds: false }); this.tick((dt) => { if (!go && R.x > tub.position.x - 1.2 && R.x < tub.position.x + 1.3 && R.y > th - 0.2 && R.state !== 'caught') { go = 1; tp.live = false; R.mount({ x: () => tub.position.x - 0.1, y: () => tub.position.y + top + 0.3, pose: 'sit', vx: () => v }); G.sfx('slidemetal'); G.sfx('splash'); G.bark('whee') } if (go !== 1) return; v = min(13, v + dt * 14); tub.position.x += v * dt; const edge = tub.position.x > T.p.x1 + 0.4; if (edge) { vy -= 36 * dt; tub.position.y += vy * dt; if (tub.position.y < 0) { tub.position.y = 0; if (vy < -5) { G.sfx('splash'); G.sfx('crash', { v: 0.6 }); G.shake(0.7) } vy = -vy * 0.25; if (Math.abs(vy) < 1) vy = 0 } } tub.rotation.z = damp(tub.rotation.z, edge && tub.position.y > 0.4 ? -0.35 : 0.03 * sin(this.t * 17), 9, dt); if (Math.random() < dt * 22) fx.burst('drop', tub.position.x - 1, tub.position.y + 1, 1, { vx: -3, vy: 4 }); if (tub.position.x > this.x0 + 181) { go = 2; R.leap(8, 9) } })
    this.block('mailbox', 176, 0, -1.8, { wall: false, plat: { live: false } }); void clamp; void max; void ss; void sign
  }
  private flip = () => {}; private copy = () => {}; private sharp = () => {}
  /** The picture, in n big squares, or (0) as it is. */
  private photo(n: number) { return drawn('photo ' + n, 1024, 712, (c, w, h) => { const paint = (img?: HTMLImageElement) => { c.fillStyle = '#b9cfe0'; c.fillRect(0, 0, w, h); if (!img) return; if (!n) { c.drawImage(img, 0, 0, w, h); return } const s = document.createElement('canvas'); s.width = n; s.height = Math.round((n * h) / w); s.getContext('2d')!.drawImage(img, 0, 0, s.width, s.height); c.imageSmoothingEnabled = false; c.drawImage(s, 0, 0, w, h) }; paint(); const i = new Image(); i.onload = () => { paint(i); this.photo(n).needsUpdate = true }; i.src = url('art/photo.webp') }) }
  fact(id: string) { const G = this.go; if (id === 'search') G.say('search', { wait: 1.5 }); if (id === 'feed') { G.say('feed', { wait: 1 }); this.copy() } if (id === 'lcp') { G.say('lcp', { over: true }); this.sharp() } if (id === 'ab') G.say('ab', { wait: 1 }) }
}
export type { Actor }
