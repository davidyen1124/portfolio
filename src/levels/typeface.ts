// Typeface: a printing hall that eats weight. Bundles are pressed flat, builds are fired, letters come from the ceiling.
import type * as THREE from 'three'
import { fx } from '../fx'
import { Level } from '../level'
import { Loose, phys } from '../phys'
import { drawn, HAND, PLAIN } from '../print'
import { clamp, damp, rand, sin, ss } from '../util'

export class Typeface extends Level {
  len = 214; floor = 'wood' as const
  make() {
    const G = this.go, R = G.run, F = G.flock
    // ——— goats eat what is printed
    const eat = this.actor('goat', 9, 0, -2.2, { yaw: -0.2, hold: '' }, (a, _d, t) => { a.bow = 0.25 + 0.12 * sin(t * 9) }); eat.mood('happy'); this.at(4, () => { G.say('paper', { wait: 1.5 }); G.sfx('chew'); fx.burst('sheet', eat.x, 1.1, 4, { z: -1.9, vy: 2 }) })
    this.block('drum', 13.5, 0, 0, { floor: 'metal' }); this.page(18, 0.85, 'js')
    // ——— 65 % off
    const P = this.put('press', 28, 0), ram = P.getObjectByName('ram')!, y0 = ram.position.y; let hit = 0, went = false; const bale = this.put('bale', 28.2, 0, -2.4); this.face(bale, 'print', drawn('js', 256, 256, (c, w, h) => { c.fillStyle = '#d9b98a'; c.fillRect(0, 0, w, h); c.fillStyle = '#2b1d17'; c.font = `800 150px ${PLAIN}`; c.fillText('JS', w / 2, h / 2 + 8) }))
    this.tick((dt, t) => { const x = this.x0 + 28; if (!went && R.x > x - 0.35) { went = true; hit = 0.001; R.vy = -20; R.y = Math.max(0, Math.min(R.y, 0.3)); R.squash(2.7); G.sfx('press'); G.shake(1); fx.burst('steam', x - 1.8, 0.6, 7, { vx: -2 }); fx.burst('steam', x + 1.8, 0.6, 7, { vx: 2 }); G.say('js', { over: true }); F.stopAt = x + 4.2; F.gap = Math.max(F.gap, 2.6) } if (hit) { hit += dt; const u = hit < 0.09 ? hit / 0.09 : 1 - ss(0.25, 1.1, hit); ram.position.y = y0 - (y0 - 0.36) * u; bale.scale.y = hit < 0.09 ? 1 - 0.65 * (hit / 0.09) : 0.35 } else ram.position.y = y0 + 0.05 * sin(t * 2) })
    const S = 36.5; this.put('slot', S, 0); this.wall(S - 1.45, 2.9, 0.62, 6, { birds: false }); let jam = 0; this.tick((dt) => { if (F.stopAt === this.x0 + 32.2) { if (F.lead().x > this.x0 + 31.2) { if (!jam) { G.sfx('crash'); G.sfx('pile'); G.shake(0.5) } jam += dt; if (Math.random() < dt * 5) F.slip(F.birds[(Math.random() * Math.min(6, F.shown)) | 0], 0.7) } if (jam > 1.5) { F.stopAt = Infinity; F.press = [this.x0 + S - 2.6, this.x0 + S + 1.9] } } })
    this.at(60, () => { F.press = null; for (const b of F.birds) b.a.flat = 1 })
    // ——— sixty minutes, two seconds
    this.page(47, 0.85, 'build'); const belts = [52.5, 57.5].map((x) => this.put('belt', x, 0)), way = this.plat(50, 10, this.world.size('belt').top ?? 1, 'cloth'), front = this.wall(50, 0.4, 0, 0.9); void front; way.vx = -3.7; const clock = this.put('clock', 55, 2.9, -2.6), H = clock.getObjectByName('hour')!, M = clock.getObjectByName('minute')!; let turn = 0.5, fired = false
    const skins = belts.flatMap((b) => { const a: THREE.Object3D[] = []; b.traverse((o) => { if (o.name === 'belt') a.push(o) }); return a }); void skins
    this.at(50.5, () => { G.say('hour', { wait: 0.8 }); G.sfx('tick') })
    const knob = this.put('button', 59.4, this.world.size('belt').top ?? 1, -0.9), kc = knob.getObjectByName('cap')
    this.tick((dt) => { turn = damp(turn, fired ? 40 : 0.5, 6, dt); M.rotation.z -= turn * dt; H.rotation.z -= (turn * dt) / 12; if (!fired && R.x > this.x0 + 58.6 && R.x < this.x0 + 63 && R.state !== 'caught') { fired = true; if (kc) kc.position.y -= 0.1; way.vx = 14; G.sfx('button'); G.sfx('ticks'); G.sfx('whoosh'); G.shake(0.9); G.say('twosec', { over: true }); R.a.face('scream', 1.8); fx.burst('steam', R.x - 1, R.y + 0.6, 9, { vx: -5 }); R.fire(this.x0 + 84, 0.1, 3.2, 1.55, { spin: true, end: () => G.shake(0.5) }) } })
    // ——— shipped. shipped. shipped
    this.page(91, 0.85, 'releases'); let quick = false; this.fast = () => { quick = true }
    ;[98, 103.4, 108.8].forEach((x, i) => { this.block('drum', x - 2.6, 0, 0, { floor: 'metal' }); const o = this.put('stamp', x, 4.6, 0); let s = 0; this.tick((dt, t) => { const go = R.x > this.x0 + x + 1.4; if (go && !s) { s = 0.001 } if (s) { s += dt * (quick ? 2 : 1); const u = s % 1.1, y = u < 0.12 ? 4.6 * (1 - u / 0.12) ** 1 : u < 0.3 ? 0 : 4.6 * ss(0.3, 1.05, u); if (o.position.y > 0.3 && y <= 0.3) { G.sfx('stamp', { x: o.position.x }); G.shake(0.45); for (const b of F.birds) if (Math.abs(b.x - o.position.x) < 1.3 && b.y < 1.5) { b.a.flat = 0.3; b.a.flash('#d92c3a', 1); this.after(1.1, () => (b.a.flat = 1)) } } o.position.y = y } else o.position.y = 4.6 + 0.08 * sin(t * 2 + i) }) })
    // ——— eight letters
    this.block('drum', 114.6, 0, 0, { floor: 'metal' }); let x = 116.4; [...'TYPEFACE'].forEach((c, i) => { const w = this.world.size('L_' + c).size[0]; x += w / 2; const b = this.fall('L_' + c, x, { lead: i ? 7.4 : 9.5, h: 11, inset: 0.02, wall: true, sound: 'topple', dust: true }); const at = x; let loose = false; this.tick(() => { if (!loose && phys.ready && R.x > this.x0 + at + 4.6 && b.p.live) { loose = true; const [a, h, d] = this.world.size('L_' + c).size; const l = new Loose(b.o, [a / 2, h / 2, d / 2], { mass: 0.7 }); b.p.live = false; b.p.o = undefined; l.push(rand(-3.5, -1.5), 1.5, rand(-3.4, -1.2), 1.6); l.hit = (v) => G.sfx('topple', { v: clamp(v / 9), x: b.o.position.x }); this.loose.push(l) } }); x += w / 2 + 0.12 }); const end = x
    this.page(126.5, 5.55, 'hackathon', true); this.bananas(121, 4.1); this.page(end - 1.2, 3.4, 'canva')
    // ——— plugged in
    const pz = this.put('plug', end + 4.4, 0), pt = this.world.size('plug').top ?? 1.4, soc = end + 24; this.put('socket', soc + 1.6, 0, -2.2); const door = this.put('shutter', soc + 4.2, 0, -0.4), cur = door.getObjectByName('curtain'); let go = 0, v = 0, up = 0
    const pp = this.plat(end + 3.1, 2.6, pt, 'metal', { o: pz, birds: false }); this.tick((dt) => { if (!go && R.x > pz.position.x - 1.3 && R.x < pz.position.x + 1.6 && R.y < pt + 0.35 && R.y > pt - 0.9 && R.state !== 'caught') { go = 1; R.mount({ x: () => pz.position.x - 0.1, y: () => pt, pose: 'surf', vx: () => v }); G.say('canva', { over: true }); G.sfx('whoosh'); pp.live = false } if (go === 1) { v = Math.min(12, v + dt * 16); pz.position.x += v * dt; if (Math.random() < dt * 14) fx.burst('star', pz.position.x - 1.5, 0.3, 1, { vx: -4 }); if (pz.position.x > this.x0 + soc - 0.6) { go = 2; pz.position.x = this.x0 + soc - 0.6; G.sfx('plugin'); G.sfx('shutter'); G.shake(0.9); fx.burst('star', pz.position.x + 1.6, 1, 22, { vy: 5, spread: 6 }); R.leap(8.6, 9.5) } } if (go === 2) { up = Math.min(1, up + dt * 3.4); if (cur) cur.position.y = up * 4 } })
    // ——— everybody edits at once
    const C = end + 34; this.page(C, 0.85, 'canvas'); const cursor = (n: string, hex: string) => { const o = this.put('cursor', C + 4, 7, 0.9); o.traverse((m) => { const q = (m as THREE.Mesh).material as THREE.ShaderMaterial | undefined; if (q?.uniforms?.uCol) { const k = q.clone(); for (const [u, w] of Object.entries(q.uniforms)) if ((w.value as THREE.Texture)?.isTexture) k.uniforms[u].value = w.value; k.uniforms.uCol.value.set(hex); (m as THREE.Mesh).material = k } }); const t = this.tag(n, hex); t.position.set(0.75, 0.1, 0.2); o.add(t); return o }
    ;[C + 7, C + 9.4, C + 11.8].forEach((q) => this.spikes(q, true)); const jobs = [['Janet', '#ff5a8a'], ['Gary', '#2f9bff'], ['Priya', '#23b26b']].map(([n, h], i) => { const o = cursor(n, h), b = this.block('block', C + 7 + i * 2.5, 1.0 + i * 0.45, 0, { wall: false, inset: 0, top: 0.8 }), tx = b.o.position.x, ty = b.o.position.y; b.o.position.set(tx + 5 - i, 9 + i, 0); b.p.live = false; let s = 0; b.p.on = () => G.sfx('click'); this.tick((dt, t) => { if (s > 0) { s += dt; const u = ss(0, 1, clamp(s / 0.6)); b.o.position.x = tx + (5 - i) * (1 - u); b.o.position.y = ty + (8 - i * 0.4) * (1 - u) + (u >= 1 ? 0.03 * sin(t * 3 + i) : 0); b.p.live = u > 0.8 } o.position.set(b.o.position.x + 0.5 + 0.1 * sin(t * 3 + i), b.o.position.y + 0.1 + 0.08 * sin(t * 4 + i * 2), 0.95) }); return () => { if (!s) { s = 0.001; G.sfx('click') } } })
    this.edit = () => jobs.forEach((j, i) => this.after(i * 0.16, j)); this.at(C + 1.4, () => this.edit()); const mine = this.actor('goat', C + 15, 0, -2.3); this.at(C + 8, () => G.say('moveit', { wait: 1 })); this.at(C + 12, () => { mine.face('angry', 3); G.say('mybox', { wait: 1.4 }) })
    let took = false; this.at(C + 13, () => { const b = F.birds[2]; if (took || F.shown < 3) return; took = true; b.state = 'free'; b.a.mode = 'air'; b.a.face('shock', 3); const o = cursor('You', '#ffb020'); o.position.set(b.x + 0.4, b.y + 2, 1); let y = b.y; this.over(1.7, () => { y += 0.09; b.y = y; b.x += 0.02; b.a.speed = 0; o.position.set(b.x + 0.5, b.y + 2.1, 1) }, () => { b.state = 'run'; b.x -= 9; this.root.remove(o) }) })
    // ——— only when needed
    const D = C + 19; this.page(D, 0.85, 'sockets'); [D + 5, D + 7.4, D + 9.8, D + 12.2].forEach((q) => this.spikes(q, false)); this.bananas(D + 16, 0.9); this.len = Math.round(D + 20)
    void HAND
  }
  private teeth: { t: THREE.Object3D; y: number; x: number; calm: boolean; k: number; w: { live: boolean } }[] = []
  private spikes(x: number, stay: boolean) { const o = this.put('spikes', x, 0), t = o.getObjectByName('teeth')!, w = this.wall(x - 1, 2, 0, 0.66, { birds: false, over: stay ? 8.5 : 6 }), q = { t, y: t.position.y, x: o.position.x, calm: false, k: 1, w }; if (!stay) this.teeth.push(q); this.tick((dt, u) => { q.k = damp(q.k, q.calm ? 0 : 1, 14, dt); t.position.y = q.y - 0.9 * (1 - q.k) + (q.calm ? 0 : 0.05 * Math.sign(sin(u * 11 + x))); w.live = q.k > 0.4 }); return q }
  private fast = () => {}; private edit = () => {}
  /** A name tag for a cursor. */
  private tag(n: string, hex: string) { const o = this.world.piece('sheet'); o.scale.setScalar(0.001); void o; return this.card(drawn('tag ' + n, 256, 72, (c, w, h) => { c.fillStyle = hex; c.beginPath(); c.roundRect(0, 0, w, h, 20); c.fill(); c.fillStyle = '#fff'; c.font = `700 40px ${PLAIN}`; c.fillText(n, w / 2, h / 2 + 2) }), 1.1, 0.31) }
  fact(id: string) {
    const G = this.go; if (id === 'releases') { G.say('releases', { wait: 1 }); this.fast() } if (id === 'canvas') { G.say('canvas', { wait: 1 }); this.edit() } if (id === 'sockets') { G.say('sockets', { wait: 1.5 }); G.sfx('spikes'); G.sfx('buttonup'); this.teeth.forEach((q, i) => this.after(i * 0.12, () => { q.calm = true; fx.burst('confetti', q.x, 0.3, 14, { vy: 5 }) })) }
  }
  leave() { this.go.flock.press = null; this.go.flock.stopAt = Infinity }
}
