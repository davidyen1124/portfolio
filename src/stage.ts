// A room of the shelf: its surfaces, its things, what they do. Rooms load as the duck comes near and sleep when it has gone.
import * as THREE from 'three'
import { loadAll, loadShell, make, meshes, plain, roomDef, roomGain, scene, type RoomDef, type Shell } from './gfx'
import { measure, solid, Thing, things, type Opts } from './phys'
import { drawerLabel, print, show, type Pen, type Print } from './prints'
import { sound } from './sound'
import { duck } from './duck'
import { once, state } from './game'
import { Sheets, sheets } from './fx'
import { babies, type Pad } from './babies'
import { breathe, warm } from './warm'

export abstract class Room {
  def: RoomDef
  x0: number
  w: number
  shell!: Shell
  things: Thing[] = []
  extra = new THREE.Group()
  state: 'none' | 'loading' | 'ready' = 'none'
  live = false
  pads: Pad[] = []
  visits = 0
  abstract models: string[]
  /** Voice lines worth having ready. */
  lines: string[] = []
  noises: string[] = []
  /** Lines that belong to a place: said when the duck is near and nobody is talking. [x, how near, line] */
  spots: [number, number, string][] = []
  /** Things he built that can be opened from here: [x, how near, fact]. */
  real: [number, number, string][] = []
  music = 'caper'
  /** On the drawer, and in the headline when the duck walks in. */
  abstract label: [string, string]
  abstract title: [string, string]
  constructor(public id: string) { this.def = roomDef(id); this.x0 = this.def.x; this.w = this.def.w }
  abstract build(): void | Promise<void>
  /** 60 times a second while the duck is near. */
  tick(_h: number) {}
  /** Every drawn frame while it can be seen. */
  frame(_dt: number, _t: number) {}
  enter() {}
  /** After "tidy up". */
  tidy() {}

  async load(fast = false) {
    if (this.state !== 'none') return
    this.state = 'loading'
    try {
      const [shell] = await Promise.all([loadShell(this.def), loadAll([...new Set(this.models)])])
      this.shell = shell; shell.root.visible = this.extra.visible = false; scene.add(shell.root, this.extra)      // nobody sees it half built
      const x = this.x0, w = this.w, closed = (this.def as { closed?: string }).closed
      shell.root.position.x = x
      for (const [a, b, shut] of [[x, x + 0.2, closed === 'left'], [x + w - 0.2, x + w, closed === 'right']] as const) {
        if (shut) solid(a - 0.6, b, 0, 12.5, -5, 2.4, 0)
        else { solid(a, b, 0, 12.5, -5, -1.35, 0); solid(a, b, 0, 12.5, 1.35, 2.4, 0); solid(a, b, 2.9, 12.5, -1.35, 1.35, 0) }
      }
      for (const s of this.def.steps as { x: number; w: number; h: number; z: number; d: number }[]) solid(x + s.x, x + s.x + s.w, 0, s.h, s.z - s.d / 2, s.z + s.d / 2, 0.5)
      this.card('label', drawerLabel(...this.label))
      for (const m of new Set(this.models)) { measure(m); await breathe() }
      await this.build()
      this.sleep()
      await warm(fast)
      this.state = 'ready'
    } catch (e) { this.state = 'none'; throw e }
  }
  wake() {
    if (this.live || this.state !== 'ready') return
    this.live = true; this.shell.root.visible = this.extra.visible = true
    for (const t of this.things) if (!t.away) { t.group.visible = true; t.body?.setEnabled(true); if (!t.broken && t.body?.isDynamic()) t.body.sleep() }
    for (const p of this.pads) babies.pads.add(p)
    sound.warmLines(this.lines); for (const n of this.noises) sound.warm(n)
  }
  /** Only what the picture needs: drawn, but its bodies rest. */
  sleep() {
    this.live = false; this.shell.root.visible = this.extra.visible = false
    for (const p of this.pads) babies.pads.delete(p)
    for (const t of this.things) { t.group.visible = false; t.body?.setEnabled(false) }
  }
  look(on: boolean) { if (this.state !== 'ready') return; this.shell.root.visible = this.extra.visible = on; for (const t of this.things) t.group.visible = on && !t.away }

