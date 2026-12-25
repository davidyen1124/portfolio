// Everything small that flies: résumé pages, business cards, feathers, dust, stars, confetti, splashes. All drawn, one draw call a kind.
import * as THREE from 'three'
import { flat, paint } from './paint'
import { scene } from './gfx'
import { clamp, cos, PI, rand, sin } from './util'

const W = 128
function art(draw: (c: CanvasRenderingContext2D, wob: (x: number, y: number) => [number, number]) => void, w = W, h = W) { const e = document.createElement('canvas'); e.width = w; e.height = h; const c = e.getContext('2d')!; c.lineJoin = c.lineCap = 'round'; draw(c, (x, y) => [x + rand(-1.5, 1.5), y + rand(-1.5, 1.5)]); const t = new THREE.CanvasTexture(e); t.anisotropy = 4; return t }
const INK = '#1d1820'
/** A résumé page as somebody would draw it. */
export const sheetArt = (gold = false) => art((c, w) => {
  c.fillStyle = gold ? '#ffd24a' : '#fffdf6'; c.strokeStyle = INK; c.lineWidth = 9; c.beginPath(); c.moveTo(...w(9, 9)); c.lineTo(...w(119, 7)); c.lineTo(...w(121, 157)); c.lineTo(...w(7, 159)); c.closePath(); c.fill(); c.stroke()
  if (gold) { c.fillStyle = '#fff6cf'; c.lineWidth = 5; c.beginPath(); for (let i = 0; i < 10; i++) { const a = (i / 10) * PI * 2 - PI / 2, r = i % 2 ? 18 : 42; c.lineTo(64 + cos(a) * r, 74 + sin(a) * r) } c.closePath(); c.fill(); c.stroke(); c.lineWidth = 6; for (const y of [130, 142]) { c.beginPath(); c.moveTo(...w(28, y)); c.lineTo(...w(100, y)); c.stroke() } }
  else { c.lineWidth = 9; c.beginPath(); c.moveTo(...w(24, 30)); c.lineTo(...w(80, 29)); c.stroke(); c.strokeStyle = '#6d7488'; c.lineWidth = 5; for (let i = 0; i < 7; i++) { const y = 50 + i * 14; c.beginPath(); c.moveTo(...w(24, y)); c.lineTo(...w(i === 3 ? 62 : rand(88, 106), y)); c.stroke() } }
}, 128, 166)
const cardArt = () => art((c, w) => { c.fillStyle = '#fffdf6'; c.strokeStyle = INK; c.lineWidth = 9; c.beginPath(); c.moveTo(...w(6, 6)); c.lineTo(...w(122, 5)); c.lineTo(...w(122, 74)); c.lineTo(...w(6, 75)); c.closePath(); c.fill(); c.stroke(); c.fillStyle = '#27396b'; c.beginPath(); c.arc(32, 38, 13, 0, 7); c.fill(); c.strokeStyle = '#6d7488'; c.lineWidth = 6; for (const [y, l] of [[28, 106], [42, 96], [55, 100]]) { c.beginPath(); c.moveTo(...w(56, y)); c.lineTo(...w(l, y)); c.stroke() } }, 128, 80)
const featherArt = (hex: string) => art((c) => { c.strokeStyle = INK; c.lineWidth = 8; c.fillStyle = hex; c.beginPath(); c.moveTo(30, 122); c.quadraticCurveTo(0, 60, 34, 6); c.quadraticCurveTo(66, 62, 36, 122); c.closePath(); c.fill(); c.stroke(); c.lineWidth = 4; c.beginPath(); c.moveTo(33, 122); c.quadraticCurveTo(30, 60, 34, 24); c.stroke() }, 64, 128)
const puffArt = (hex: string, shade: string) => art((c) => { const P = [[64, 70, 36], [36, 78, 24], [92, 80, 25], [48, 50, 25], [82, 50, 23]]; c.fillStyle = INK; for (const [x, y, r] of P) { c.beginPath(); c.arc(x, y, r + 5, 0, 7); c.fill() } c.fillStyle = shade; for (const [x, y, r] of P) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill() } c.fillStyle = hex; for (const [x, y, r] of P) { c.beginPath(); c.arc(x - 3, y - 5, r * 0.84, 0, 7); c.fill() } })
const starArt = () => art((c) => { c.fillStyle = '#ffd83d'; c.strokeStyle = INK; c.lineWidth = 9; c.beginPath(); for (let i = 0; i < 10; i++) { const a = (i / 10) * PI * 2 - PI / 2, r = i % 2 ? 24 : 54; c.lineTo(64 + cos(a) * r, 68 + sin(a) * r) } c.closePath(); c.fill(); c.stroke() })
const dropArt = (hex: string) => art((c) => { c.fillStyle = hex; c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.moveTo(32, 8); c.quadraticCurveTo(62, 62, 32, 88); c.quadraticCurveTo(2, 62, 32, 8); c.fill(); c.stroke() }, 64, 96)
const plain = () => art((c) => { c.fillStyle = '#fff'; c.fillRect(0, 0, 32, 32) }, 32, 32)

