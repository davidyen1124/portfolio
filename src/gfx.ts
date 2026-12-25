// Renderer, camera, the quality setting, loading. The camera slides along the lane and never turns: the picture is shifted, not tilted,
// so everything that stands upright stays upright.
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js'
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { eye } from './actor'
import { clamp, damp, lerp, max, min, url } from './util'

export const coarse = matchMedia('(pointer: coarse)').matches
export const canvas = document.querySelector<HTMLCanvasElement>('#stage')!
export const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', alpha: false, stencil: false })
renderer.toneMapping = THREE.NeutralToneMapping
renderer.shadowMap.enabled = true
renderer.shadowMap.type = THREE.PCFShadowMap
renderer.setClearColor('#f4efe6')
renderer.debug.checkShaderErrors = import.meta.env.DEV      // asking a program for its errors waits until it is built
export const scene = new THREE.Scene()
export const camera = new THREE.PerspectiveCamera(28, 1, 1, 260)

// ——— quality: one setting that watches the clock (resolution, shadow size, how many ostriches)
export const Q = { level: 1, px: 1, birds: 12 }
const dpr = () => min(devicePixelRatio || 1, coarse ? 2 : 2)
let slow = 0, quick = 0, avg = 16
export function quality(l: number) {
  Q.level = clamp(l, 0, 3) as number; Q.px = [0.8, 1.15, 1.5, 2][Q.level]; Q.birds = [7, 10, 13, 16][Q.level]
  const s = [1024, 1024, 2048, 2048][Q.level]; if (sun.shadow.mapSize.x !== s) { sun.shadow.mapSize.set(s, s); sun.shadow.map?.dispose(); sun.shadow.map = null as never }
  size()
}
/** Called with the length of every frame while somebody plays. */
export function measure(ms: number) {
  if (ms > 120) return
  avg = lerp(avg, ms, 0.05); slow = avg > 19.5 ? slow + ms : 0; quick = avg < 17.4 ? quick + ms : 0
  if (slow > 1800 && Q.level > 0) { quality(Q.level - 1); slow = quick = 0; avg = 16; tried = Q.level + 1 } else if (quick > 9000 && Q.level < 3 && Q.level + 1 < tried) { quality(Q.level + 1); quick = 0 }
}
let tried = 9

// ——— camera
export const view = { x: 0, y: 0, zoom: 1, shake: 0, w: 11, h: 6.4, aspect: 1.7, tall: false, ground: 0.22, lead: 0.12, roll: 0, /** Lifts the ground on the screen (a share of its height), for what stands under it. */ rise: 0 }
const EYE_Y = 3.2, EYE_Z = 13.5
export function size() {
  const w = innerWidth, h = innerHeight; renderer.setPixelRatio(min(dpr(), Q.px)); renderer.setSize(w, h, false); view.aspect = w / h; view.tall = view.aspect < 1.15
}
let shk = 0
/** How many metres high the picture is at zoom 1. view.h follows it one frame later: whoever plans a shot right after the phone was turned asks here. */
export const base = () => view.tall ? clamp(7.5 / view.aspect, 7.5, 14) : clamp(12 / view.aspect, 6.1, 9.5)
export function frame(dt: number, t: number) {
  view.h = base() * view.zoom; view.w = view.h * view.aspect
  view.ground = view.tall ? lerp(0.24, 0.31, clamp((1.15 - view.aspect) / 0.5)) : 0.235
  view.ground += view.rise
  shk = damp(shk, 0, 5, dt); if (view.shake) { shk = max(shk, view.shake); view.shake = 0 }
  const sx = Math.sin(t * 61) * 0.09 * shk, sy = Math.sin(t * 73 + 1) * 0.11 * shk
  camera.position.set(view.x + sx, EYE_Y + view.y + sy, EYE_Z); eye.copy(camera.position)
  // which height is in the middle of the picture, at the lane
  const mid = view.h * (0.5 - view.ground), top = view.h / 2 + (mid - EYE_Y), bot = top - view.h, n = camera.near / EYE_Z
  camera.aspect = view.aspect; camera.fov = 2 * Math.atan(view.h / 2 / EYE_Z) * 180 / Math.PI
  camera.projectionMatrix.makePerspective(-view.w / 2 * n, view.w / 2 * n, top * n, bot * n, camera.near, camera.far, camera.coordinateSystem); camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert()
  camera.rotation.z = view.roll; camera.updateMatrixWorld()
  key.lerp(aim, 1 - Math.exp(-6 * dt)).normalize(); sun.target.position.set(view.x + 1, 1.5 + view.y, -2.5); sun.position.copy(sun.target.position).addScaledVector(key, 30); sun.target.updateMatrixWorld(); sun.updateMatrixWorld()
}
camera.matrixAutoUpdate = true

// ——— the one light that throws shadows: only the drawn animals and moving pieces cast, the worlds' own shadows are baked
export const key = new THREE.Vector3(-0.4, 0.8, 0.45).normalize()
/** Where it is going to come from: it turns there, it doesn't jump. */
export const aim = key.clone()
export const sun = new THREE.DirectionalLight('#fff', 1)
sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.012; sun.shadow.radius = 2.2
{ const c = sun.shadow.camera; c.left = -13; c.right = 13; c.top = 9; c.bottom = -9; c.near = 5; c.far = 60 }
scene.add(sun, sun.target)

// ——— loading
void MeshoptDecoder.useWorkers?.(2)
export const ktx2 = new KTX2Loader().setTranscoderPath(url('basis/')).detectSupport(renderer)
export const gltf = new GLTFLoader().setKTX2Loader(ktx2).setMeshoptDecoder(MeshoptDecoder)
export const hdr = new HDRLoader()
export const aniso = min(8, renderer.capabilities.getMaxAnisotropy())
/** A picture that is unpacked off the main thread. */
export async function picture(f: string, srgb = true, flip = false): Promise<THREE.Texture> {
  const r = await fetch(url(f)); if (!r.ok) throw new Error(r.status + ' ' + f)
  const t = new THREE.Texture(await createImageBitmap(await r.blob(), { imageOrientation: flip ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
  t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t
}
/** Work around single pictures (src/warm.ts). */
export const stroke: { before(): void; after(): void }[] = []
export function render() { const s = stroke.splice(0); for (const q of s) q.before(); renderer.render(scene, camera); for (const q of s) q.after() }
addEventListener('resize', size)
quality(coarse ? 1 : 2)
