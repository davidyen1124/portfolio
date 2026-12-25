// Between two worlds he runs along his own résumé: one printed page as big as a house. The company's name stands on it in letters that jump
// when somebody runs past.
import * as THREE from 'three'
import { Font } from 'three/addons/loaders/FontLoader.js'
import { flat } from './paint'
import { scene } from './gfx'
import { paper } from './world'
import { Spring, abs, clamp, cos, max, min, PI, sin, url } from './util'

let fonts: Record<'serif' | 'puff', Font>
export async function loadType() { const j = await (await fetch(url('m/type.json'))).json(); fonts = { serif: new Font(j.serif), puff: new Font(j.puff) } }
export type Face = 'serif' | 'puff'
const wide = (c: string, f: Face, s: number) => ((fonts[f].data as unknown as { glyphs: Record<string, { ha: number }> }).glyphs[c]?.ha ?? 300) * s / 1000
export const measure = (t: string, f: Face, s: number) => [...t].reduce((a, c) => a + wide(c, f, s), 0)
const INK = new THREE.MeshBasicMaterial({ color: '#1b1820', toneMapped: false })
/** A line of flat print. s = the size in metres; the baseline is y = 0, x starts at 0. */
export function print(t: string, f: Face, s: number, mat: THREE.Material = INK) { const m = new THREE.Mesh(new THREE.ShapeGeometry(fonts[f].generateShapes(t, s), 5), mat); m.frustumCulled = true; return m }
/** One letter with some thickness, drawn like everything drawn. */
export function letter(c: string, f: Face, s: number, hex: string, deep = 0.2) {
  const g = new THREE.ExtrudeGeometry(fonts[f].generateShapes(c, s), { depth: deep, bevelEnabled: true, bevelSize: 0.022 * s * 0.5, bevelThickness: 0.03, bevelSegments: 1, curveSegments: 5 }); g.computeVertexNormals()
  const o = new THREE.Group(), a = new THREE.Mesh(g, flat(hex)), b = new THREE.Mesh(g, flat('#1b1820', { ink: true })); a.castShadow = true; o.add(a, b); return o
}
export interface PageText { name: string; role: string; when: string; what: string; face?: Face; bars?: boolean }
export class PaperWay {
  root = new THREE.Group(); x0 = -999; private hops: { o: THREE.Object3D; s: Spring; x: number; y: number; r: Spring; up: boolean }[] = []; private text = new THREE.Group()
  constructor(public w = 30, private z = -3.3, top = 17, bend = 1.6) {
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
  put(x0: number, t: PageText) {
    const W = this.w, Z = this.z
    this.x0 = x0; this.root.position.set(x0, 0, 0); this.root.visible = true; this.hops = []; for (const c of [...this.text.children]) { this.text.remove(c); c.traverse((o) => (o as THREE.Mesh).geometry?.dispose()) }
    const f = t.face ?? 'serif', s = min(3.1, 19.5 / measure(t.name, f, 1)), len = measure(t.name, f, s); let x = W / 2 - len / 2 + 0.2; const y = 2.75
    for (const c of t.name) { const w = wide(c, f, s); if (c !== ' ') { const o = letter(c, f, s, '#22202b', 0.22); o.position.set(x, y, Z + 0.02); this.text.add(o); this.hops.push({ o, s: new Spring(0, 130, 7), r: new Spring(0, 90, 5), x: x0 + x + w / 2, y, up: false }) } x += w }
    const add = (str: string, size: number, py: number, face: Face = 'serif') => { if (!str) return; const m = print(str, face, size), l = measure(str, face, size); m.position.set(W / 2 - l / 2, py, Z + 0.015); this.text.add(m); return m }
    if (t.bars) { const q = add(t.role, 0.62, 1.72)!; q.position.x += 1.9; const b = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.6), INK); b.position.set(W / 2 - measure(t.role, 'serif', 0.62) / 2 - 0.2, 1.93, Z + 0.016); this.text.add(b) } else add(t.role, 0.62, 1.72)
    add(t.when, 0.5, 6.1); add(t.what, 0.42, 5.35)
    // the thin rules of a résumé
    for (const ry of [5.95, 6.85, 11.8]) { const r = new THREE.Mesh(new THREE.PlaneGeometry(23, 0.035), INK); r.position.set(W / 2, ry, Z + 0.012); this.text.add(r) }
    add('David Yen', 1.5, 7.3); add('davidyen1124@gmail.com   ·   github.com/davidyen1124   ·   Sunnyvale, CA', 0.4, 9.2)
  }
  update(dt: number, x: number, vx: number) {
    if (!this.root.visible) return
    for (const h of this.hops) { if (!h.up && abs(x - h.x) < 0.9 && vx > 1) { h.up = true; h.s.v = 6.5; h.r.v = 4 * (h.o.id % 2 ? 1 : -1) } if (abs(x - h.x) > 3) h.up = false; h.s.to(0, dt); h.r.to(0, dt); h.o.position.y = h.y + max(-0.1, h.s.x); h.o.rotation.z = clamp(h.r.x, -0.5, 0.5) * 0.6 }
  }
  /** Everything shakes when three thousand birds run past. */
  shake(k: number) { for (const h of this.hops) { h.s.v += Math.random() * k; h.r.v += (Math.random() - 0.5) * k } }
}
