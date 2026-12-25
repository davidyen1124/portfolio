// Dcard: a forest full of students who should be asleep.
import * as THREE from 'three'
import { Crowd } from '../crowd'
import { fx } from '../fx'
import { Level } from '../level'
import { damp, max, min, rand, sin, ss, clamp, abs } from '../util'

export class Dcard extends Level {
  len = 176; ground = null; floor = 'grass' as const; depth = -6.5
  /** Something to walk on, with its left end at x and its upper side at y. Rock and leaves reach further than feet do. */
  private lie(n: string, x: number, y: number, floor: 'grass' | 'wood') { const k = this.world.size(n), l = k.points?.left?.[0] ?? -k.size[0] / 2, r = k.points?.right?.[0] ?? k.size[0] / 2; this.put(n, x - l, y - (k.top ?? 0)); this.plat(x - 0.1, r - l + 0.2, y, floor); return x + r - l }
  private ledge(n: 'ledge_a' | 'ledge_b', x: number, y: number) { return this.lie(n, x, y, 'grass') }
  private branch(n: string, x: number, y: number) { return this.lie(n, x, y, 'wood') }
  private owl(x: number, y: number, z: number, m: string, f?: Parameters<Level['actor']>[5]) { const a = this.actor('owl', x, y, z, { scale: rand(0.95, 1.25), hold: 'R', yaw: rand(-0.5, 0.4) }, f); a.mood(m as 'calm'); return a }
  make() {
    const G = this.go, R = G.run, F = G.flock
    this.ledge('ledge_a', 0, 0); const o1 = this.owl(8, 0, -1.7, 'sleepy'); this.at(4, () => { G.say('who', { wait: 1.5 }); o1.thump(-2); G.sfx('hoot') }); this.branch('branch_b', 11.2, 0.4); this.owl(13.6, 0.4, -0.5, 'calm'); this.page(17.6, 1.6, 'growth'); this.branch('branch_a', 17, 0.8)
    // ——— the rope bridge
    const A = 24.6, B = 52, y0 = 0.5, n = Math.floor((B - A) / 0.4); let load = 0, dip = 0, dx = A + 5; const planks: THREE.Object3D[] = [], at = (x: number) => y0 - 1.05 * (1 - ((x - (A + B) / 2) / ((B - A) / 2)) ** 2) * (1 + load * 0.35) - dip * Math.exp(-(((x - dx) / 3.2) ** 2))
    this.put('post', A - 0.2, y0, 0.95); this.put('post', A - 0.2, y0, -0.95); this.put('post', B + 0.2, y0, 0.95); this.put('post', B + 0.2, y0, -0.95); for (let i = 0; i <= n; i++) planks.push(this.put('plank', A + (i / n) * (B - A), 0, 0))
    const N = 9, deck = Array.from({ length: N }, (_, i) => this.plat(A + ((B - A) * i) / N, (B - A) / N + 0.02, 0, 'wood')), rope = [0.98, -0.98].map((z) => { const g = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(90), 3)); const l = new THREE.Line(g, new THREE.LineBasicMaterial({ color: '#c9b48a' })); l.frustumCulled = false; this.root.add(l); return { g, z } })
    this.tick((dt, t) => { const on = R.x > this.x0 + A && R.x < this.x0 + B && R.grounded; dip = damp(dip, on ? 0.34 : 0, on ? 9 : 4, dt); if (on) dx = R.x - this.x0; const w = (x: number) => at(x) + 0.05 * sin(t * 2.2 + x * 0.6) * (1 + load); if (abs(R.x - this.x0 - 38) > 34) return; planks.forEach((p, i) => { const x = A + (i / n) * (B - A); p.position.y = w(x) - 0.07; p.rotation.z = Math.atan2(w(x + 0.2) - w(x - 0.2), 0.4) }); deck.forEach((p, i) => { const a = A + ((B - A) * i) / N, b = a + (B - A) / N; p.y = w(a); p.y1 = w(b) }); for (const r of rope) { const a = r.g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < 30; i++) { const x = A + (i / 29) * (B - A); a.setXYZ(i, this.x0 + x, w(x) + 1.35 - 0.25 * sin((i / 29) * 3.14), r.z) } a.needsUpdate = true } })
    const few = Array.from({ length: 5 }, (_, i) => this.owl(A + 3 + i * 5, 0, -0.75, ['calm', 'sleepy', 'happy', 'calm', 'shock'][i], (a) => { a.y = at(a.x - this.x0) })); void few
    const all = new Crowd(170, 'owl', (i) => { const r = i % 4, k = (i / 4) | 0; return [this.x0 + A + 0.8 + k * 0.64 + rand(-0.2, 0.2), -0.35 + r * 0.62, -1.05 - r * 0.45, rand(0.8, 1.05)] }); all.count = 0; all.mesh.position.y = 9; this.root.add(all.mesh); let came = false; this.crowd = () => { if (came) return; came = true; let v = 0, y = 9; G.sfx('hoot'); all.count = 170; const f = (dt: number) => { if (!came || y <= 0) return; v += 30 * dt; y = max(0, y - v * dt); all.mesh.position.y = y; if (y <= 0) { load = 1; G.shake(0.8); G.sfx('bridge'); G.sfx('hoot'); fx.burst('dark', R.x + 2, 1.5, 12, { z: -1, spread: 6 }); G.say('threethousand', { over: true }) } }; this.tick(f) }; this.at(33, () => this.crowd())
    this.at(22, () => G.say('threehundred', { wait: 1.2 })); this.bananas(47, 1)
    // ——— one little window
    this.ledge('ledge_b', B + 0.4, 0.5); this.page(56.6, 1.3, 'modal'); this.ledge('ledge_a', 60.6, 0.5); const pane = this.put('pane', 63, 9, 0.1); this.world.bright(pane, 2.6); let st = 0, v = 0; const X = this.x0 + 63; const knock: number[] = []
    this.tick((dt) => { if (this.speed < 6 && R.x > X + 4.2) this.speed = 6.4; if (!st && R.x > X - 1.9) { st = 1; G.say('modal', { wait: 0.6 }) } if (st === 1) { v += 62 * dt; pane.position.y -= v * dt; F.stopAt = X - 1.1; if (pane.position.y <= 0.5) { pane.position.y = 0.5; st = 2; this.speed = 3.6; fx.burst('star', X, 3.4, 8, { spread: 4 });  G.sfx('glass'); G.sfx('clunk'); G.shake(0.6); this.after(0.5, () => G.say('thex', { wait: 1.5 })); this.after(3.1, () => { st = 3; G.sfx('click'); F.stopAt = Infinity }) } } if (st === 2) { for (let k = 0; k < min(6, F.shown); k++) if (Math.random() < dt * 2.4) { F.birds[k].a.thump(3); knock.push(k); G.sfx('glass', { v: 0.12, r: 1.6, x: X }) } } if (st === 3 && pane.position.y > -14) { v += 20 * dt; pane.position.y -= v * dt * 0.6; pane.rotation.x -= dt } })
    // ——— a second
    this.branch('branch_b', 71.6, 1.2); this.page(74.8, 2.4, 'second'); this.ledge('ledge_b', 78, 0.9); const W = this.put('watch', 81.4, 0.9, -0.9), hand = W.getObjectByName('second'), mh = W.getObjectByName('minute'); let jump = false; this.tick((dt, t) => { if (hand) hand.rotation.z = -Math.floor(t) * 0.105 - 0.1 * ss(0.85, 1, t % 1); if (mh) mh.rotation.z -= dt * 0.02; if (!jump && R.x > this.x0 + 81.3 && R.state !== 'caught' && R.state !== 'fired') { jump = true; G.sfx('ticks'); G.sfx('whoosh'); G.say('second', { over: true }); R.a.flash('#ffffff', 1); fx.burst('star', R.x, R.y + 1, 16, { vx: 3, spread: 6 }); R.fire(this.x0 + 90.5, 1.0, 0.9, 0.24, { end: () => { G.shake(0.4); F.gap += 3 } }); R.a.flash('#fff6c0', 1) } })
    this.ledge('ledge_b', 88, 1)
    // ——— lanterns
    const lan = (x: number, y: number) => { const p = this.world.size('lantern').points?.ring ?? [0, -2.4, 0], o = this.put('lantern', x, y - p[1], 0); this.hook(x, y, undefined, (a) => { o.rotation.z = a }); this.tick((dt, t) => { if (R.state !== 'swing') o.rotation.z = damp(o.rotation.z, 0.06 * sin(t * 1.3 + x), 1.5, dt) }) }; lan(97.4, 4.6); lan(102.6, 5); lan(107.8, 4.7); this.bananas(105.2, 5.4)
    // ——— three zones
    this.ledge('ledge_a', 111.6, 0.6); this.page(114.4, 1.4, 'push'); [[119.2, 0.6], [124.4, 0.9], [129.6, 1.2]].forEach(([x, y], i) => { if (i) this.ledge('ledge_b', x - 3.1, y); const o = this.put('bell', x, y, -1.5), b = o.getObjectByName('body'); let a = 0, w = 0, rung = false; this.tick((dt) => { w += (-a * 60 - w * 1.6) * dt; a += w * dt; if (b) b.rotation.z = a; if (!rung && this.pushed && R.x > this.x0 + x - 0.4) { rung = true; w = 5; G.sfx('bell' + (i + 1)); G.sfx('notify', { r: 1 + i * 0.2 }); fx.burst('star', this.x0 + x, y + 2, 12, { spread: 5 }); for (const q of guests[i]) { q.face('joy', 4); q.thump(-4); q.mode = 'dance' } } }); const guests = this.zones; guests[i] = [this.owl(x - 1.8, y, -2, 'sleepy'), this.owl(x + 1.7, y, -1.9, 'asleep')] })
    // ——— the library
    const nest = this.world.size('nest'); this.branch('branch_a', 134.1, 0.6); this.put('nest', 136.6, 0.6, -1.15); const st2 = this.owl(136.8, 0.6 + (nest.top ?? 1.4), -1.05, 'angry'); this.at(130.5, () => { G.say('exam', { wait: 1.4 }); st2.face('shout', 2) })
    for (const [x, y] of [[141.6, 0.4], [146.7, 0.9]]) { this.branch('branch_b', x - 2, y); const o = this.put('mushroom', x, y - 0.05, 0), X = this.x0 + x; let s = 0, wait = 0; this.tick((dt) => { wait -= dt; s = damp(s, 0, 5, dt); o.scale.y = 1 - 0.45 * s * Math.cos(s * 9); if (wait < 0 && abs(R.x - X) < 0.75 && R.y > y - 0.1 && R.y < y + 1.15 && R.vy <= 0.1 && (R.grounded || R.state === 'air')) { wait = 0.7; s = 1; R.toss(13.2, 9); G.sfx('boing'); G.bark('whee') } }) }
    this.at(140, () => G.say('who2', { wait: 1 })); this.branch('branch_c', 150, 1.6); this.owl(155, 1.6, -0.5, 'calm'); this.bananas(153, 2.7); this.branch('branch_a', 159, 0.8); this.ledge('ledge_a', 166, 0); void clamp
  }
  private zones: ReturnType<Dcard['owl']>[][] = []; private pushed = false; private crowd = () => {}
  fact(id: string) { const G = this.go; if (id === 'push') { G.say('push', { wait: 1 }); this.pushed = true } if (id === 'growth') this.at(33 - 0, () => this.crowd()) }
  leave() { this.go.flock.stopAt = Infinity }
}
