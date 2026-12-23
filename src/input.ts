// Keys, wheel, pads, and the finger: a tap throws a duck at whatever is there, a drag picks things up and flings them, a swipe over nothing walks.
import * as THREE from 'three'
import { camera, canvas, view } from './gfx'
import { input, duck } from './duck'
import { babies, type Baby } from './babies'
import { RAPIER, Thing, grav, things } from './phys'
import { sound } from './sound'
import { $, clamp, coarse, rnd } from './util'
import { puff } from './fx'

export const wants = { first: () => {}, blocked: () => false, threw: () => {} }
const wake = () => { sound.unlock(); wants.first() }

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
  else return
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

const walk = (px: number) => { input.debt = Math.max(-16, Math.min(16, input.debt + (px / view.h) * view.vh * 1.3)) }
addEventListener('wheel', (e) => {
  if (wants.blocked()) return
  e.preventDefault()
  const k = e.deltaMode === 1 ? 32 : 1, d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY
  walk(d * k * 0.9); wants.first()
}, { passive: false })

// ——— what is under the finger
const ray = new THREE.Raycaster(), at = new THREE.Vector2(), P = new THREE.Vector3(), W = new THREE.Vector3()
interface Hit { thing: Thing | null; baby: Baby | null; duck: boolean; point: THREE.Vector3 }
const aim = (x: number, y: number) => { at.set((x / view.w) * 2 - 1, 1 - (y / view.h) * 2); ray.setFromCamera(at, camera) }
const on = (p: THREE.Vector3) => { W.copy(p).project(camera); return P.set((W.x + 1) * 0.5 * view.w, (1 - W.y) * 0.5 * view.h, 0) }
/** Fingers are wide: what can be used is caught from this far away. */
const REACH = coarse ? 46 : 16
function pickAt(x: number, y: number, wide = REACH): Hit {
  aim(x, y)
  const list = [...things].filter((t) => !t.away && t.group.visible).map((t) => t.group as THREE.Object3D); list.push(duck.root)
  const h = ray.intersectObjects(list, true).find((q) => q.object.visible), out: Hit = { thing: null, baby: null, duck: false, point: new THREE.Vector3() }
  // the small ducks first: they stand in front
  let best = coarse ? 30 : 20
  for (const b of babies.list) { if (b.st !== 'loose' && b.st !== 'stack') continue; const q = on(W.copy(b.b)), d = Math.hypot(q.x - x, q.y - y); if (d < best && (!h || b.b.z > h.point.z - 0.4)) { best = d; out.baby = b; out.point.copy(b.b) } }
  if (out.baby) return out
  if (h) {
    let o: THREE.Object3D | null = h.object
    while (o && !o.userData.thing && o !== duck.root) o = o.parent
    out.point.copy(h.point); out.duck = o === duck.root; out.thing = (o?.userData.thing as Thing) ?? null
    if (out.duck || out.thing?.onPoke) return out
  } else { const k = (-4.7 - ray.ray.origin.z) / ray.ray.direction.z; out.point.copy(ray.ray.origin).addScaledVector(ray.ray.direction, k); if (out.point.y < 0) { const j = -ray.ray.origin.y / ray.ray.direction.y; out.point.copy(ray.ray.origin).addScaledVector(ray.ray.direction, j) } }
  let near = wide
  for (const t of things) {
    if (t.away || !t.group.visible || !t.onPoke) continue
    const c = t.mid.clone().applyQuaternion(t.group.quaternion).add(t.group.position), e = on(c).clone(), r = (Math.max(t.half.x, t.half.y) / view.vh) * view.h, d = Math.max(0, Math.hypot(e.x - x, e.y - y) - r * 0.8)
    if (d < near) { near = d; out.thing = t; out.point.copy(c) }
  }
  return out
}
/** What a duck does to the thing it lands on. */
function smack(t: Thing | null, p: THREE.Vector3, dx: number) {
  puff(p.x, p.y, p.z + 0.2, 3, 0.18, '#fff6df', 2, 0.5)
  if (!t || t.away) return
  t.jiggle(1)
  if (t.onPoke?.(t)) return
  if (t.pinned && t.keep) t.loose()
  t.onQuack?.(6, 0)
  if (t.solid) return
  const w = 9.5 / Math.pow(Math.max(t.mass, 0.3), 0.36)
  t.kick(dx * w * 0.8, w * 0.8, -w * 0.25 + rnd(-1, 1), 1.3); sound.hit(t.sound === 'none' ? 'tiny' : t.sound, t.x, 0.6)
}
export function toss(x: number, y: number) {
  const h = pickAt(x, y)
  if (h.duck) { duck.quack(0); return }
  if (h.baby) { const b = h.baby; sound.bark('kid', b.b.x, 0.7); babies.on.squeak(b.b.x, 0.9, b); if (b.st === 'loose') b.body.setLinvel({ x: rnd(-3, 3), y: 11, z: rnd(-1, 1) }, true); return }
  const t = h.thing, p = h.point.clone(), side = Math.sign(p.x - duck.x) || duck.face
  if (Math.abs(p.x - duck.x) > 0.6 && !duck.carried) duck.face = side
  if (babies.throwAt(p, (b) => { babies.on.squeak(p.x, 0.8, b); smack(t, p, side) })) { duck.squashV = -4; sound.hit('jump', duck.x, 0.5, 1.6); wants.threw() }
  else { duck.quack(0); smack(t, p, side) }
}

