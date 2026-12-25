// Yahoo: four and a half years in the report mine.
import * as THREE from 'three'
import { Actor } from '../actor'
import { fx } from '../fx'
import { Level } from '../level'
import { phys } from '../phys'
import { HAND, sign, SERIF } from '../print'
import { zoo } from '../zoo'
import { damp, max, min, rand, sin } from '../util'

export class Yahoo extends Level {
  len = 196; floor = 'wood' as const
  make() {
    const G = this.go, R = G.run, F = G.flock
    // ——— ads for everybody
    const ad = (x: number, key: string, bg: string, ink: string, lines: string[], font = HAND) => { const o = this.put('billboard', x, 0, 0); this.face(o, 'print', sign(key, 768, 360, bg, ink, lines, font), 1); this.wall(x - 1.95, 3.9, 1.12, 3.05); this.yards.push({ x0: x - 2.2, x1: x + 2.2, z: 1.25 }) /* its posts are behind him while he slides under it */; return o }
    ad(13, 'ad1', '#5b1fa8', '#fff', ['YOUR AD', 'HERE']); this.block('cabinet', 19.5, 0, 0, { top: 1, wall: true, floor: 'metal' }).o.scale.y = 0.5; ad(26.5, 'ad2', '#ffd23d', '#2b1d17', ['HE SAW IT.', 'ONE CLICK!'], SERIF)
    // ——— one wagon that waits for everybody
    const clerk = this.actor('hippo', 34, 0, -2.4, { hold: 'R', yaw: 0.15 }); clerk.mood('sleepy'); this.page(32, 0.85, 'async'); this.block('cabinet', 37.4, 0, 0, { top: 1, floor: 'metal' }).o.scale.y = 0.5
    const wag = this.block('wagon', 43, 0, 0, { floor: 'wood', inset: 0.1, wall: true }); for (let i = 0; i < 3; i++) { const a = this.actor(i === 1 ? 'hippo' : 'moose', 41 + i * 2, wag.p.y, -0.55, { mode: 'sit', scale: i === 1 ? 0.8 : 0.7 }); a.mood('sleepy') }
    const sw = this.put('switch', 49, 0, -1.2), arm = sw.getObjectByName('arm'); let a = 0.6, goal = 0.6; if (arm) arm.rotation.z = a; this.tick((dt) => { a = damp(a, goal, 14, dt); if (arm) arm.rotation.z = a })
    // ten small ones that do not
    const carts: { o: THREE.Object3D; who?: Actor; t: number }[] = []; for (let i = 0; i < 7; i++) { const o = this.put('cart', 30, 0, -1.75); o.visible = false; carts.push({ o, t: 9 + i }); if (i % 2 === 0) { const w = this.actor('hippo', 30, 0, -1.75, { scale: 0.85, mode: 'sit' }, (q) => { q.x = o.position.x; q.y = o.visible ? 0.75 : -99 }); w.mood('joy') } }
    let split = false; this.go2 = () => { if (split) return; split = true; goal = -0.6; G.sfx('switch'); G.sfx('cartclack'); carts.forEach((c, i) => { this.after(i * 0.3, () => { c.o.position.x = R.x - 11; c.o.visible = true; c.t = 0; G.sfx('cartclack', { x: c.o.position.x }) }) }) }; this.at(48.6, () => this.go2()); this.tick((dt) => { for (const c of carts) if (c.o.visible) { c.t += dt; c.o.position.x += (15 + (c.t % 0.4)) * dt; c.o.position.y = 0.03 * Math.abs(sin(c.t * 19)); spinWheels(c.o, 15 * dt); if (c.o.position.x > R.x + 26) c.o.visible = false } })
    // ——— his own cart
    const X = 53, cart = this.put('cart', X, 0, 0), rim = this.world.size('cart').top ?? 0.55; let go = 0, v = 0, y = 0, vy = 0; this.tick((dt, t) => { if (!go && R.x > cart.position.x - 1.7 && R.x < cart.position.x + 1.2 && R.state !== 'caught') { go = 1; R.mount({ x: () => cart.position.x, y: () => y + rim, pose: 'stand', rim: 0.8, vx: () => v, hop: (k) => { if (k === 1) vy = 0 } }); G.sfx('cartclack'); G.say('half', { wait: 2.5 }) } if (go === 1) { v = min(11.5, v + dt * 9); cart.position.x += v * dt; G.loop('cartroll', 0.5, 0.8 + v * 0.03); const e = this.x0 + 117; if (cart.position.x > e) { go = 2; G.loop('cartroll', 0); R.leap(10.5, 9); G.sfx('crash', { v: 0.6 }); vy = 3 } } else if (go === 2) { vy -= 26 * dt; v = damp(v, 0, 1.5, dt); cart.position.x += v * dt; y = max(-9, y + vy * dt); cart.rotation.z -= dt * 4 } cart.position.y = y + (go === 1 ? 0.03 * Math.abs(sin(t * 17)) : 0); spinWheels(cart, v * dt) })
    const beam = (x: number) => { const o = this.put('billboard', x, 0.75, 0); this.face(o, 'print', sign('low', 768, 360, '#d9402f', '#fff', ['LOW', 'BRIDGE']), 1); this.wall(x - 0.7, 1.4, 1.62, 3.8, { birds: false }) }; this.at(58, () => G.hint('slide', 'duck')); this.at(66, () => G.hint('')); beam(66); this.bananas(73, 2.6); this.page(80, 2.7, 'cohort'); beam(105)
    ;[72.6, 97].forEach((x) => { const o = this.put('boulder_c', x, 0, 0); o.scale.setScalar(0.62); this.wall(x - 0.4, 0.8, 0, 0.75, { birds: false }) })
    // ——— tall ones, short ones, lampshades
    const gt = this.put('gate', 88.5, 0, -0.3), fl = gt.getObjectByName('flap'); zoo.need('shade'); const boss = this.actor('hippo', 90.6, 0, -2.5, { hold: 'R', yaw: -0.5 }); this.at(86, () => { G.sfx('gate'); G.say('cohort', { wait: 1.2 }); boss.thump(-2) }); this.tick((_d, t) => { if (fl) fl.rotation.z = 0.5 * sin(t * 6); for (const b of F.birds) if (b.i % 3 === 2 && b.x > gt.position.x && b.x < gt.position.x + 3 && b.i < 14) b.shade = true })
    // ——— up and to the right
    ;[[122.5, 1], [126, 2], [129.5, 3], [133, 4], [136.5, 5]].forEach(([x, i]) => this.block('pillar_' + i, x, 0, 0, { inset: -0.2, wall: true })); this.page(139.4, 4.9, 'anomaly'); this.bananas(133, 5)
    // ——— one of these is not a rock
    const kinds = ['boulder_a', 'boulder_c', 'boulder_b', 'boulder_c']; for (let i = 0; i < 7; i++) this.put(kinds[i % 4], 142 + i * 3.1, 0, -2.6 - (i % 2) * 0.8, i * 1.3); [[146, 'boulder_c'], [158.5, 'boulder_c']].forEach(([x, n]) => this.block(n as string, x as number, 0, 0, { inset: 0.25 }))
    const she = this.actor('hippo', 152.4, 0.42 /* on the rails */, 0, { mode: 'sit', perch: true, bow: 1.2, yaw: 1.2 }); she.mood('asleep'); const nose = this.plat(151.4, 2, 1.25, 'stone', { bounce: 10.5, on: () => this.wake() }); let up = false; this.wake = () => { if (up) return; up = true; nose.live = false; she.mode = 'stand'; she.y = 0; she.bow = 0; she.mood('angry'); she.thump(-3); G.sfx('wake'); G.say('mind', { wait: 1.8 }); fx.burst('puff', she.x, 0.5, 10, { spread: 4 }); she.z = -1.3 }; this.at(154.5, () => this.wake()); this.at(140, () => G.say('odd', { wait: 0.6 }))
    if (phys.ready) for (let i = 0; i < 4; i++) this.tumble('boulder_c', 162.5 + i * 1.9, 0, rand(-0.5, 0.5), { ball: true, mass: 0.3, bounce: 0.2, sound: 'boulder' })
    // ——— and out
    const P = this.put('plunger', 173, 0, 0), h = P.getObjectByName('handle'); let boom = false; this.plat(172.5, 1, this.world.size('plunger').top ?? 1.1, 'wood', { birds: false }); this.wall(172.5, 0.4, 0, 0.9, { birds: false }); this.tick((dt) => { if (!boom && R.x > this.x0 + 172.4 && R.state !== 'caught') { boom = true; G.sfx('button'); G.sfx('crash'); G.sfx('rumble'); G.shake(1); R.a.face('scream', 1.6); G.bark('whee'); fx.burst('sheet', R.x - 2, 1, 40, { vx: 5, vy: 9, spread: 7 }); fx.burst('puff', R.x - 1, 0.8, 22, { z: -1.2, vx: 3, vy: 5, spread: 7, s: 1.8 }); R.fire(this.x0 + 192, 0.1, 5, 1.6, { spin: true }); for (let k = 0; k < min(6, F.shown); k++) F.slip(F.birds[k], 1.8) } if (h && boom) h.position.y = damp(h.position.y, 0.7, 20, dt) })
  }
  private go2 = () => {}; private wake = () => {}
  fact(id: string) { const G = this.go; if (id === 'async') { G.say('async', { over: true }); this.go2() } if (id === 'anomaly') G.sfx('ticks', { v: 0.5 }) }
  leave() { for (const b of this.go.flock.birds) b.shade = false }
}
function spinWheels(o: THREE.Object3D, d: number) { for (let i = 0; i < 4; i++) { const w = o.getObjectByName('w' + i); if (w) w.rotation.z -= d / 0.35 } }
