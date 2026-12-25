// What lies along the way: loose pages of his résumé (three of them golden), bananas, the peels he throws, rings on what his tail can catch.
import * as THREE from 'three'
import { flat } from './paint'
import { fx, sheetArt } from './fx'
import { scene, view } from './gfx'
import type { Level } from './level'
import type { Runner } from './runner'
import type { Flock } from './flock'
import { B, Herd } from './species'
import { abs, cos, damp, hypot, max, sin } from './util'

const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3()
interface Peel { x: number; y: number; vx: number; vy: number; down: boolean; left: number; r: number; t: number }
function ringArt() { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!; g.lineCap = 'round'; for (const [w, h] of [[22, '#2b1d10'], [11, '#ffd23d']] as const) { g.lineWidth = w; g.strokeStyle = h; g.beginPath(); for (let i = 0; i <= 40; i++) { const a = (i / 40) * 6.4 - 1.2, r = 46 + 2.5 * sin(a * 3); g.lineTo(64 + cos(a) * r, 64 + sin(a) * r) } g.stroke() } return new THREE.CanvasTexture(c) }
export class Items {
  private sheets: THREE.InstancedMesh; private golds: THREE.InstancedMesh; private rings: THREE.InstancedMesh; private bunch = new Herd('bunch', 6); private peel = new Herd('peel', 10)
  peels: Peel[] = []; bananas = 3; t = 0
  constructor() {
    const g = new THREE.PlaneGeometry(0.86, 1.12, 3, 5), P = g.attributes.position; for (let i = 0; i < P.count; i++) P.setZ(i, 0.22 * P.getY(i) ** 2 + 0.05 * P.getX(i)); g.computeVertexNormals()
    const mk = (mat: THREE.Material, n: number, name: string, geo: THREE.BufferGeometry = g) => { const o = new THREE.InstancedMesh(geo, mat, n); o.frustumCulled = false; o.count = 0; o.instanceMatrix.array.fill(0); o.name = name; scene.add(o); return o }
    this.sheets = mk(flat('#ffffff', { both: true, many: true, map: sheetArt() }), 12, 'pages'); this.golds = mk(flat('#ffffff', { both: true, many: true, map: sheetArt(true) }), 3, 'gold pages'); this.sheets.castShadow = this.golds.castShadow = true
    this.rings = mk(new THREE.MeshBasicMaterial({ map: ringArt(), transparent: true, depthWrite: false, toneMapped: false }), 8, 'rings', new THREE.PlaneGeometry(0.9, 0.9)); this.rings.renderOrder = 6; scene.add(this.bunch.group, this.peel.group)
  }
  throwPeel(r: Runner) { this.bananas--; this.peels.push({ x: r.x - 0.2, y: r.y + 0.9, vx: r.vx * 0.1 - 1.5, vy: 6, down: false, left: 2, r: 0, t: 0 }); if (this.peels.length > 9) this.peels.shift() }
  update(dt: number, L: Level | null, r: Runner, birds: Flock, under: (x: number, y: number) => { y: number } | null, on: { slip(x: number): void }) {
    this.t += dt; const t = this.t, half = view.w * 0.75 + 2; let a = 0, b = 0, c = 0; const face = (rot: number) => q.setFromEuler(e.set(-0.06, 0.42 * sin(t * 1.7 + rot), 0.09 * sin(t * 2.3 + rot * 2)))
    if (L) for (const g of L.pages) {
      if (g.got || g.gone || abs(g.x - view.x) > half) continue
      const y = g.y + 0.12 * sin(t * 2.6 + g.x), near = max(0, 1 - hypot(g.x - r.x, g.y - r.y - 0.7) / 3), k = 1 + near * 0.18 + (g.gold ? 0.16 : 0); face(g.x); m.compose(p.set(g.x, y, 0.25), q, s.setScalar(k)); if (g.gold) this.golds.setMatrixAt(b++, m); else this.sheets.setMatrixAt(a++, m)
      if (g.gold && Math.random() < dt * 9) fx.burst('star', g.x, y, 1, { spread: 1.6, box: 0.5, s: 0.7 })
    }
    if (L) for (const h of L.hooks) if (h.live && abs(h.x - view.x) < half && c < 8 && (h.x > r.x - 1 || r.hook === h)) { const d = hypot(h.x - r.x, h.y - r.y - 1), held = r.hook === h, k = held ? 0.62 : (d < 3.2 ? 1.25 : 0.9) + 0.08 * sin(t * 7); m.compose(p.set(h.x, h.y, 0.3), q.setFromEuler(e.set(0, 0, held ? 0 : t * 1.4)), s.setScalar(k)); this.rings.setMatrixAt(c++, m) }
    this.sheets.count = a; this.golds.count = b; this.rings.count = c; this.sheets.visible = a > 0; this.golds.visible = b > 0; this.rings.visible = c > 0; if (a) this.sheets.instanceMatrix.needsUpdate = true; if (b) this.golds.instanceMatrix.needsUpdate = true; if (c) this.rings.instanceMatrix.needsUpdate = true
    this.bunch.begin(); if (L) for (const g of L.bunches) if (!g.got && abs(g.x - view.x) < half) { const w = this.bunch.row(); if (w < 0) break; m.compose(p.set(g.x, g.y - 0.2 + 0.08 * sin(t * 3 + g.x), 0.2), q.setFromEuler(e.set(0, 0.6 * sin(t * 1.6), 0.12 * sin(t * 4))), s.setScalar(1.45)); this.bunch.bone(w, B.body, m) } this.bunch.end()
    this.peel.begin()
    for (let i = this.peels.length - 1; i >= 0; i--) {
      const P = this.peels[i]; P.t += dt
      if (!P.down) { P.vy -= 26 * dt; P.x += P.vx * dt; P.y += P.vy * dt; P.r += dt * 9; const g = under(P.x, P.y + 0.3); if (P.vy < 0 && g && P.y <= g.y) { P.y = g.y; P.down = true; P.r = 0 } else if (P.y < r.y - 14) { this.peels.splice(i, 1); continue }
        if (P.t > 0.06) for (let k = 0; k < birds.shown; k++) { const o = birds.birds[k]; if (o.state === 'run' && abs(o.x - P.x) < 0.55 && P.y > o.y + 0.2 && P.y < o.y + 2.5) { birds.slip(o, 1.7); on.slip(P.x); P.vx = 2; P.vy = 5; if (--P.left <= 0) this.peels.splice(i, 1); break } } if (!this.peels.includes(P)) continue } // in the face counts too
      else { const g = under(P.x, P.y + 0.4); if (g) P.y = damp(P.y, g.y, 20, dt); for (let k = 0; k < birds.shown; k++) { const o = birds.birds[k]; if (o.state === 'run' && abs(o.x - P.x) < 0.42 && abs(o.y - P.y) < 0.8) { birds.slip(o, 1.7); on.slip(P.x); P.down = false; P.vy = 7; P.vx = 3; if (--P.left <= 0) { this.peels.splice(i, 1) } break } } }
      if (P.x < r.x - 24) { this.peels.splice(i, 1); continue }
      const w = this.peel.row(); if (w >= 0) { m.compose(p.set(P.x, P.y + (P.down ? 0 : 0.1), 0.15), q.setFromEuler(e.set(0, 0.4, P.r)), s.setScalar(1.5)); this.peel.bone(w, B.body, m) }
    }
    this.peel.end()
  }
}
