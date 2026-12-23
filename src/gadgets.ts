// Contraptions more than one room uses.
import * as THREE from 'three'
import type { Room } from './stage'
import type { Thing } from './phys'
import { meshes } from './gfx'
import { F, paper, print, show, text } from './prints'
import { sound } from './sound'
import { after } from './game'

/** The big push button: hop on it, walk into it, or poke it. */
export function button(r: Room, x: number, z: number, color: string, label: string, press: (n: number) => void, o: { price?: number; scale?: number; again?: number } = {}): Thing {
  const t = r.put('button', { at: [x, 0, z], mass: 6, price: 0, label: 'Button', sound: 'metal', kind: 'fixed', scale: o.scale, shape: { boxes: [[0, 0.24, 0, 0.75, 0.24, 0.65], [0, 0.36, 0, 0.5, 0.36, 0.5]] } })
  t.solid = true
  const cap = t.parts.cap, y0 = cap?.position.y ?? 0
  for (const m of meshes(t.group, 'tint')) (m.material as THREE.MeshStandardMaterial).color.set(color)
  for (const m of meshes(t.group, 'print')) show(m, print(480, 128, (g, w, h) => { paper(g, w, h, '#efe7d4', 0.8); text(g, label, w / 2, 88, 72, { font: F.type, align: 'center', max: w - 40 }) }).tex)
  let n = 0, busy = false
  const go = () => {
    if (busy) return
    busy = true; n++; sound.hit('button', t.x)
    if (cap) { cap.position.y = y0 - 0.15; after(0.28, () => (cap.position.y = y0)) }
    after(o.again ?? 0.7, () => (busy = false)); press(n)
  }
  t.onLand = go; t.onStand = () => { if (!n) go() }; t.onPoke = () => { go(); return true }
  return t
}
