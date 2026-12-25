// Between two worlds he runs along his own résumé: one printed page as big as a house. The company's name stands on it in letters that jump
// when somebody runs past.
import * as THREE from 'three'
import { Font } from 'three/addons/loaders/FontLoader.js'
import { flat } from './paint'
import { base, scene } from './gfx'
import { paper } from './world'
import { view } from './gfx'
import { rest } from './warm'
import { Spring, abs, clamp, cos, max, min, PI, sin, url } from './util'

let fonts: Record<'serif' | 'puff', Font>
export async function loadType() { const j = await (await fetch(url('m/type.json'))).json(); fonts = { serif: new Font(j.serif), puff: new Font(j.puff) } }
export type Face = 'serif' | 'puff'
const wide = (c: string, f: Face, s: number) => ((fonts[f].data as unknown as { glyphs: Record<string, { ha: number }> }).glyphs[c]?.ha ?? 300) * s / 1000
export const measure = (t: string, f: Face, s: number) => [...t].reduce((a, c) => a + wide(c, f, s), 0)
const INK = new THREE.MeshBasicMaterial({ color: '#1b1820', toneMapped: false })
const flatShape = (t: string, f: Face, s: number) => new THREE.ShapeGeometry(fonts[f].generateShapes(t, s), 5)
const deepShape = (c: string, f: Face, s: number, deep: number) => { const g = new THREE.ExtrudeGeometry(fonts[f].generateShapes(c, s), { depth: deep, bevelEnabled: true, bevelSize: 0.022 * s * 0.5, bevelThickness: 0.03, bevelSegments: 1, curveSegments: 5 }); g.computeVertexNormals(); return g }
/** What was cut out ahead of time, until somebody sets it. */
const stock = new Map<string, THREE.BufferGeometry[]>(), taken = (t: string, f: Face, s: number, deep = 0) => stock.get([t, f, s, deep].join('|'))?.pop()
/** Cuts letters out before they are needed, one piece per picture: all of a page's at once stopped the game. deep = 0: a line of flat print. */
export async function ahead(what: [t: string, f: Face, s: number, deep?: number][]) {
  stock.clear(); for (const [t, f, s, deep = 0] of what) { await rest(); const k = [t, f, s, deep].join('|'), g = deep ? deepShape(t, f, s, deep) : flatShape(t, f, s); stock.set(k, [...(stock.get(k) ?? []), g]) }
}
/** A line of flat print. s = the size in metres; the baseline is y = 0, x starts at 0. */
export function print(t: string, f: Face, s: number, mat: THREE.Material = INK) { const m = new THREE.Mesh(taken(t, f, s) ?? flatShape(t, f, s), mat); m.frustumCulled = true; return m }
/** One letter with some thickness, drawn like everything drawn. */
export function letter(c: string, f: Face, s: number, hex: string, deep = 0.2) {
  const g = taken(c, f, s, deep) ?? deepShape(c, f, s, deep), o = new THREE.Group(), a = new THREE.Mesh(g, flat(hex)), b = new THREE.Mesh(g, flat('#1b1820', { ink: true })); a.castShadow = true; o.add(a, b); return o
}
export interface PageText { name: string; role: string; when: string; what: string; face?: Face; bars?: boolean }
export class PaperWay {
  root = new THREE.Group(); x0 = -999; private hops: { o: THREE.Object3D; s: Spring; x: number; y: number; r: Spring; up: boolean }[] = []; private text = new THREE.Group()
  constructor(public w = 30, private z = -3.3, top = 17, bend = 0.95) {
    const W = w, Z = z
    // one sheet, bent from the floor up the wall
    const P: [number, number][] = [[7.5, -0.0], [0, 0], [Z + bend, 0]]; for (let i = 1; i <= 12; i++) { const a = (i / 12) * (PI / 2); P.push([Z + bend - sin(a) * bend, bend - cos(a) * bend]) } P.push([Z, max(9, bend + 1)], [Z, top])
    const pos: number[] = [], nor: number[] = [], id: number[] = [], uv: number[] = []; P.forEach(([z, y], i) => { const a = P[max(0, i - 1)], b = P[min(P.length - 1, i + 1)], dz = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dz, dy); for (let k = 0; k <= 1; k++) { pos.push(k * W, y, z); nor.push(0, -dz / l, dy / l); uv.push(k * W * 0.25, (y - z) * 0.25) } })
    for (let i = 0; i < P.length - 1; i++) { const a = i * 2; id.push(a, a + 1, a + 2, a + 1, a + 3, a + 2) }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('uv1', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(id)
    const m = new THREE.Mesh(g, paper('#fbf8f0')); m.receiveShadow = true; m.frustumCulled = false
    const edge = (x: number) => { const e = new THREE.Mesh(g.clone().scale(0.0012, 1, 1).translate(x, 0.002, 0.004), new THREE.MeshBasicMaterial({ color: '#b9b0a0' })); e.frustumCulled = false; return e }
    const face = new THREE.Mesh(new THREE.BoxGeometry(W, 0.05, 0.03).translate(W / 2, -0.03, 7.5), new THREE.MeshBasicMaterial({ color: '#cfc8ba' })); this.root.add(m, edge(0), edge(W - 0.036), face, this.text); this.root.visible = false; this.root.name = 'page'; scene.add(this.root)
  }
  get x1() { return this.x0 + this.w }
  get mid() { return this.x0 + this.w / 2 }
  hide() { this.root.visible = false; this.x0 = -999 }
  drop() { scene.remove(this.root); this.root.traverse((o) => (o as THREE.Mesh).geometry?.dispose()) }
  private t: PageText | null = null; private asp = 0
  private todo: (() => void)[] = []
  /** The page for a company, at x0. later: it is far away, and its letters are cut out a few at a time, so that nothing stops. */
  put(x0: number, t: PageText, later = false) {
    const W = this.w, Z = this.z; this.t = t; this.asp = view.aspect
    this.x0 = x0; this.root.position.set(x0, 0, 0); this.root.visible = true; this.hops = []; for (const c of [...this.text.children]) { this.text.remove(c); c.traverse((o) => (o as THREE.Mesh).geometry?.dispose()) }
    const f = t.face ?? 'serif', s = min(3.1, 19.5 / measure(t.name, f, 1)), len = measure(t.name, f, s); let at = W / 2 - len / 2 + 0.2; const y = 2.75
    // on a wide screen there is less room above the ground: all of it gets smaller, so that the year and the line about the company can be read
    const tall = base(), gd = view.tall ? 0.3 : 0.235, see = tall * (1 - gd - (innerWidth < 1100 ? (view.tall ? 120 : 66) /* the counters */ / innerHeight : 0)), room = 3.2 + (see - 3.2) * (1 - Z / 13.5), top = view.tall ? 8.2 : 8.8, named = room / top > (view.tall ? 0.8 : 0.74), k = named ? min(1, room / top) : clamp(room / 6.9, 0.6, 1), ry0 = /[gjpqy]/.test(t.name) ? 1.3 : 1.72 // under the tail of a y. His name stands there when all of it fits
    this.text.scale.set(k, k, 1); this.text.position.set((W / 2) * (1 - k), max(0, (innerHeight < 421 ? 1.2 : 1.02) - ry0 * k), 0) // never down where the sheet bends
    this.todo = []; for (const c of t.name) { const w = wide(c, f, s), x = at; if (c !== ' ') this.todo.push(() => { const o = letter(c, f, s, '#22202b', 0.22); o.position.set(x, y, Z + 0.02); this.text.add(o); this.hops.push({ o, s: new Spring(0, 130, 7), r: new Spring(0, 90, 5), x: x0 + W / 2 + (x + w / 2 - W / 2) * k, y, up: false }) }); at += w }
    const add = (str: string, size: number, py: number, dx = 0) => { if (str) this.todo.push(() => { const m = print(str, 'serif', size), l = measure(str, 'serif', size); m.position.set(W / 2 - l / 2 + dx, py, Z + 0.015); this.text.add(m) }) }
    if (t.bars) { add(t.role, 0.62, ry0, 1.9); const b = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.6), INK); b.position.set(W / 2 - measure(t.role, 'serif', 0.62) / 2 - 0.2, 1.93, Z + 0.016); this.text.add(b) } else add(t.role, 0.62, ry0)
    add(t.when, 0.5, 6.25); add(t.what, 0.42, 5.5)
    // the thin rules of a résumé
    for (const ry of [6.1, 7]) { const r = new THREE.Mesh(new THREE.PlaneGeometry(23, 0.035), INK); r.position.set(W / 2, ry, Z + 0.012); this.text.add(r) }
    if (named) add('David Yen', view.tall ? 1.15 : 1.5, view.tall ? 7.3 : 7.4); if (room / 9.9 >= k) add('davidyen1124@gmail.com   ·   github.com/davidyen1124   ·   Sunnyvale, CA', 0.4, 9.2)
    if (!later) this.work(1e9)
  }
  private work(ms: number) { const t = performance.now(); while (this.todo.length && performance.now() - t < ms) this.todo.shift()!() }
  update(dt: number, x: number, vx: number) {
    if (!this.root.visible) return
    if (view.aspect !== this.asp && this.t) this.put(this.x0, this.t) // the phone was turned
    this.work(2.5)
    for (const h of this.hops) { if (!h.up && abs(x - h.x) < 0.9 && vx > 1) { h.up = true; h.s.v = 6.5; h.r.v = 4 * (h.o.id % 2 ? 1 : -1) } if (abs(x - h.x) > 3) h.up = false; h.s.to(0, dt); h.r.to(0, dt); h.o.position.y = h.y + clamp(h.s.x, -0.05, 0.24); h.o.rotation.z = clamp(h.r.x, -0.5, 0.5) * 0.4 }
  }
  /** Everything shakes when three thousand birds run past. */
  shake(k: number) { for (const h of this.hops) { h.s.v += Math.random() * k; h.r.v += (Math.random() - 0.5) * k } }
}
