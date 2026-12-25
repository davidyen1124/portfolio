// Nothing may be new to the graphics chip while somebody is playing: a program that is built in the middle of a frame stops the picture for a
// second. So before a world is shown, its programs are built in the background, its pictures go up, and everything in it is drawn once, a few
// things per frame, where nobody sees it.
import * as THREE from 'three'
import { camera, renderer, scene, stroke } from './gfx'

export const nextFrame = () => new Promise<void>((ok) => requestAnimationFrame(() => ok()))
/** ms: how much of a frame the work behind the game may take. */
export const pace = { ms: 40, frame: 0 }
let from = 0, at = -1
/** Between two pieces of heavy work: lets a picture through when this one has had enough. */
export async function breathe() {
  if (at !== pace.frame) { at = pace.frame; from = performance.now(); return }
  if (performance.now() - from < pace.ms) return
  await nextFrame(); at = pace.frame; from = performance.now()
}
const mats = (m: THREE.Mesh) => (Array.isArray(m.material) ? m.material : [m.material])
// The shadow pass picks its own material inside three.js, and would build its program on the spot: this is the same choice, made early.
const SIDE = { [THREE.FrontSide]: THREE.BackSide, [THREE.BackSide]: THREE.FrontSide, [THREE.DoubleSide]: THREE.DoubleSide } as const
const depths = new Map<string, THREE.MeshDepthMaterial>()
function depth(o: THREE.Mesh, m: THREE.Material): THREE.Material {
  if (o.customDepthMaterial) return o.customDepthMaterial
  const side = m.shadowSide ?? SIDE[m.side], k = side + ''; let d = depths.get(k); if (!d) { d = new THREE.MeshDepthMaterial(); d.side = side; depths.set(k, d) } return d
}
const shade = new THREE.WebGLRenderTarget(4, 4)
async function programs(all: THREE.Mesh[]) {
  const wait: Promise<unknown>[] = []
  for (let i = 0; i < all.length; i += 6) {
    const some = all.slice(i, i + 6), group = (l: THREE.Mesh[]) => ({ traverse: (f: (o: THREE.Object3D) => void) => l.forEach(f), traverseVisible() {} }) as unknown as THREE.Object3D
    wait.push(renderer.compileAsync(group(some), camera, scene))
    const cast = some.filter((o) => o.castShadow), was = cast.map((o) => o.material)
    if (cast.length) { cast.forEach((o) => (o.material = depth(o, mats(o)[0]))); renderer.setRenderTarget(shade); wait.push(renderer.compileAsync(group(cast), camera, scene)); renderer.setRenderTarget(null); cast.forEach((o, k) => (o.material = was[k])) }
    await breathe()
  }
  await Promise.all(wait); keep()
}
/** A program nobody uses is thrown away, and the next world would have to build it again. There are about thirty; they stay. */
let kept = new WeakSet<object>()
function keep() { for (const p of renderer.info.programs ?? []) if (!kept.has(p)) { kept.add(p); (p as unknown as { usedTimes: number }).usedTimes++ } }
/** What makes the chip set itself up anew: the program, the shape of the geometry's data, how it is blended. */
function kind(o: THREE.Mesh) {
  const a = Object.entries(o.geometry.attributes).map(([n, q]) => n + q.itemSize + (q as THREE.BufferAttribute).array.constructor.name + ((q as THREE.BufferAttribute).normalized ? 'n' : '')).sort().join()
  return a + o.castShadow + mats(o).map((m) => (renderer.properties.get(m) as { currentProgram?: { id: number } }).currentProgram?.id + '' + m.blending + m.transparent + m.side + m.depthWrite).join()
}
let done = new WeakSet<THREE.BufferGeometry>(), known = new Set<string>(), pics = new WeakSet<THREE.Texture>()
/** Draws these meshes in the next picture whatever hides them, and nothing else that was hidden. */
function once(batch: THREE.Mesh[], shadow: boolean) {
  return new Promise<void>((ok) => {
    const undo: (() => void)[] = [], on = new Set<THREE.Object3D>(batch), roots = new Set<THREE.Object3D>()
    stroke.push({
      before() {
        for (const o of batch) {
          let p: THREE.Object3D | null = o, top = o as THREE.Object3D
          while (p && p !== scene) { if (!p.visible) { const q = p; q.visible = true; undo.push(() => (q.visible = false)); top = p } p = p.parent }
          if (!top.visible || top !== o) roots.add(top)
          const c = o.frustumCulled, d = o.castShadow, w = o.position.y; o.frustumCulled = false; o.castShadow = d && shadow; if (o.matrixAutoUpdate) o.position.y = w - 400; undo.push(() => { o.frustumCulled = c; o.castShadow = d; o.position.y = w })
        }
        for (const r of roots) r.traverse((c) => { if ((c as THREE.Mesh).isMesh && !on.has(c)) { const k = c.layers.mask; c.layers.set(30); undo.push(() => (c.layers.mask = k)) } })
      },
      after() { while (undo.length) undo.pop()!(); ok() },
    })
  })
}
let line: Promise<unknown> = Promise.resolve()
/** The chip has lost everything it was given. */
export function forget() { kept = new WeakSet(); done = new WeakSet(); known = new Set(); pics = new WeakSet(); line = Promise.resolve() }
/** Everything under o that has not been drawn yet. fast: nobody is watching. */
export function warm(o: THREE.Object3D = scene, fast = false) {
  const all: THREE.Mesh[] = [], tex = new Set<THREE.Texture>()
  o.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh) return; if (!done.has(m.geometry)) { done.add(m.geometry); all.push(m) } for (const q of mats(m)) for (const u of Object.values((q as THREE.ShaderMaterial).uniforms ?? { map: { value: (q as THREE.MeshBasicMaterial).map } })) { const t = u?.value as THREE.Texture | null; if (t?.isTexture && t.image && !pics.has(t)) { pics.add(t); tex.add(t) } } })
  if (!all.length && !tex.size) return line
  const built = programs(all), go = () => show(all, tex, built, fast)
  return (line = line.then(go, go))
}
async function show(all: THREE.Mesh[], tex: Set<THREE.Texture>, built: Promise<void>, fast: boolean) {
  for (const t of tex) { renderer.initTexture(t); await breathe() }
  await built
  const rest = [...all]
  while (rest.length) {
    const batch: THREE.Mesh[] = []; let fresh = 0, n = 0
    for (let i = 0; i < rest.length && batch.length < (fast ? 60 : 10) && n < (fast ? 2e5 : 16000); i++) {
      const k = kind(rest[i]); if (!known.has(k)) { if (fresh >= (fast ? 12 : 1)) continue; fresh++; known.add(k) }
      n += rest[i].geometry.getAttribute('position').count; batch.push(rest[i]); rest.splice(i--, 1)
    }
    if (fresh && !fast) await once(batch, false)
    await once(batch, true)
  }
}
