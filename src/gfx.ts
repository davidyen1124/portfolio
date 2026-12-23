// Renderer, camera, light and materials. The rooms' surfaces carry baked light (public/l); the key light and the ceiling spots are
// real time, because everything on the shelf moves and has to throw its shadow.
import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js'
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import rooms from './rooms.json'
import ranges from './light.json'
import tiles from './tiles.json'
import { pace } from './warm'
import { clamp, coarse, ease, lerp, rad, url } from './util'

export type RoomDef = (typeof rooms)[number]
export const ROOMS = rooms as RoomDef[]
export const roomDef = (id: string) => ROOMS.find((r) => r.id === id)!
export const roomAt = (x: number) => ROOMS.find((r) => x >= r.x && x < r.x + r.w) ?? (x < 0 ? ROOMS[0] : ROOMS[ROOMS.length - 1])

const phone = coarse && Math.min(screen.width, screen.height) < 600
export const canvas = document.querySelector<HTMLCanvasElement>('#stage')!
export const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', alpha: false })
renderer.toneMapping = THREE.NeutralToneMapping
renderer.toneMappingExposure = 1.0
renderer.shadowMap.enabled = true
renderer.shadowMap.type = THREE.PCFShadowMap
renderer.setClearColor('#0c0b0a')
renderer.debug.checkShaderErrors = import.meta.env.DEV      // asking a program for its errors waits until it is built
export const scene = new THREE.Scene()
export const camera = new THREE.PerspectiveCamera(24, 1, 2, 60)

// ——— loading
const manager = new THREE.LoadingManager()
void MeshoptDecoder.useWorkers?.(2)
const ktx2 = new KTX2Loader(manager).setTranscoderPath(url('basis/')).detectSupport(renderer)
const gltf = new GLTFLoader(manager).setKTX2Loader(ktx2).setMeshoptDecoder(MeshoptDecoder)
const hdr = new HDRLoader(manager)
const pmrem = new THREE.PMREMGenerator(renderer)
const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy())

/** On a phone the biggest mip of a 1024 picture is never looked at: leave it out of the GPU's memory. */
function trim(t: THREE.Texture | null) {
  if (!t) return
  t.anisotropy = aniso
  const c = t as THREE.CompressedTexture
  if (phone && c.isCompressedTexture && !c.userData.trimmed && c.mipmaps!.length > 4 && c.mipmaps![0].width >= 1024) {
    c.mipmaps!.shift()
    c.image = { ...c.image, width: c.mipmaps![0].width, height: c.mipmaps![0].height }
    c.userData.trimmed = true
  }
}

const cache = new Map<string, Promise<THREE.Group>>()
export function load(name: string): Promise<THREE.Group> {
  let p = cache.get(name)
  if (!p) {
    p = gltf.loadAsync(url(`m/${name}.glb`)).then((g) => {
      g.scene.traverse((o) => {
        const m = o as THREE.Mesh
        if (!m.isMesh) return
        const s = m.material as THREE.MeshStandardMaterial
        for (const t of [s.map, s.normalMap, s.roughnessMap, s.metalnessMap, s.aoMap, s.emissiveMap]) trim(t)
      })
      return g.scene
    })
    cache.set(name, p)
  }
  return p
}
const ready = new Map<string, THREE.Group>()
export async function loadAll(names: string[]) { await Promise.all(names.map(async (n) => ready.set(n, await load(n)))) }

