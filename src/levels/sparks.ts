// Sparks Lab: four apps, 150,000 installs, one mountain.
import * as THREE from 'three'
import { fx } from '../fx'
import { view } from '../gfx'
import { Level } from '../level'
import { drawn } from '../print'
import { faces, printed } from '../world'
import { clamp, cos, damp, max, min, PI, rand, sin, ss } from '../util'

const APP: [string, (c: CanvasRenderingContext2D) => void][] = [
  ['#c8262c', (c) => { c.fillStyle = '#ffd23d'; c.beginPath(); c.arc(128, 128, 78, 0, 7); c.fill(); c.strokeStyle = '#8a5a10'; c.lineWidth = 9; c.beginPath(); c.arc(128, 128, 46, 0, 7); c.stroke() }],
  ['#2c8a4b', (c) => { c.fillStyle = '#fff'; c.beginPath(); c.arc(128, 122, 84, 0.1, PI - 0.1); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 12; for (const x of [98, 128, 158]) { c.beginPath(); c.moveTo(x, 104); c.quadraticCurveTo(x + 16, 80, x, 54); c.stroke() } }],
  ['#2f6fdb', (c) => { c.strokeStyle = '#fff'; c.lineWidth = 22; c.beginPath(); c.moveTo(142, 40); c.lineTo(86, 138); c.lineTo(134, 138); c.lineTo(112, 216); c.stroke() }],
  ['#7a3fb0', (c) => { c.fillStyle = '#ffd83d'; c.beginPath(); for (let i = 0; i < 10; i++) { const a = (i / 10) * PI * 2 - PI / 2, r = i % 2 ? 38 : 88; c.lineTo(128 + cos(a) * r, 134 + sin(a) * r) } c.fill() }],
]
const app = (i: number) => drawn('app' + i, 256, 256, (c, w, h) => { c.fillStyle = APP[i][0]; c.fillRect(0, 0, w, h); APP[i][1](c) })
export class Sparks extends Level {
  len = 172; floor = 'snow' as const
  make() {
    const G = this.go, R = G.run, F = G.flock, TILT = 0.1
    this.tick((dt) => { view.roll = damp(view.roll, R.x > this.x0 + 2 && R.x < this.x1 - 9 ? TILT : 0, 1.6, dt) })
    this.block('rock_a', 10, 0, 0, { inset: 0.25 }); this.page(15, 0.85, 'apps')
    // ——— four apps
    const k = this.world.size('phone_big'); [22.5, 30, 37.5, 45].forEach((x, i) => { const b = this.fall('phone_big', x, { lead: 9.5, h: 12, y: [0.1, 0.9, 1.7, 0.9][i], wall: false, inset: 0.1, floor: 'metal', sound: 'clunk', plat: { step: true } }); this.face(b.o, 'screen', app(i), 1.1); void k }); this.bananas(38, 3.9)
    // ——— where do you see yourself
    const T = { x: 0, v: 0, on: false }, chair = this.put('chair', 50, 0, -1.7); const old = this.actor('tortoise', 50, 0, -1.6, { mode: 'sit', glasses: true, hold: 'R', scale: 1.2, yaw: 0.35 }, (a) => { a.x = chair.position.x; a.y = (this.world.size('chair').top ?? 1) }); old.mood('calm')
    this.hushed.push([33, 64]); this.at(40, () => G.say('five', { wait: 1.4 })) /* she asks from afar: her question is long, and the next page is close */; this.at(47, () => { T.on = true; G.loop('chairroll', 0.4) }); this.tick((dt) => { if (!T.on) return; const goal = R.x + (R.state === 'ride' ? 1.9 : 1.4); T.v = damp(T.v, (goal - chair.position.x) * 3 + R.vx, 5, dt); chair.position.x += T.v * dt; chair.rotation.y = 0.25 * sin(this.t * 1.3); if (chair.position.x > this.x0 + 138) { T.on = false; G.loop('chairroll', 0) } }); this.at(92, () => G.say('weakness', { wait: 2.5 }))
    this.block('rock_b', 55.6, 0, 0, { inset: 0.35 }); this.page(61, 0.85, 'installs')
    // ——— 150,000 of them, and a zither
    let table: THREE.Object3D | null = null; const inWay = new Set<THREE.Object3D>(), Z = this.put('guzheng', 68.5, 0, 0), zt = this.world.size('guzheng').top ?? 0.4; let go = 0, v = 0; this.tick((dt, t) => { if (!go && R.x > Z.position.x - 2.5 && R.x < Z.position.x + 1.6 && R.state !== 'caught') { go = 1; R.mount({ x: () => Z.position.x, y: () => Z.position.y + zt, pose: 'surf', vx: () => v, hop: () => G.sfx('guzheng', { v: 0.8, r: rand(0.9, 1.3) }) }); G.sfx('guzheng'); this.slide(); G.say('downhill', { wait: 1.5 }); R.a.face('joy', 1.4) } if (go !== 1) return; v = min(13.5, v + dt * 11); Z.position.x += v * dt; for (const o of inWay) if (Z.position.x + 1.9 > o.position.x) { inWay.delete(o); this.knock(o, v * 1.35, o === table ? 1.75 /* over the next sign, not through it */ : 1, o === table ? 5 : 0.8 /* its underside was never lit */); fx.burst('snow', o.position.x, 0.5, 8, { vx: 5, vy: 5, spread: 4 }) } /* nothing stops a zither */ Z.position.y = 0.05 + 0.05 * sin(t * 15); Z.rotation.z = 0.04 * sin(t * 9); if (Math.random() < dt * 26) fx.burst('snow', Z.position.x - 1.6, 0.2, 1, { vx: -3, vy: 3, spread: 2 }); if (Z.position.x > this.x0 + 146.2) { go = 2; G.sfx('gong'); G.shake(1.2); fx.burst('star', Z.position.x + 1.6, 2, 26, { spread: 8, vy: 5 }); R.leap(11, 7.5); wob = 9 } })
    // the phones: a wave behind him
    const src = this.world.piece('phone'), parts: THREE.Mesh[] = []; src.traverse((c) => { if ((c as THREE.Mesh).isMesh) parts.push(c as THREE.Mesh) }); src.updateMatrixWorld(true); const n = 260, M = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), E = new THREE.Euler(), one = new THREE.Vector3(1, 1, 1), scr = faces(src, 'screen').map((m) => m.geometry), herd = parts.map((p) => { const g = p.geometry.clone().applyMatrix4(p.matrixWorld), m = new THREE.InstancedMesh(g, scr.includes(p.geometry) ? printed(app(0), 1.1) : p.material, n); m.frustumCulled = false; m.count = 0; m.castShadow = false; this.root.add(m); return m }), bits = Array.from({ length: n }, (_, i) => ({ u: Math.random(), z: rand(-6, 2.6), r: rand(6.3), w: rand(3, 9), h: Math.random(), s: rand(0.8, 1.15), k: i }))
    let head = -99, amt = 0; this.tick((dt, t) => { if (go === 0 || amt < 0) return; const goal = R.x - (view.tall ? 1.1 : 2.2) - 0.8 * sin(t * 0.8); if (go === 1) { head = head < 0 ? R.x - 24 : head + (R.vx + (goal - head) * 1.1) * dt; amt = min(1, amt + dt) } else { head += 5 * dt; amt -= dt * 0.35 } const L = 22; bits.forEach((b, i) => { const u = (b.u + t * 0.045 * b.w) % 1, back = (1 - u) * L, x = head - back + 1.2 * sin(b.r), hgt = (3 * ss(0, 0.16, 1 - u) * (0.12 + 0.88 * b.h) + 0.15) * max(0, amt); P.set(x, hgt + 0.5 * Math.abs(sin(t * b.w + b.r)) * amt - (1 - amt) * 2, b.z); Q.setFromEuler(E.set(t * b.w * 0.5 + b.r, b.r, t * b.w * 0.8)); one.setScalar(b.s * 1.1); M.compose(P, Q, one); for (const h of herd) h.setMatrixAt(i, M) }); for (const h of herd) { h.count = n; h.instanceMatrix.needsUpdate = true } if (go === 1 && Math.random() < dt * 6) fx.burst('snow', head, 0.6, 2, { vx: 3, vy: 4, spread: 3, s: 1.4 }) })
    this.slide = () => { G.sfx('avalanche'); G.loop('snowslide', 0.6); G.loop('phones', 0.4); G.say('installs', { over: true }); G.shake(0.8); F.behind = 5 }
    const rock = (x: number) => { inWay.add(this.put('rock_a', x, 0, 0)); this.wall(x - 0.55, 1.1, 0, 0.95, { birds: false }) }, bar = (x: number) => { const o = this.put('sign', x, 0.75, -0.6); this.face(o, 'print', drawn('sign down', 512, 220, (c, w, h) => { c.fillStyle = '#e8d5ae'; c.fillRect(0, 0, w, h); c.fillStyle = '#3a2418'; c.font = '700 110px "DynaPuff Variable"'; c.fillText('DUCK', w / 2, h / 2 + 6) })); const w = this.wall(x - 0.6, 1.2, 1.5, 3.5, { birds: false, hit: () => { w.live = false; this.knock(o, 9, 0.8) } }) }
    rock(80); this.page(88, 2.75, 'band', true); bar(97); rock(105); this.bananas(111, 2.6); { inWay.add((table = this.put('table', 119, 0, 0))); table.traverse((c) => { const m = (c as THREE.Mesh).material as THREE.Material | undefined; if (m) m.side = THREE.DoubleSide }); /* it flies: one sees its cloth from below */ this.wall(118.2, 1.6, 0, 1.15, { birds: false }) } this.page(119.2, 2.9, 'food', true); bar(129); rock(136); this.at(139, () => G.say('brakes', { wait: 0.4 }))
    let wob = 0, a = 0; const gong = this.put('gong', 148.6, 0, 0), body = gong.getObjectByName('body'); this.tick((dt) => { wob += (-a * 90 - wob * 1.1) * dt; a += wob * dt; if (body) body.rotation.x = a * 0.5; if (go === 2 && G) { G.loop('snowslide', 0); G.loop('phones', 0) } })
    for (const x of [6, 19, 34, 52, 74, 101, 126, 158]) this.put('fir', x, 0, -4.4 - (x % 3) * 0.7); this.block('desk', 156.5, 0, -2.6, { wall: false, plat: { live: false } }); void clamp
  }
  private slide = () => {}
  fact(id: string) { if (id === 'apps') this.go.say('apps', { wait: 1.2 }) }
  leave() { view.roll = 0; this.go.loop('snowslide', 0); this.go.loop('phones', 0); this.go.loop('chairroll', 0); this.go.flock.behind = 3.4 }
}
