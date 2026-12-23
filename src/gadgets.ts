// Contraptions more than one room uses.
import * as THREE from 'three'
import type { Room } from './stage'
import type { Thing } from './phys'
import { meshes, plain } from './gfx'
import { paper, print, show, text, type Pen } from './prints'
import { sound } from './sound'
import { after } from './game'

/** The big push button: hop on it, walk into it, or throw something at it. */
export function button(r: Room, x: number, z: number, color: string, label: string, press: (n: number) => void, o: { scale?: number; again?: number } = {}): Thing {
  const k = o.scale ?? 1.55, t = r.put('button', { at: [x, 0, z], mass: 6, sound: 'metal', kind: 'fixed', scale: k, shape: { boxes: [[0, 0.24 * k, 0, 0.75 * k, 0.24 * k, 0.65 * k], [0, 0.36 * k, 0, 0.5 * k, 0.36 * k, 0.5 * k]] } })
  t.solid = true
  const cap = t.parts.cap, y0 = cap?.position.y ?? 0
  for (const m of meshes(t.group, 'tint')) (m.material as THREE.MeshStandardMaterial).color.set(color)
  for (const m of meshes(t.group, 'print')) show(m, print(480, 128, (g, w, h) => { paper(g, w, h, '#efe7d4', 0.8); text(g, label, w / 2, 94, 88, { align: 'center', max: w - 30, weight: 800 }) }).tex)
  let n = 0, busy = false
  const go = () => {
    if (busy) return
    busy = true; n++; sound.hit('button', t.x); t.jiggle(0.6)
    if (cap) { cap.position.y = y0 - 0.15; after(0.28, () => (cap.position.y = y0)) }
    after(o.again ?? 0.7, () => (busy = false)); press(n)
  }
  t.onLand = go; t.onStand = () => { if (!n) go() }; t.onPoke = () => { go(); return true }
  return t
}
/** A key of its own color, with its name (or a drawing) where the camera reads it: on the slope in front. */
export function keycap(r: Room, t: Thing, name: string | ((g: Pen, w: number, h: number) => void), color: string, ink: string) {
  for (const m of [...meshes(t.group, 'keycap'), ...meshes(t.group, 'print')]) { const s = (m.material = (m.material as THREE.MeshStandardMaterial).clone()) as THREE.MeshStandardMaterial; s.map = null; s.color.set(color); s.needsUpdate = true }
  const p = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.72), plain(r.id, { map: print(360, 200, (g, w, h) => { g.clearRect(0, 0, w, h); if (typeof name === 'function') name(g, w, h); else text(g, name, w / 2, 142, 128, { align: 'center', color: ink, max: w - 20, weight: 850 }) }).tex, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2 })), uv = p.geometry.getAttribute('uv')
  for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i))
  p.position.set(0, 0.56, 0.76); p.rotation.x = -0.3; p.name = 'name'; t.group.add(p)
}
