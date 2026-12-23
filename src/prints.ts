// Everything written or printed on the shelf's objects, drawn at the size it is read at.
import * as THREE from 'three'
import { renderer } from './gfx'
import { url } from './util'

export const F = { big: '"Bricolage Grotesque Variable", sans-serif', type: '"Courier Prime", monospace', serif: '"Instrument Serif", serif' }
export type Pen = CanvasRenderingContext2D
export interface Print { tex: THREE.CanvasTexture; g: Pen; w: number; h: number; draw: (f: (g: Pen, w: number, h: number) => void) => void }
export function print(w: number, h: number, f?: (g: Pen, w: number, h: number) => void): Print {
  const c = document.createElement('canvas'); c.width = w; c.height = h
  const g = c.getContext('2d')!, tex = new THREE.CanvasTexture(c)
  tex.colorSpace = THREE.SRGBColorSpace; tex.flipY = false; tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy())
  const p: Print = { tex, g, w, h, draw(k) { g.save(); k(g, w, h); g.restore(); tex.needsUpdate = true } }
  if (f) p.draw(f)
  return p
}
const pics = new Map<string, Promise<HTMLImageElement>>()
export function pic(name: string) {
  let p = pics.get(name)
  if (!p) { const i = new Image(); i.src = url(`p/${name}.webp`); p = i.decode().then(() => i); p.catch(() => pics.delete(name)); pics.set(name, p) }      // unpacked before anybody draws it
  return p
}
export function cover(g: Pen, i: HTMLImageElement, x: number, y: number, w: number, h: number, fx = 0.5, fy = 0.5) {
  const k = Math.max(w / i.width, h / i.height), sw = w / k, sh = h / k
  g.drawImage(i, (i.width - sw) * fx, (i.height - sh) * fy, sw, sh, x, y, w, h)
}
/** Shows a print on a mesh. lit: it glows by itself (a screen). */
export function show(m: THREE.Mesh, p: THREE.Texture, lit = 0) {
  const s = m.material as THREE.MeshStandardMaterial
  if (lit) { s.emissiveMap = p; s.emissive.set('#fff'); s.emissiveIntensity = lit; s.color.set('#050506') } else { s.map = p; s.color.set('#fff') }
  s.needsUpdate = true
}
export function text(g: Pen, s: string, x: number, y: number, size: number, o: { font?: string; weight?: number | string; color?: string; align?: CanvasTextAlign; max?: number; italic?: boolean; spacing?: number } = {}) {
  g.font = `${o.italic ? 'italic ' : ''}${o.weight ?? 700} ${size}px ${o.font ?? F.big}`; g.fillStyle = o.color ?? '#1b1814'; g.textAlign = o.align ?? 'left'; g.textBaseline = 'alphabetic'
  g.letterSpacing = `${o.spacing ?? 0}px`
  if (o.max && g.measureText(s).width > o.max) g.font = g.font.replace(/[\d.]+px/, `${(size * o.max) / g.measureText(s).width}px`)
  g.fillText(s, x, y); g.letterSpacing = '0px'
}
export function wrap(g: Pen, s: string, x: number, y: number, max: number, lh: number) {
  let l = ''
  for (const w of s.split(' ')) { if (l && g.measureText(l + ' ' + w).width > max) { g.fillText(l, x, y); y += lh; l = w } else l = l ? l + ' ' + w : w }
  g.fillText(l, x, y); return y + lh
}
/** Old paper: a tone, some fibres, brown at the edges. */
export function paper(g: Pen, w: number, h: number, tone = '#efe6d2', age = 0.5) {
  g.fillStyle = tone; g.fillRect(0, 0, w, h)
  for (let i = 0; i < (w * h) / 900; i++) { g.fillStyle = `rgba(${Math.random() < 0.5 ? '90,70,40' : '255,250,235'},${Math.random() * 0.06})`; g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1) }
  const v = g.createRadialGradient(w / 2, h / 2, Math.min(w, h) * 0.3, w / 2, h / 2, Math.hypot(w, h) * 0.55)
  v.addColorStop(0, 'rgba(120,80,30,0)'); v.addColorStop(1, `rgba(110,74,30,${0.2 * age})`); g.fillStyle = v; g.fillRect(0, 0, w, h)
}
/** The typed card in the brass holder on every drawer. */
export const drawerLabel = (a: string, b: string) => print(512, 156, (g, w, h) => {
  paper(g, w, h, '#eee2c4', 1)
  text(g, a, w / 2, 74, 62, { font: F.type, align: 'center', max: w - 40, color: '#26211a' })
  text(g, b, w / 2, 124, 34, { font: F.type, weight: 400, align: 'center', max: w - 40, color: '#4a4234' })
})
