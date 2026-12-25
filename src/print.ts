// Pictures the page draws itself, for the faces in the worlds: signs, screens, sheets, name plates.
import * as THREE from 'three'
import { aniso } from './gfx'

type Draw = (c: CanvasRenderingContext2D, w: number, h: number) => void
export const HAND = '"DynaPuff Variable", sans-serif', SERIF = '"EB Garamond", Georgia, serif', PLAIN = 'system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif', HAN = '"PingFang TC", "Noto Sans TC", "Microsoft JhengHei", sans-serif'
const made = new Map<string, THREE.CanvasTexture>()
export function drawn(key: string, w: number, h: number, draw: Draw) {
  let t = made.get(key); if (t) return t
  const e = document.createElement('canvas'); e.width = w; e.height = h; const c = e.getContext('2d')!; c.textBaseline = 'middle'; c.textAlign = 'center'; c.lineJoin = c.lineCap = 'round'; draw(c, w, h); t = new THREE.CanvasTexture(e); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; made.set(key, t); return t
}
/** The biggest text that fits. */
export function fit(c: CanvasRenderingContext2D, t: string, x: number, y: number, w: number, size: number, font: string, weight = 700) { let s = size; do { c.font = `${weight} ${s}px ${font}`; if (c.measureText(t).width <= w) break; s *= 0.94 } while (s > 8); c.fillText(t, x, y); return s }
export const plate = (name: string) => drawn('plate ' + name, 256, 56, (c, w, h) => { c.fillStyle = '#17171c'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; fit(c, name, w / 2, h / 2 + 2, w - 24, 34, PLAIN, 600) })
export const sign = (key: string, w: number, h: number, bg: string, ink: string, lines: string[], font = HAND) => drawn('sign ' + key, w, h, (c) => { c.fillStyle = bg; c.fillRect(0, 0, w, h); c.fillStyle = ink; lines.forEach((l, i) => fit(c, l, w / 2, (h * (i + 0.5)) / lines.length + 2, w * 0.86, (h / lines.length) * 0.74, font, 700)) })
