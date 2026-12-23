// Keys, wheel, swipe, tap, the pads on a phone. A swipe walks the way it scrolls any page.
import * as THREE from 'three'
import { camera, canvas, view } from './gfx'
import { input, duck } from './duck'
import { Thing, things } from './phys'
import { sound } from './sound'
import { $, coarse } from './util'

export const wants = { first: () => {}, blocked: () => false }
const keys: Record<string, () => void> = {}
let started = false
const wake = () => { sound.unlock(); if (!started) { started = true } wants.first() }

function setDir(l: boolean, on: boolean) { if (l) input.left = on; else input.right = on; if (on) input.debt = 0 }
addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey || wants.blocked()) return
  const el = e.target as HTMLElement
  if (el.closest?.('input, textarea')) return
  const k = e.code, onButton = !!el.closest?.('button, a')
  if (onButton && (k === 'Enter' || k === 'Space')) return
  if (k === 'ArrowLeft' || k === 'KeyA') setDir(true, true)
  else if (k === 'ArrowRight' || k === 'KeyD') setDir(false, true)
  else if (k === 'Space' || k === 'ArrowUp' || k === 'KeyW') { if (!e.repeat) input.jump = 0.14; duck.lift = true }
  else if (k === 'KeyX' || k === 'Enter' || k === 'KeyQ') { if (!e.repeat) duck.press(true) }
  else { keys[k]?.(); return }
  e.preventDefault(); if (!e.repeat) wake()
})
addEventListener('keyup', (e) => {
  const k = e.code
  if (k === 'ArrowLeft' || k === 'KeyA') setDir(true, false)
  else if (k === 'ArrowRight' || k === 'KeyD') setDir(false, false)
  else if (k === 'Space' || k === 'ArrowUp' || k === 'KeyW') duck.lift = false
  else if (k === 'KeyX' || k === 'Enter' || k === 'KeyQ') duck.press(false)
})
addEventListener('blur', () => { input.left = input.right = false; duck.lift = false; duck.press(false) })

const walk = (px: number) => { input.debt = Math.max(-14, Math.min(14, input.debt + (px / view.h) * view.vh * 1.15)) }
addEventListener('wheel', (e) => {
  if (wants.blocked()) return
  e.preventDefault()
  const k = e.deltaMode === 1 ? 32 : 1, d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY
  walk(d * k * 0.9); wants.first()
}, { passive: false })

// ——— pointer: a short press pokes, a drag walks
const ray = new THREE.Raycaster(), at = new THREE.Vector2()
export interface Hit { thing: Thing | null; point: THREE.Vector3; duck: boolean }
function pickAt(x: number, y: number): Hit | null {
  at.set((x / view.w) * 2 - 1, 1 - (y / view.h) * 2); ray.setFromCamera(at, camera)
  const list = [...things].filter((t) => !t.away && t.group.visible).map((t) => t.group as THREE.Object3D); list.push(duck.root)
  const h = ray.intersectObjects(list, true).find((q) => q.object.visible)
  if (!h) return null
  let o: THREE.Object3D | null = h.object
  while (o && !o.userData.thing && o !== duck.root) o = o.parent
  return { thing: (o?.userData.thing as Thing) ?? null, point: h.point, duck: o === duck.root }
}
const dir = new THREE.Vector3()
export function poke(x: number, y: number) {
  const h = pickAt(x, y)
  if (!h) return false
  if (h.duck) { duck.quack(0); return true }
  const t = h.thing
  if (!t) return false
  if (t.onPoke?.(t)) return true
  if (t.solid) return true
  dir.copy(ray.ray.direction)
  const w = 7 / Math.pow(Math.max(t.mass, 0.3), 0.4), side = Math.sign(t.x - h.point.x) || (Math.random() < 0.5 ? -1 : 1)
  t.kick(side * w * 0.6 + dir.x * w, w * 0.75, w * 0.35, 1.2); sound.hit(t.sound === 'none' ? 'tiny' : t.sound, t.x, 0.5)
  return true
}
let id = -1, x0 = 0, y0 = 0, lx = 0, ly = 0, t0 = 0, moved = 0, vel = 0, tl = 0
canvas.addEventListener('pointerdown', (e) => { if (id >= 0) return; id = e.pointerId; x0 = lx = e.clientX; y0 = ly = e.clientY; t0 = tl = performance.now(); moved = 0; vel = 0; canvas.setPointerCapture(id); if (coarse) input.debt = 0 })
canvas.addEventListener('pointermove', (e) => {
  if (e.pointerId !== id) { if (id < 0) canvas.style.cursor = pickAt(e.clientX, e.clientY)?.thing ? 'pointer' : 'default'; return }
  const dx = e.clientX - lx, dy = e.clientY - ly; lx = e.clientX; ly = e.clientY; moved = Math.max(moved, Math.hypot(lx - x0, ly - y0))
  if (moved < 9) return
  const d = Math.abs(lx - x0) > Math.abs(ly - y0) ? -dx : -dy, now = performance.now()
  walk(d * 1.25); vel = vel * 0.6 + (d / Math.max(4, now - tl)) * 0.4; tl = now
})
const end = (e: PointerEvent) => {
  if (e.pointerId !== id) return
  id = -1
  if (moved < 9 && performance.now() - t0 < 600) { wake(); poke(e.clientX, e.clientY) }
  else if (Math.abs(vel) > 0.25 && performance.now() - tl < 80) { walk(vel * 260); wants.first() } else wants.first()
}
canvas.addEventListener('pointerup', end); canvas.addEventListener('pointercancel', (e) => { if (e.pointerId === id) id = -1 })

// ——— the pads
for (const b of document.querySelectorAll<HTMLButtonElement>('#pads button')) {
  const k = b.dataset.pad!
  const set = (on: boolean) => {
    b.classList.toggle('down', on)
    if (k === 'left') setDir(true, on); else if (k === 'right') setDir(false, on)
    else if (k === 'jump') { if (on) input.jump = 0.14; duck.lift = on } else duck.press(on)
  }
  b.addEventListener('pointerdown', (e) => { e.preventDefault(); b.setPointerCapture(e.pointerId); set(true) })
  const up = (e: PointerEvent) => { if (b.classList.contains('down')) set(false); if (e.type === 'pointerup') wake() }
  b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); b.addEventListener('lostpointercapture', up)
}
for (const t of ['gesturestart', 'dblclick', 'contextmenu']) document.addEventListener(t, (e) => { if (!(e.target as HTMLElement).closest?.('#cv')) e.preventDefault() }, { passive: false })
export const pads = $('#pads')
