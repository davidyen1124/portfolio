// Zoom: a meeting. The boxes of a video call hang between the roofs, and he runs right through it.
import type * as THREE from 'three'
import { faces } from '../world'
import { fx } from '../fx'
import { Level } from '../level'
import { drawn, plate, PLAIN } from '../print'
import type { Runner } from '../runner'
import { sound } from '../sound'
import { clamp, damp, lerp, rand, sin, ss } from '../util'

/** Behind everybody on a call: a wall in the colour they chose. */
const wall = (k: string, a: string, b: string, what: 'shelf' | 'plain' | 'window' | 'beach' = 'plain') => drawn('wall ' + k, 512, 316, (c, w, h) => {
  const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.fillRect(0, 0, w, h)
  if (what === 'shelf') for (let y = 0; y < 3; y++) { c.fillStyle = '#0003'; c.fillRect(300, 60 + y * 78, 190, 10); for (let x = 0; x < 9; x++) { c.fillStyle = ['#c9543f', '#e2b13c', '#3f7f8f', '#efe6d6', '#57456b'][(x * 3 + y) % 5]; const t = 36 + ((x * 7 + y * 5) % 20); c.fillRect(306 + x * 20, 60 + y * 78 - t, 15, t) } }
  if (what === 'window') { c.fillStyle = '#eaf4ff'; c.fillRect(310, 30, 160, 150); c.strokeStyle = '#8b7763'; c.lineWidth = 10; c.strokeRect(310, 30, 160, 150); c.beginPath(); c.moveTo(390, 30); c.lineTo(390, 180); c.stroke() }
  if (what === 'beach') { c.fillStyle = '#7fd0ea'; c.fillRect(0, 0, w, h); c.fillStyle = '#2b9fc0'; c.fillRect(0, 150, w, 70); c.fillStyle = '#f3dca0'; c.fillRect(0, 215, w, 110); c.fillStyle = '#ffe97a'; c.beginPath(); c.arc(410, 70, 36, 0, 7); c.fill() }
})
const page = () => drawn('browser', 1024, 640, (c, w, h) => { c.fillStyle = '#f7f8fb'; c.fillRect(0, 0, w, h); c.fillStyle = '#e3e6ee'; c.fillRect(0, 0, w, 66); c.fillStyle = '#fff'; c.beginPath(); c.roundRect(190, 14, 640, 38, 19); c.fill(); c.fillStyle = '#6b7386'; c.font = `500 24px ${PLAIN}`; c.textAlign = 'left'; c.fillText('somebody-elses-app.com', 216, 34); c.fillStyle = '#232a3d'; c.font = `800 50px ${PLAIN}`; c.fillText('Your app', 44, 116); c.fillStyle = '#c9cfdd'; for (let i = 0; i < 9; i++) c.fillRect(44, 176 + i * 48, i % 3 === 2 ? 110 : 170, 16); for (let i = 0; i < 6; i++) c.fillRect(818, 176 + i * 72, 160, 44) })
export class Zoom extends Level {
  len = 160; ground = null; floor = 'stone' as const; depth = -6
  /** A box with somebody in it: its upper edge is a step. */
  private call(x: number, top: number, name: string, back: THREE.Texture, kind?: string, o: { scale?: number; z?: number; y?: number; line?: string; face?: string; flip?: boolean } = {}) {
    const b = this.floaty(this.block('box', x + 1.7, top - 2.1, 0, { top: 2.1, wall: false, inset: 0, floor: 'metal' })); this.face(b.o, 'print_back', back, 0.95); for (const m of faces(b.o, 'print_back')) m.position.z += 0.24; this.face(b.o, 'print_name', plate(name))
    if (kind) { const s = o.scale ?? 1, a = this.actor(kind, x + 1.6, 0, 0, { scale: s, yaw: -0.15 }, (q, _d, t) => { q.y = b.o.position.y + (o.y ?? 0.1); q.z = (o.z ?? -0.15) + 0.03 * sin(t); if (sound.speaking?.id === o.line) q.talk(0.1); if (o.flip) q.spin = Math.PI }); a.mood((o.face ?? 'calm') as 'calm'); if (o.line) this.at(x - 4.5, () => { this.go.say(o.line!, { wait: 1.2 }) }) ; return { ...b, a } }
    return { ...b, a: null }
  }
  make() {
    const roof = (n: 'roof_a' | 'roof_b' | 'roof_c', x: number, y: number) => { const w = this.world.size(n).size[0]; this.put(n, x + w / 2, y); this.plat(x, w, y); return x + w }
    roof('roof_a', 0, 0); this.at(5.5, () => this.go.hint('jump', 'jump')); this.at(13.4, () => this.go.hint('')); roof('roof_b', 13, 0); this.page(18.3, 0.75, 'meeting')
    // ——— the meeting
    this.call(23, 0.7, 'Gary', wall('a', '#e7b75e', '#b9743c', 'shelf'), 'goat', { scale: 1.05, y: 0.12, line: 'mute', face: 'shout' })
    this.call(28.6, 1.5, 'Maurice', wall('b', '#7aa0a8', '#3f5f6e', 'window'), 'moose', { scale: 0.72, y: 0.1, line: 'screen', face: 'calm' })
    this.call(34.2, 2.2, 'Linda (accounting)', wall('c', '#b8a2d4', '#7a5fa0'), 'hippo', { scale: 1.45, y: -0.95, z: 0.25, line: 'circle', face: 'sleepy' }); this.bananas(36, 3.6)
    // the web page on the roof across, with a hole in it
    const web = this.put('browser', 33.5, -1.6, -6.4), hole = this.world.size('browser').points?.hole ?? [0, 4.4, 0]; this.face(web, 'print', page(), 0.95)
    const guest = this.put('box', 22, 4, -6.3); this.face(guest, 'print_back', wall('d', '#7fd0ea', '#f3dca0', 'beach'), 0.95); for (const m of faces(guest, 'print_back')) m.position.z += 0.24; this.face(guest, 'print_name', plate('You, probably')); guest.visible = false
    const frog = this.actor('frog', 22, 0, -6.2, { scale: 1.5 }, (a) => { a.x = guest.position.x; a.y = guest.visible ? guest.position.y + 0.12 : -99 }); frog.mood('happy')
    this.embed = () => { guest.visible = true; const x0 = this.x0 + 15, x1 = this.x0 + 33.5 + hole[0], y1 = -1.6 + hole[1] - 1.05; this.over(1.5, (k) => { const u = k * k * (3 - 2 * k); guest.position.set(lerp(x0, x1, u), lerp(5.5, y1, u) + 1.6 * sin(u * 3.14), -6.4 + 0.45 * (1 - ss(0.86, 1, k)) + (hole[2] ?? 0)); guest.rotation.z = 0.5 * (1 - u) * sin(k * 9) }, () => { this.go.sfx('clunk', { x: x1 }); this.go.sfx('joinchime', { v: 0.8 }); this.go.shake(0.3); frog.mood('joy'); frog.mode = 'dance'; fx.burst('star', x1, y1 + 1.4, 10, { z: -5.8, vy: 4 }) }) }
    // ——— bring your own buttons
    roof('roof_a', 40, 0.6); this.put('tank', 48, 0.6, -4.2); this.page(43.6, 1.4, 'video')
    const steps: [string, number, number][] = [['btn_mic', 52.6, 0.7], ['btn_cam', 55.6, 1.5], ['btn_share', 58.7, 2.2]]
    const drops = steps.map(([n, x, y], i) => { const b = this.block(n, x, y, 0, { wall: false, inset: -0.15, floor: 'metal' }); b.o.position.y = y + 14; b.p.live = false; b.o.visible = false; let v = 0, on = false, s = 0; b.p.on = () => { this.go.sfx('button', { r: 1 + i * 0.12 }); s = -0.25 }; this.tick((dt, t) => { if (!on) return; if (b.o.position.y > y && !b.p.live) { v -= 40 * dt; b.o.position.y += v * dt; b.o.rotation.x += dt * 5; if (b.o.position.y <= y) { b.p.live = true; b.o.rotation.x = 0; s = -0.5; this.go.sfx('clunk', { r: 1.2, x: b.o.position.x }); this.go.shake(0.25) } } else { s = damp(s, 0, 9, dt); b.o.position.y = y + s + 0.05 * sin(t * 2 + i) } }); return () => { on = true; b.o.visible = true } })
    this.buttons = () => drops.forEach((d, i) => this.after(0.12 + i * 0.22, d)); this.at(49.5, () => this.buttons())
    // ——— mute them all
    roof('roof_b', 61.5, 1.7); { const m = this.block('mute', 66.2, 1.7, 0, { wall: false, inset: 0.1, floor: 'metal' }), cap = m.o.getObjectByName('cap'), y = cap?.position.y ?? 0; let s = 0; m.p.bounce = 15; m.p.on = () => { s = 1; this.go.sfx('button'); this.go.sfx('mute'); this.quiet() }; this.tick((dt) => { s = damp(s, 0, 5, dt); if (cap) cap.position.y = y - 0.22 * s }) }
    for (let i = 0; i < 3; i++) this.bananaArc(70 + i * 1.4, 5 + sin(i * 1.5) * 0.6, i)
    this.call(74, 2.4, 'Owen', wall('e', '#5d7f5f', '#2f4a38', 'shelf'), 'owl', { scale: 1.5, y: 0.1, line: 'hear', face: 'scared' })
    // ——— one bar of wifi
    roof('roof_c', 79.4, 1.3); const wifi = this.put('router', 83, 1.3, -2.4); this.at(85.6, () => { this.go.sfx('glitch'); this.go.flock.frozen = 1.7; this.go.say('onebar', { wait: 0.4 }); fx.burst('star', wifi.position.x, 3, 6, { z: -2 }) })
    this.crane(89, 5.1); this.crane(94.4, 5.3); this.bananas(91.8, 5.6)
    // ——— redacted
    roof('roof_b', 98.5, 1); this.page(102, 1.75, 'redacted'); roof('roof_a', 108.4, 1)
    const bars = [[112, 1.86], [116.4, 1.86]].map(([x, y], i) => { const o = this.put('bar', x, y + 12, 0), w = this.wall(x - 1.8, 3.6, y, y + 0.62, { o }); let v = 0, st = 0; w.live = false; this.tick((dt, t) => { if (st === 1) { v -= 50 * dt; o.position.y += v * dt; if (o.position.y <= y) { o.position.y = y; v = -v * 0.25; if (v < 1.5) { st = 2 } if (!w.live) { w.live = true; this.go.sfx('barfall', { x: o.position.x }); this.go.shake(0.5) } } } else if (st === 2) o.position.y = y + 0.03 * sin(t * 2 + i) }); return () => { if (!st) st = 1 } })
    this.black = () => bars.forEach((b, i) => this.after(0.1 + i * 0.35, b)); this.at(106, () => this.black()); this.at(108.6, () => this.go.hint('slide', 'slide')); this.at(115, () => this.go.hint(''))
    roof('roof_c', 121.4, 1.6)
    // ——— people with somewhere to be
    const stop = this.call(129.6, 2.1, 'Fred', wall('f', '#d98f6a', '#9a4a3a'), 'frog', { scale: 1.5, y: 0.1, line: 'hardstop', face: 'calm' }); let gone = 0; this.tick((dt) => { if (this.go.run.x > stop.p.x1 - 0.4) gone += dt * (4 + gone * 9); stop.shift = -gone; if (gone > 3) stop.p.live = false })
    this.call(135, 2.7, 'Kevin', wall('g', '#a9a39a', '#6d675f', 'window')); this.bananas(136.8, 4.2)
    roof('roof_a', 140.6, 1); { const b = this.block('btn_leave', 149, 1, 0, { wall: false, inset: 0, floor: 'metal' }); b.p.bounce = 13.5; b.p.on = () => { this.go.sfx('button'); this.go.sfx('boing'); this.go.bark('whee') } } roof('roof_b', 153.4, 0)
    void clamp; void rand
  }
  private embed = () => {}; private buttons = () => {}; private black = () => {}
  private bananaArc(x: number, y: number, i: number) { if (i === 1) this.bananas(x, y) }
  /** A crane's hook: his tail likes it. */
  private crane(x: number, y: number) { const p = this.world.size('hook').points?.hook ?? [0, -4.7, 0], o = this.put('hook', x, y - p[1], 0), h = this.hook(x, y, undefined, (a) => { o.rotation.z = a * 0.3 }); this.tick((dt, t) => { if (!this.go.run.grounded) return; o.rotation.z = damp(o.rotation.z, 0.03 * sin(t * 1.4 + x), 3, dt) }); return h }
  /** Beaks move, nothing comes out. */
  private quiet() { const F = this.go.flock; if (F.mute > 0) return; F.mute = 4.6; sound.muffle(true); this.after(4.2, () => { sound.muffle(false); F.mute = 0; this.go.sfx('buttonup'); this.go.say('dental', { over: true }) }) }
  leave() { sound.muffle(false) }
  fact(id: string) { if (id === 'meeting') { this.go.say('meeting', { wait: 1.5 }); this.embed() } if (id === 'video') { this.go.say('video', { wait: 1.5 }); this.buttons() } if (id === 'redacted') { this.go.say('redacted', { wait: 1.5 }); this.black() } }
}
export type { Runner }
