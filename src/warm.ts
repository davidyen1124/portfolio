// Nothing may be new to the graphics chip while somebody is playing: a program that is built in the middle of a frame stops the picture for a
// second. So before a room is shown, its programs are built in the background, its pictures go up, and everything in it is drawn once, a few
// things per frame, where the camera does not look.
import * as THREE from 'three'
import { camera, renderer, scene, stroke, view } from './gfx'

export const nextFrame = () => new Promise<void>((ok) => requestAnimationFrame(() => ok()))
/** ms: how much of a frame the work behind the game may take. Nobody plays while the first room loads. */
export const pace = { ms: 40, frame: 0 }
let from = 0, frame = -1
/** Between two pieces of heavy work: lets a picture through when this one has had enough. */
export async function breathe() {
  if (frame !== pace.frame) { frame = pace.frame; from = performance.now(); return }
  if (performance.now() - from < pace.ms) return
  await nextFrame(); frame = pace.frame; from = performance.now()
}

const mats = (m: THREE.Mesh) => (Array.isArray(m.material) ? m.material : [m.material])
// The shadow pass picks its own material inside three.js, and would build its program on the spot: this is the same choice (WebGLShadowMap,
// getDepthMaterial), made early. Programs are shared by what they do, so the shadow pass finds these.
const SIDE = { [THREE.FrontSide]: THREE.BackSide, [THREE.BackSide]: THREE.FrontSide, [THREE.DoubleSide]: THREE.DoubleSide } as const
const depths = new Map<string, THREE.MeshDepthMaterial>()
function depth(o: THREE.Mesh, src: THREE.Material): THREE.Material {
  const m = src as THREE.MeshStandardMaterial, side = m.shadowSide ?? SIDE[m.side], own = o.customDepthMaterial as THREE.MeshDepthMaterial | undefined
  if (own) { own.side = side; own.map = m.map; return own }
  const k = [side, m.map?.channel ?? '', m.alphaMap?.channel ?? '', m.alphaTest].join()
  let d = depths.get(k)
  if (!d) { d = new THREE.MeshDepthMaterial(); d.side = side; d.map = m.map; d.alphaMap = m.alphaMap; d.alphaTest = m.alphaTest; depths.set(k, d) }
  return d
}
const shade = new THREE.WebGLRenderTarget(4, 4)
/** Starts building every program these meshes need, and comes back when the last one is finished. */
async function programs(all: THREE.Mesh[]) {
  const wait: Promise<unknown>[] = []
  for (let i = 0; i < all.length; i += 6) {
    const some = all.slice(i, i + 6), group = (l: THREE.Mesh[]) => ({ traverse: (f: (o: THREE.Object3D) => void) => l.forEach(f), traverseVisible() {} }) as unknown as THREE.Object3D
    wait.push(renderer.compileAsync(group(some), camera, scene))
    const cast = some.filter((o) => o.castShadow), was = cast.map((o) => o.material)
    if (cast.length) {
      cast.forEach((o) => (o.material = depth(o, mats(o)[0]))); renderer.setRenderTarget(shade)
      wait.push(renderer.compileAsync(group(cast), camera, scene))
      renderer.setRenderTarget(null); cast.forEach((o, k) => (o.material = was[k]))
    }
    await breathe()
  }
  await Promise.all(wait)
}
/** What makes the chip set itself up anew: the program, the shape of the geometry's data, how it is blended. */
function kind(o: THREE.Mesh) {
  const g = o.geometry, a = Object.entries(g.attributes).map(([n, q]) => n + q.itemSize + (q as THREE.BufferAttribute).array.constructor.name + ((q as THREE.BufferAttribute).normalized ? 'n' : '')).sort().join()
  return a + o.castShadow + mats(o).map((m) => (renderer.properties.get(m) as { currentProgram?: { id: number } }).currentProgram?.id + '' + m.blending + m.transparent + m.side + m.depthWrite).join()
}
const done = new WeakSet<THREE.Object3D>(), known = new Set<string>()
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
          const c = o.frustumCulled, d = o.castShadow; o.frustumCulled = false; o.castShadow = d && shadow; undo.push(() => { o.frustumCulled = c; o.castShadow = d })
        }
        for (const r of roots) r.traverse((c) => { if ((c as THREE.Mesh).isMesh && !on.has(c)) { const k = c.layers.mask; c.layers.set(30); undo.push(() => (c.layers.mask = k)) } })
      },
      after() { while (undo.length) undo.pop()!(); ok() },
    })
  })
}
let line: Promise<unknown> = Promise.resolve()
const ball = new THREE.Sphere()
/** Near enough to the first picture to be in it. */
function near(o: THREE.Mesh) {
  if ((o as THREE.InstancedMesh).isInstancedMesh) return o.visible
  if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere()
  ball.copy(o.geometry.boundingSphere!).applyMatrix4(o.matrixWorld); return Math.abs(ball.center.x - view.x) - ball.radius < view.vw / 2 + 3
}
/** Everything in the scene that has not been drawn yet. fast: nobody is watching, and only what is in the first picture. */
export function warm(fast = false) {
  const all: THREE.Mesh[] = [], tex = new Set<THREE.Texture>()
  if (fast) scene.updateMatrixWorld()
  scene.traverse((o) => { if ((o as THREE.Mesh).isMesh && !done.has(o) && (!fast || near(o as THREE.Mesh))) { done.add(o); all.push(o as THREE.Mesh) } })
  if (!all.length) return line
  for (const o of all) for (const m of mats(o)) for (const v of Object.values(m)) if ((v as THREE.Texture)?.isTexture && !(v as THREE.Texture).isRenderTargetTexture && (v as THREE.Texture).image) tex.add(v as THREE.Texture)
  const built = programs(all), go = () => show(all, tex, built, fast)      // the pictures go up while the programs are being built
  return (line = line.then(go, go))
}
async function show(all: THREE.Mesh[], tex: Set<THREE.Texture>, built: Promise<void>, fast: boolean) {
  for (const t of tex) { renderer.initTexture(t); await breathe() }
  await built
  const rest = [...all]
  while (rest.length) {
    const batch: THREE.Mesh[] = []; let fresh = 0, n = 0
    // one new kind of thing per frame; what is like something that was drawn before only has to send its shape
    for (let i = 0; i < rest.length && batch.length < (fast ? 60 : 10) && n < (fast ? 2e5 : 14000); i++) {
      const k = kind(rest[i]); if (!known.has(k)) { if (fresh >= (fast ? 12 : 1)) continue; fresh++; known.add(k) }
      n += rest[i].geometry.getAttribute('position').count; batch.push(rest[i]); rest.splice(i--, 1)
    }
    if (fresh && !fast) await once(batch, false)      // its shadow is another program: the next frame
    await once(batch, true)
  }
}