interface Kind { w: number; h: number; art: () => THREE.Texture; n: number; g: number; drag: number; life: number; face?: boolean; grow?: number; flutter?: number }
const KINDS = {
  sheet: { w: 0.62, h: 0.8, art: () => sheetArt(), n: 90, g: 5, drag: 2.2, life: 2.6, flutter: 1 }, card: { w: 0.34, h: 0.21, art: cardArt, n: 70, g: 9, drag: 1.4, life: 2, flutter: 1 },
  feather: { w: 0.16, h: 0.32, art: () => featherArt('#fbf5ea'), n: 60, g: 3, drag: 2.6, life: 2.4, flutter: 1 }, dark: { w: 0.16, h: 0.32, art: () => featherArt('#4b4757'), n: 40, g: 3, drag: 2.6, life: 2.4, flutter: 1 },
  puff: { w: 0.62, h: 0.62, art: () => puffArt('#fbf0dd', '#d8c4a8'), n: 70, g: -0.6, drag: 3.2, life: 0.62, face: true, grow: 1.4 }, snow: { w: 0.62, h: 0.62, art: () => puffArt('#ffffff', '#c9d8f0'), n: 70, g: 1.5, drag: 2.2, life: 0.8, face: true, grow: 1.3 }, steam: { w: 0.9, h: 0.9, art: () => puffArt('#ffffff', '#d9dde6'), n: 40, g: -3, drag: 1.6, life: 1.1, face: true, grow: 2 },
  star: { w: 0.3, h: 0.3, art: starArt, n: 40, g: 12, drag: 0.8, life: 0.8, face: true }, drop: { w: 0.13, h: 0.2, art: () => dropArt('#bfe4f5'), n: 80, g: 16, drag: 0.3, life: 0.8, face: true }, mud: { w: 0.15, h: 0.22, art: () => dropArt('#6b4327'), n: 50, g: 16, drag: 0.3, life: 0.8, face: true },
  confetti: { w: 0.15, h: 0.1, art: plain, n: 260, g: 3.4, drag: 2.4, life: 4, flutter: 1 },
} satisfies Record<string, Kind>
export type FxName = keyof typeof KINDS
interface Bit { x: number; y: number; z: number; vx: number; vy: number; vz: number; r: number; s: number; w: number; t: number; life: number; k: number }
const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s3 = new THREE.Vector3(), CONF = ['#ff5a4f', '#ffd23d', '#38b6ff', '#64d47a', '#ff8fc8', '#8f6bff']
class Swarm {
  mesh: THREE.InstancedMesh; bits: Bit[] = []; private i = 0
  constructor(public k: Kind, name: FxName) {
    const g = new THREE.PlaneGeometry(k.w, k.h, k.flutter && k.w > 0.5 ? 3 : 1, k.flutter && k.w > 0.5 ? 4 : 1); if (k.flutter && k.w > 0.5) { const P = g.attributes.position; for (let i = 0; i < P.count; i++) P.setZ(i, 0.35 * P.getY(i) ** 2 + 0.08 * P.getX(i)); g.computeVertexNormals() }
    const M = name === 'confetti' ? new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, toneMapped: false }) : flat('#ffffff', { both: true, many: true, map: k.art() })
    this.mesh = new THREE.InstancedMesh(g, M, k.n); this.mesh.count = 0; this.mesh.frustumCulled = false; this.mesh.name = 'fx ' + name; if (name === 'confetti') { const c = new THREE.Color(); for (let i = 0; i < k.n; i++) this.mesh.setColorAt(i, c.set(CONF[i % 6])) }
    this.mesh.instanceMatrix.array.fill(0); scene.add(this.mesh) /* the first picture of a burst still shows what lay there before: nothing */
  }
  add(b: Bit) { if (this.bits.length < this.k.n) this.bits.push(b); else { this.bits[this.i] = b; this.i = (this.i + 1) % this.k.n } }
  update(dt: number, t: number, face: THREE.Vector3) {
    const k = this.k, B = this.bits; for (let i = B.length - 1; i >= 0; i--) { const b = B[i]; b.t += dt; if (b.t > b.life) { B.splice(i, 1); continue } const f = Math.exp(-k.drag * dt); b.vx *= f; b.vz *= f; b.vy = b.vy * (k.g > 0 && b.vy < 0 ? f : Math.exp(-k.drag * 0.3 * dt)) - k.g * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; b.r += b.w * dt }
    this.mesh.count = B.length; if (!B.length) return
    for (let i = 0; i < B.length; i++) { const b = B[i], u = b.t / b.life, s = b.s * (k.grow ? (0.45 + (k.grow - 0.45) * Math.sqrt(u)) * (u > 0.6 ? 1 - (u - 0.6) / 0.4 : 1) : u > 0.8 ? 1 - (u - 0.8) / 0.2 : 1) * (b.z > face.z - 0.3 ? clamp((Math.hypot(b.x - face.x, b.y - face.y) - 0.5) / 0.55) : 1) /* gone in front of his face */; if (k.face) e.set(0, 0, b.r); else e.set(b.r * 0.9 + sin(t * 5 + b.k) * 0.5, b.r * 0.6 + b.k, sin(t * 3 + b.k * 2) * 0.8); m.compose(p.set(b.x + (k.flutter ? sin(t * 4 + b.k * 3) * 0.14 : 0), b.y, b.z), q.setFromEuler(e), s3.setScalar(s)); this.mesh.setMatrixAt(i, m) }
    this.mesh.instanceMatrix.needsUpdate = true
  }
}
const LOOSE: FxName[] = ['sheet', 'card', 'feather', 'dark']
class Fx {
  /** Where his face is: what flies there gets out of the way. */ face = new THREE.Vector3(0, -99, 0)
  private all = new Map<FxName, Swarm>(); t = 0
  init() { for (const k of Object.keys(KINDS) as FxName[]) this.all.set(k, new Swarm(KINDS[k], k)) }
  /** n of them from a place, thrown at v (± spread) */
  burst(k: FxName, x: number, y: number, n = 8, o: { vx?: number; vy?: number; spread?: number; z?: number; s?: number; life?: number; box?: number } = {}) {
    const w = this.all.get(k); if (!w) return; const S = o.spread ?? 3, bx = o.box ?? 0.25, back = o.z === undefined && LOOSE.includes(k) /* flies behind him: nothing may cover his face */
    for (let i = 0; i < n; i++) w.add({ x: x + rand(-bx, bx), y: y + rand(-bx, bx), z: (o.z ?? (back ? -1 : 0.3)) + rand(-0.4, 0.4), vx: (o.vx ?? 0) + rand(-S, S), vy: (o.vy ?? 2) + rand(-S, S) * 0.7, vz: back ? -rand(0.1, 0.25) * S : rand(-S, S) * 0.3, r: rand(6.3), w: rand(-4, 4) * ((KINDS as Record<FxName, Kind>)[k].grow ? 0.3 : 1), s: (o.s ?? 1) * rand(0.75, 1.2), t: 0, life: (o.life ?? KINDS[k].life) * rand(0.75, 1.15), k: rand(9) })
  }
  update(dt: number) { this.t += dt; for (const s of this.all.values()) s.update(dt, this.t, this.face) }
  clear() { for (const s of this.all.values()) s.bits.length = 0 }
}
export const fx = new Fx()
void paint