// ——— materials
interface RoomLight { env: THREE.Texture; k: number }
const lights = new Map<string, RoomLight>()
export async function loadEnv(id: string) {
  if (lights.has(id)) return
  const t = await hdr.loadAsync(url(`e/${id}.hdr`))
  t.mapping = THREE.EquirectangularReflectionMapping
  lights.set(id, { env: pmrem.fromEquirectangular(t).texture, k: 1 })
  t.dispose()
}
/** What a room is mirrored in. */
export const roomEnv = (id: string) => lights.get(id)?.env ?? null
const mats = new Map<string, THREE.Material>()
const SPECIAL = /^(glass|screen|print|glow|tint)/
/** How much of the baked shade is used. Things fall over, and an underside baked on a table is black; what was baked inside a glass is black all round. */
const CLOSED: Record<string, number> = { boba: 0.3, jar: 0.2, hourglass: 0.35, counter: 0.5 }
/** Warm lamps turn the scan's yellow into orange: this puts the yellow back (not on the bill), and a toy this bright is never quite dark. */
export const RUBBER = `{ float yel = smoothstep(.12, .26, (diffuseColor.g - diffuseColor.b) / max(diffuseColor.r, .001)); diffuseColor.g = mix(diffuseColor.g, min(diffuseColor.g * 1.42, diffuseColor.r * .9), yel); }`
export const LIT = 'totalEmissiveRadiance = diffuseColor.rgb * .15;'
/** The scan's own material with the room's reflections. */
function dress(src: THREE.MeshStandardMaterial, room: string, own: boolean) {
  const key = src.uuid + room
  if (!own && mats.has(key)) return mats.get(key)!
  let m: THREE.MeshStandardMaterial
  const env = lights.get(room)?.env ?? null
  const n = src.name
  if (n === 'glass' || /_glass$/.test(n)) {
    m = new THREE.MeshStandardMaterial({ color: '#e8f0f2', roughness: 0.05, metalness: 0, transparent: true, opacity: 1, depthWrite: false, envMapIntensity: 1.5, side: THREE.DoubleSide })
    // clear in the middle, dense at the edge, and a highlight is never see-through
    m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'float rim = pow(1. - abs(dot(normalize(normal), normalize(vViewPosition))), 3.);\n diffuseColor.a = clamp(mix(.045, .55, rim) + dot(totalSpecular, vec3(.33)) * .9, 0., .95);\n#include <opaque_fragment>') }
    m.customProgramCacheKey = () => 'glass'
  } else if (n === 'screen') m = new THREE.MeshStandardMaterial({ color: '#050506', roughness: 0.16, emissive: '#ffffff', emissiveIntensity: 0 })
  else if (n.startsWith('print')) m = new THREE.MeshStandardMaterial({ color: '#efe9dc', roughness: 0.78 })
  else if (n === 'glow') m = new THREE.MeshStandardMaterial({ color: '#301a08', roughness: 0.3, emissive: '#ffb45e', emissiveIntensity: 1 })
  else { m = src.clone(); m.aoMapIntensity = CLOSED[n] ?? 0.72 }
  if (n === 'rubber_duck_toy') { m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\n${RUBBER}`).replace('#include <emissivemap_fragment>', LIT) }; m.customProgramCacheKey = () => 'rubber' }
  m.name = n
  m.envMap = env
  if (!own) mats.set(key, m)
  return m
}
/** A loaded model itself: to be looked at, not to be changed. */
export function model(name: string) { const g = ready.get(name); if (!g) throw new Error(`model ${name} is not loaded`); return g }
/** A copy of a loaded model for one place. Glass, screens, prints, lamps and tinted parts get their own material. */
export function make(name: string, room: string): THREE.Group {
  const g = model(name).clone(true)
  g.traverse((o) => {
    const m = o as THREE.Mesh
    if (!m.isMesh) return
    const s = m.material as THREE.MeshStandardMaterial
    m.material = dress(s, room, SPECIAL.test(s.name))
    const clear = s.name === 'glass' || /_glass$/.test(s.name)
    m.castShadow = !clear && !s.name.startsWith('print') && s.name !== 'screen'
    m.receiveShadow = !clear
    if (clear) m.renderOrder = 5
  })
  return g
}
/** A plain material that sits in the room's light. */
export function plain(room: string, p: THREE.MeshStandardMaterialParameters) {
  const m = new THREE.MeshStandardMaterial(p)
  m.envMap = lights.get(room)?.env ?? null
  return m
}
export function meshes(o: THREE.Object3D, mat: string): THREE.Mesh[] {
  const a: THREE.Mesh[] = []
  o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh && (m.material as THREE.Material).name === mat) a.push(m) })
  return a
}

// ——— the rooms' own surfaces
const tileCache = new Map<string, Promise<THREE.Texture>>()
function tile(id: string, k: 'c' | 'n' | 'r') {
  const f = `t/${id}_${k}.ktx2`
  let p = tileCache.get(f)
  if (!p) {
    p = ktx2.loadAsync(url(f)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; trim(t); t.needsUpdate = true; return t })
    tileCache.set(f, p)
  }
  return p
}
const NOIBL = THREE.ShaderChunk.lights_fragment_maps
  .replace(/iblIrradiance \+= getIBLIrradiance\( geometryNormal \);/, '')
  .replace('#include <lights_fragment_maps>', '')
function shellMaterial(m: THREE.MeshStandardMaterial, lm: THREE.Texture, range: number) {
  m.lightMap = lm
  m.lightMapIntensity = range * Math.PI
  m.onBeforeCompile = (s) => {
    // the lightmap is the only diffuse light besides the key and the spots; reflections are as bright as the place they are in
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', NOIBL + '\n#ifdef USE_LIGHTMAP\n radiance *= clamp(dot(lightMapIrradiance, vec3(.333)) * .75, 0., 1.4);\n#endif')
  }
  m.customProgramCacheKey = () => 'shell'
  return m
}
const texLoader = new THREE.TextureLoader(manager)
/** A picture that is unpacked before it gets here, not on its way to the chip. */
async function bitmap(f: string): Promise<THREE.Texture> {
  try {
    const t = new THREE.Texture(await createImageBitmap(await (await fetch(url(f))).blob(), { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
    t.needsUpdate = true; return t
  } catch { return texLoader.loadAsync(url(f)) }
}
export interface Shell { root: THREE.Group; cards: Map<string, THREE.Mesh>; mats: Map<string, THREE.MeshStandardMaterial> }
export async function loadShell(def: RoomDef): Promise<Shell> {
  const [g, lm] = await Promise.all([load('room_' + def.id), bitmap(`l/${def.id}.webp`), loadEnv(def.id)])
  lm.flipY = false; lm.colorSpace = THREE.SRGBColorSpace; lm.channel = 1; lm.generateMipmaps = false; lm.minFilter = THREE.LinearFilter
  const range = (ranges as Record<string, number>)[def.id], env = lights.get(def.id)!.env
  const out = new Map<string, THREE.MeshStandardMaterial>(), cards = new Map<string, THREE.Mesh>()
  const list: THREE.Mesh[] = []
  g.traverse((o) => { if ((o as THREE.Mesh).isMesh) list.push(o as THREE.Mesh) })
  await Promise.all(list.map(async (o) => {
    const src = o.material as THREE.MeshStandardMaterial, n = src.name, surface = (def.mat as unknown as Record<string, [string, number, string]>)[n]
    let m: THREE.MeshStandardMaterial
    if (surface) {
      const [id, , tint] = surface, [c, nn, r] = await Promise.all([tile(id, 'c'), tile(id, 'n'), tile(id, 'r')])
      const mean = (tiles as unknown as Record<string, number[]>)[id], col = new THREE.Color(tint)
      col.setRGB(col.r / mean[0], col.g / mean[1], col.b / mean[2], THREE.LinearSRGBColorSpace)
      m = new THREE.MeshStandardMaterial({ map: c, normalMap: nn, roughnessMap: r, roughness: 1, metalness: 0, color: col })
    } else if (n.startsWith('print_')) m = new THREE.MeshStandardMaterial({ color: '#e8e2d6', roughness: 0.75 })
    else if (n.startsWith('glow')) m = new THREE.MeshStandardMaterial({ color: '#000', emissive: new THREE.Color('#' + n.slice(4, 10)).lerp(tmpC.set('#fff'), 0.18), emissiveIntensity: 1.7 })      // glow<hex>_<strength>
    else m = new THREE.MeshStandardMaterial({ color: src.color, roughness: src.roughness, metalness: src.metalness })
    m.name = n; m.envMap = env
    if (!n.startsWith('glow')) shellMaterial(m, lm, range)
    o.material = m; o.receiveShadow = true; o.castShadow = false
    out.set(n, m)
    if (n.startsWith('print_')) cards.set(n.slice(6), o)
  }))
  return { root: g, cards, mats: out }
}
export { shellMaterial, tile }

// ——— light
export const key = new THREE.DirectionalLight('#ffffff', 3)
const KEY = new THREE.Vector3(-0.55, 0.95, 0.75).normalize()
key.castShadow = true
key.shadow.mapSize.set(phone ? 1024 : 2048, phone ? 1024 : 2048)
key.shadow.radius = 2.2; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03
scene.add(key, key.target)
/** The ceiling spots nearest to the duck, switched on as it arrives. */
export const spots = [0, 1].map(() => {
  const s = new THREE.SpotLight('#fff', 0, 24, rad(28), 0.75, 2)
  s.castShadow = true; s.shadow.mapSize.set(phone ? 512 : 1024, phone ? 512 : 1024); s.shadow.radius = 3; s.shadow.bias = -0.0008; s.shadow.normalBias = 0.03
  s.shadow.camera.near = 3; s.shadow.camera.far = 14
  scene.add(s, s.target)
  return { light: s, at: -1e9, power: 0 }
})
interface Lamp { x: number; color: THREE.Color; cd: number }
const lamps: Lamp[] = ROOMS.flatMap((r) => (r.spots as [number, string, number][]).map(([x, c, e]) => ({ x: r.x + x, color: new THREE.Color(c), cd: (e * 62) / (4 * Math.PI) })))
export const onLamp: { f: ((x: number) => void) | null } = { f: null }
/** The least light from the front: in the dark rooms the lamps hang over the things, and a thing needs a face. */
const FRONT = 1.25
const keyNow = { i: 3, c: new THREE.Color('#ffe6c4') }
/** Lets a room turn its key up or down (the typeface plug, the dark of midnight). */
export const roomGain = new Map<string, number>()

// the window in front of the shelf: bars nobody sees, only their shadow (the same bars as in blender/sets.py)
const gobo = new THREE.Group()
{
  const black = new THREE.MeshBasicMaterial({ color: '#000', colorWrite: false, depthWrite: false }), sh = (12 * 0.55) / 0.75
  for (const r of ROOMS) {
    if (!r.gobo) continue
    let x = -3
    while (x < r.w + 3) {
      const wide = Math.round((x + 3) / 3.1) % 4 === 3, b = new THREE.Mesh(new THREE.BoxGeometry(wide ? 2.6 : 0.26, 40, 0.2), black)
      const cx = r.x + x - sh
      b.position.set(cx, 20, 12); b.castShadow = true; gobo.add(b); x += 3.1
    }
  }
  scene.add(gobo)
}

// ——— camera
export const view = { w: 1, h: 1, vh: 8, vw: 12, portrait: false, x: 4, cy: 3, zoom: 1, /** A knock towards the shelf. */ punch: 0, shake: 0, dist: 17, quality: 1 }
export function resize() {
  const w = innerWidth, h = innerHeight, a = w / h
  const px = Math.min(devicePixelRatio || 1, 2) * view.quality
  renderer.setPixelRatio(px)
  renderer.setSize(w, h, false)
  view.w = w; view.h = h; view.portrait = a < 0.85
  view.vh = Math.min(12.2, Math.max(h < 430 ? 7.4 : 8.3, 6.9 / a))
  camera.aspect = a
}
const shakeV = new THREE.Vector3()
let lastLamp = 0
export function frame(x: number, dt: number, time: number) {
  view.x += (x - view.x) * ease(5.5, dt)
  view.punch *= Math.exp(-7 * dt)
  const vh = view.vh * view.zoom * (1 - view.punch)
  view.vw = vh * camera.aspect
  // the shelf's edge sits low in the picture; higher on a phone held upright, above the buttons and the caption (214 px)
  const low = view.portrait ? Math.max(clamp(214 / view.h, 0.255, 0.38), 0.255 + (view.zoom - 1) * 0.22) : clamp((view.h < 430 ? 100 : 116) / view.h, 0.17, 0.32)
  const cy = vh * (0.5 - low)
  view.cy = cy
  camera.fov = (2 * Math.atan(vh / 2 / view.dist) * 180) / Math.PI
  view.shake *= Math.exp(-5 * dt)
  const s = view.shake
  shakeV.set(Math.sin(time * 61) * s, Math.sin(time * 53 + 1) * s, 0)
  camera.position.set(view.x + shakeV.x, cy + 1.9 + shakeV.y, view.dist)
  camera.lookAt(view.x + shakeV.x * 0.5, cy + 0.2, 0)
  camera.updateProjectionMatrix()

  // key light: this room's colour, a shadow box that moves in whole texels so the edges don't crawl
  const r = roomAt(view.x), k = ease(4, dt)
  keyNow.i = lerp(keyNow.i, Math.max(r.key, FRONT) * (roomGain.get(r.id) ?? 1), k); keyNow.c.lerp(tmpC.set(r.keyColor), k)
  key.color.copy(keyNow.c); key.intensity = keyNow.i
  const half = view.vw / 2 + 3, cam = key.shadow.camera
  const hw = Math.min(half, 16)
  if (Math.abs(cam.right - hw) > 0.3) { cam.left = -hw; cam.right = hw; cam.top = 9; cam.bottom = -8; cam.near = 1; cam.far = 46; cam.updateProjectionMatrix() }
  const step = (2 * hw) / key.shadow.mapSize.x, sx = Math.round(view.x / step) * step
  key.target.position.set(sx, 3, 0); key.position.copy(key.target.position).addScaledVector(KEY, 30)
  gobo.visible = r.gobo || ROOMS.some((q) => q.gobo && q.x < view.x + half && q.x + q.w > view.x - half)

  // spots: the two lamps nearest to the picture's middle
  const near = lamps.map((l) => ({ l, d: Math.abs(l.x - view.x) })).filter((q) => q.d < 9).sort((p, q) => p.d - q.d).slice(0, 2).map((q) => q.l)
  for (const s of spots) if (!near.some((l) => l.x === s.at)) s.power -= dt * 5
  for (const l of near) {
    if (spots.some((s) => s.at === l.x)) continue
    const free = spots.find((s) => s.power <= 0)
    if (!free) continue
    free.at = l.x; free.power = 0.001
    free.light.color.copy(l.color); free.light.userData.cd = l.cd
    free.light.position.set(l.x, 10, -0.6); free.light.target.position.set(l.x, 0, -0.7)
    if (time - lastLamp > 0.4) { lastLamp = time; onLamp.f?.(l.x) }
  }
  for (const s of spots) {
    if (near.some((l) => l.x === s.at)) s.power = Math.min(1, s.power + dt * 2.2)
    s.power = Math.max(0, s.power)
    // an old lamp: a blink before it holds
    const f = s.power <= 0 ? 0 : s.power < 0.25 ? (Math.sin(s.power * 90) > 0 ? 0.6 : 0.1) : clamp(s.power * 1.2)
    s.light.intensity = (s.light.userData.cd ?? 0) * f
    s.light.castShadow = true
    s.light.shadow.autoUpdate = s.light.intensity > 0.01
  }
}
/** A small picture of the shelf from somewhere else (the webcam). It is drawn into a corner of the canvas and copied, just before the real picture
 *  goes over it: a render target would need its own version of every program in sight. The texture is upright and mirrored, as webcams do. */
export function feed(w: number, h: number) {
  const t = new THREE.FramebufferTexture(w, h), cam = new THREE.PerspectiveCamera(46, w / h, 0.4, 30), at = new THREE.Vector2(), c = canvas
  t.format = THREE.RGBFormat; t.internalFormat = 'RGB8'      // the canvas has no alpha, and a copy may not invent one
  t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(-1, -1); t.offset.set(1, 1)
  return { tex: t, cam, take() {
    if (c.width < w || c.height < h) return
    const k = 1 / renderer.getPixelRatio(), s = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false
    renderer.setViewport(0, 0, w * k, h * k); renderer.setScissor(0, 0, w * k, h * k); renderer.setScissorTest(true)
    renderer.render(scene, cam); renderer.copyFramebufferToTexture(t, at)
    renderer.setScissorTest(false); renderer.setViewport(0, 0, view.w, view.h); renderer.shadowMap.autoUpdate = s
  } }
}
/** For a screen that shows a feed: what comes off the canvas is a finished picture, and has to be turned back into light. */
export function developed(m: THREE.MeshStandardMaterial) {
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= sRGBTransferEOTF(texture2D(emissiveMap, vEmissiveMapUv)).rgb;') }
  m.customProgramCacheKey = () => 'developed'
  return m
}
const tmpC = new THREE.Color()
/** Something that changes the light after the room has set it. */
export const late: { f: (() => void) | null } = { f: null }
/** What has to be drawn once before it is seen (src/warm.ts). */
export const stroke: { before: () => void; after: () => void }[] = []
export const draw = () => { pace.frame++; late.f?.(); const s = stroke.shift(); s?.before(); renderer.render(scene, camera); s?.after() }
export const isPhone = phone