// ——— holding something
interface Held { body: RAPIER.RigidBody; go: (vx: number, vy: number) => void; mass: number }
let held: Held | null = null
const want = new THREE.Vector3(), HOLD = 0.9
function reach(x: number, y: number) { aim(x, y); const k = (HOLD - ray.ray.origin.z) / ray.ray.direction.z; want.copy(ray.ray.origin).addScaledVector(ray.ray.direction, k); want.y = Math.max(0.3, want.y) }
function grab(h: Hit): boolean {
  if (h.duck) {
    if (duck.carried) return false
    babies.scatter(5); duck.mode = 'held'; sound.hit('quack', duck.x, 0.9, 1.3)
    duck.carried = (dt) => { duck.x += (want.x - duck.x) * Math.min(1, dt * 16); duck.y += (want.y - duck.y) * Math.min(1, dt * 16); duck.z = 0.5; duck.squashV += 0.6 }
    held = { body: duck.body, mass: 1, go: (vx, vy) => { duck.carried = null; duck.mode = ''; duck.teleport(duck.x, Math.max(0.62, duck.y)); duck.launch(clamp(vx, -22, 22), clamp(vy, -10, 24)) } }
    return true
  }
  const b = h.baby
  if (b) {
    babies.drop(b); b.st = 'held'; b.body.setGravityScale(0, true); sound.bark('kid', b.b.x, 0.6)
    held = { body: b.body, mass: 0.3, go: (vx, vy) => { b.st = 'loose'; b.tired = 1.6; b.body.setGravityScale(1, true); b.body.setLinvel({ x: vx, y: vy, z: -2 }, true); if (Math.hypot(vx, vy) > 9) sound.bark('whee', b.b.x, 0.7) } }
    return true
  }
  const t = h.thing
  if (!t || t.solid || !t.body) return false
  if (t.pinned) { if (!t.keep) return false; t.loose() }
  if (!t.body.isDynamic()) return false
  t.broken = true; t.body.setGravityScale(0, true); t.body.wakeUp(); sound.hit('jump', t.x, 0.4, 0.8)
  held = { body: t.body, mass: t.mass, go: (vx, vy) => { t.body?.setGravityScale(1, true); t.body?.setLinvel({ x: vx, y: vy + 1, z: -Math.min(7, Math.abs(vx) * 0.25) }, true); t.body?.setAngvel({ x: rnd(-6, 6), y: rnd(-6, 6), z: -vx * 0.6 }, true); if (Math.hypot(vx, vy) > 10) sound.hit('whoosh', t.x, 0.7) } }
  return true
}
/** Before every physics step: what is held flies to the finger. */
export function carry() {
  if (!held || duck.mode === 'held') return
  const p = held.body.translation(), k = 17 / Math.pow(Math.max(1, held.mass), 0.18)
  held.body.setLinvel({ x: clamp((want.x - p.x) * k, -34, 34), y: clamp((want.y - p.y) * k, -34, 34), z: clamp((want.z - p.z) * k, -20, 20) }, true)
}
function release() { if (!held) return; const h = held; held = null; canvas.style.cursor = 'default'; h.go(clamp(fx, -30, 30), clamp(fy, -26, 26)) }

let id = -1, x0 = 0, y0 = 0, lx = 0, ly = 0, t0 = 0, moved = 0, vel = 0, tl = 0, fx = 0, fy = 0, start: Hit | null = null, mode: '' | 'walk' | 'hold' = ''
canvas.addEventListener('pointerdown', (e) => {
  if (id >= 0) { if (mode === 'hold' || mode === 'walk') toss(e.clientX, e.clientY); return }      // the other hand still throws
  id = e.pointerId; x0 = lx = e.clientX; y0 = ly = e.clientY; t0 = tl = performance.now(); moved = vel = fx = fy = 0; mode = ''; canvas.setPointerCapture(id); start = pickAt(lx, ly, coarse ? 20 : 8); if (coarse) input.debt = 0
})
let hover = 0
canvas.addEventListener('pointermove', (e) => {
  if (e.pointerId !== id) { if (id < 0 && !coarse && performance.now() - hover > 60) { hover = performance.now(); const h = pickAt(e.clientX, e.clientY, 8); canvas.style.cursor = h.thing || h.baby || h.duck ? (h.thing?.solid ? 'pointer' : 'grab') : 'default' } return }
  const dx = e.clientX - lx, dy = e.clientY - ly; lx = e.clientX; ly = e.clientY; moved = Math.max(moved, Math.hypot(lx - x0, ly - y0))
  if (moved < 9) return
  const now = performance.now(), dt = Math.max(4, now - tl) / 1000, u = view.vh * view.zoom / view.h; tl = now
  if (!mode) { wake(); mode = start && grab(start) ? 'hold' : 'walk'; if (mode === 'hold') canvas.style.cursor = 'grabbing' }
  if (mode === 'hold') { reach(lx, ly); fx = fx * 0.55 + ((dx * u) / dt) * 0.45; fy = fy * 0.55 + ((-dy * u) / dt) * 0.45; return }
  const d = Math.abs(lx - x0) > Math.abs(ly - y0) ? -dx : -dy
  walk(d * 1.25); vel = vel * 0.6 + (d / (dt * 1000)) * 0.4
})
const end = (e: PointerEvent) => {
  if (e.pointerId !== id) return
  id = -1
  if (performance.now() - tl > 90) fx = fy = vel = 0
  if (mode === 'hold') { release(); return }
  if (moved < 9 && performance.now() - t0 < 600) { wake(); toss(e.clientX, e.clientY) }
  else if (Math.abs(vel) > 0.25) { walk(vel * 260); wants.first() } else wants.first()
}
canvas.addEventListener('pointerup', end); canvas.addEventListener('pointercancel', (e) => { if (e.pointerId === id) { id = -1; fx = fy = 0; release() } })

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
void $; void grav