  // ——— building
  /** Throws the duck and the small ones back up. */
  bouncy(t: Thing, up: number, hit: (v: number) => void = () => {}, small = up * 0.75) {
    const top = t.b.p.y + t.mid.y + t.half.y
    t.onLand = (v) => { if (v < 3) return; duck.launch(duck.vx, up); t.jiggle(1); hit(v) }
    this.pads.push({ x0: t.x - t.half.x, x1: t.x + t.half.x, y: top, z0: t.pos.z - t.half.z, z1: t.pos.z + t.half.z, up: small, hit: () => t.jiggle(0.4) })
  }
  put(name: string, o: Opts, group?: THREE.Group) { const t = new Thing(name, this.id, this.x0, o, group); t.group.visible = false; t.body?.setEnabled(false); this.things.push(t); things.add(t); return t }
  /** Model without a body, in this room's light. */
  prop(name: string, x: number, y: number, z: number, turn = 0, scale = 1) { const g = make(name, this.id); g.position.set(this.x0 + x, y, z); g.rotation.y = (turn * Math.PI) / 180; g.scale.setScalar(scale); this.extra.add(g); return g }
  /** One part of a model as a thing of its own. */
  piece(name: string, part: string, o: Opts) {
    const src = make(name, this.id), p = src.getObjectByName(part)!, g = new THREE.Group()
    p.position.set(0, 0, 0); g.add(p)
    const b = new THREE.Box3().setFromObject(g, true)     // stand it on its own foot
    p.position.set(-(b.min.x + b.max.x) / 2, -b.min.y, -(b.min.z + b.max.z) / 2)
    return this.put(name + '-' + part, o, g)
  }
  /** Something simple enough to be a box: a plank, a sign, a sheet of card. */
  slab(w: number, h: number, d: number, m: THREE.MeshStandardMaterialParameters | THREE.Material | THREE.Material[], o: Opts) {
    const g = new THREE.Group(), mat = Array.isArray(m) || (m as THREE.Material).isMaterial ? (m as THREE.Material) : plain(this.id, m as THREE.MeshStandardMaterialParameters)
    const mesh = new THREE.Mesh(boxGeo(w, h, d), mat); mesh.position.y = h / 2; mesh.castShadow = mesh.receiveShadow = true; g.add(mesh)
    return this.put('slab', o, g)
  }
  /** A board, a sheet, a screen: a print on the front, plain edges. */
  sign(w: number, h: number, d: number, tex: THREE.Texture, o: Opts, lit = 0, edge = '#1b1c20', rough = 0.7) {
    const f = plain(this.id, lit ? { color: '#050506', emissiveMap: tex, emissive: '#ffffff', emissiveIntensity: lit, roughness: 0.2 } : { map: tex, roughness: rough })
    return this.slab(w, h, d, [f, plain(this.id, { color: edge, roughness: 0.6 })], o)
  }
  card(name: string, p: Print, lit = 0) { const m = this.shell.cards.get(name); if (m) show(m, p.tex, lit); return p }
  print(w: number, h: number, f?: (g: Pen, w: number, h: number) => void) { return print(w, h, f) }
  /** Where the duck is, in this room's own numbers. */
  get dx() { return duck.x - this.x0 }
  near(x: number, r: number) { return Math.abs(this.dx - x) < r }
  speak() {
    if (sound.busy) return
    for (const [x, r, id] of this.spots) if (!state.said.has(id) && this.near(x, r)) { once(id, { wait: 1 }); return }
  }
  /** The room's name: one thing per letter, at the places the word gives them. */
  word(name: string, cx: number, y: number, z: number, K: number, o: Partial<Opts> = {}): Thing[] {
    const src = make(name, this.id), out: Thing[] = []
    src.updateMatrixWorld(true)
    const b = new THREE.Box3()
    for (let i = 0; ; i++) {
      const p = src.getObjectByName('L' + i)
      if (!p) return out
      b.setFromObject(p, true)
      out.push(this.piece(name, 'L' + i, { at: [cx + ((b.min.x + b.max.x) / 2) * K, y + b.min.y * K, z], scale: K, mass: 1.2, sound: 'metal', shape: 'hull', ...o }))
    }
  }
  /** Draws on a part of a thing that is made to be drawn on. */
  face(t: Thing, mat: string, p: Print, lit = 0) { for (const m of meshes(t.group, mat)) show(m, p.tex, lit); return p }
  /** Sheets, cards, tickets: they live and sleep with the room. */
  leaves(tex: THREE.Texture | null, w: number, h: number, n: number, color?: string) { const s = new Sheets(this.id, tex, w, h, n, color, this.x0 - 8, this.x0 + this.w + 8); sheets.push(s); return s }
  /** Turns the room's baked light up or down with its lamps. */
  private bright = 1
  dim(k: number) {
    if (Math.abs(k - this.bright) < 0.002) return
    this.bright = k; roomGain.set(this.id, k)
    for (const m of this.shell.mats.values()) if (m.lightMap) m.lightMapIntensity = (m.userData.lm ??= m.lightMapIntensity) * k
  }
  get light() { return this.bright }
}
const geos = new Map<string, THREE.BufferGeometry>()
/** A box with worn edges. */
export function boxGeo(w: number, h: number, d: number, r = 0.03) {
  const k = [w, h, d, r].join()
  let g = geos.get(k)
  if (!g) {
    const s = Math.min(r, w * 0.3, h * 0.3, d * 0.3), shape = new THREE.Shape()
    const a = w / 2 - s, b = h / 2 - s
    shape.moveTo(-a, -b); shape.lineTo(a, -b); shape.lineTo(a, b); shape.lineTo(-a, b); shape.closePath()
    g = new THREE.ExtrudeGeometry(shape, { depth: d - 2 * s, bevelSize: s, bevelThickness: s, bevelSegments: 2, steps: 1, curveSegments: 1 })
    g.translate(0, 0, -(d / 2 - s))
    const p = g.getAttribute('position'), n = g.getAttribute('normal'), uv = g.getAttribute('uv')
    for (let i = 0; i < p.count; i++) {
      const nx = Math.abs(n.getX(i)), ny = Math.abs(n.getY(i)), nz = Math.abs(n.getZ(i))
      if (nz >= nx && nz >= ny) uv.setXY(i, p.getX(i) / w + 0.5, 0.5 - p.getY(i) / h); else if (ny > nx) uv.setXY(i, p.getX(i) / w + 0.5, p.getZ(i) / d + 0.5); else uv.setXY(i, p.getZ(i) / d + 0.5, 0.5 - p.getY(i) / h)
    }
    geos.set(k, g)
  }
  return g
}
