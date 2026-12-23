import '@fontsource-variable/bricolage-grotesque'
import '@fontsource/courier-prime/400.css'
import '@fontsource/courier-prime/700.css'
import '@fontsource/instrument-serif/400.css'
import '@fontsource/instrument-serif/400-italic.css'
import './style.css'
import * as THREE from 'three'
import { ROOMS, camera, draw, frame, late, loadAll, loadEnv, onLamp, renderer, resize, scene, view } from './gfx'
import { blast, clock, events, gravity, initPhysics, solid, step, things } from './phys'
import { duck, input } from './duck'
import { babies } from './babies'
import { flocks } from './flock'
import { chaos } from './chaos'
import { hooks, once, paced, slowmo, state, tick, after } from './game'
import { noise, sound } from './sound'
import { found, headline, hudTick, offer, read, reading, ui } from './hud'
import { carry, wants } from './input'
import { burst, sheets, updateFx, puff } from './fx'
import type { Room } from './stage'
import { Now } from './rooms/now'
import { Zoom } from './rooms/zoom'
import { Typeface } from './rooms/typeface'
import { Houzz } from './rooms/houzz'
import { Yahoo } from './rooms/yahoo'
import { Choco } from './rooms/choco'
import { Dcard } from './rooms/dcard'
import { Sparks } from './rooms/sparks'
import { After1, After2, After3 } from './rooms/after'
import { End } from './rooms/end'
import { $, clamp, coarse, ease, lerp, reduced, rnd } from './util'

const now = new Now('now')
const sparksLab = new Sparks('sparks')
const rooms: Room[] = [now, new Zoom('zoom'), new Typeface('typeface'), new Houzz('houzz'), new Yahoo('yahoo'), new Choco('choco'), new Dcard('dcard'), sparksLab, new After1('after1'), new After2('after2'), new After3('after3'), new End('end')].sort((a, b) => a.x0 - b.x0)
const MIN = Math.min(...rooms.map((r) => r.x0)), MAX = Math.max(...rooms.map((r) => r.x0 + r.w))
void ROOMS

// ——— blobs: the dark under a thing that no shadow map draws
const BLOBS = 300
const blobs = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64
  const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32)
  r.addColorStop(0, 'rgba(0,0,0,.85)'); r.addColorStop(0.45, 'rgba(0,0,0,.5)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64)
  const geo = new THREE.PlaneGeometry(1, 1); geo.rotateX(-Math.PI / 2)
  const m = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, opacity: 0.62 }), BLOBS)
  m.frustumCulled = false; m.renderOrder = 1; scene.add(m); return m
})()
const M = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), C = new THREE.Vector3()
function drawBlobs() {
  let n = 0
  const put = (x: number, y: number, z: number, w: number, d: number, high: number) => { const k = clamp(1 - high / 2.2); if (k <= 0 || n >= BLOBS) return; blobs.setMatrixAt(n++, M.compose(P.set(x, y + 0.006, z), Q.identity(), S.set(w * (1 + high * 0.5), 1, d * (1 + high * 0.5)).multiplyScalar(0.6 + 0.4 * k))) }
  const half = view.vw / 2 + 3
  for (const t of things) {
    if (t.away || !t.blobSize || !t.group.visible || Math.abs(t.x - view.x) > half) continue
    C.copy(t.mid).applyQuaternion(t.group.quaternion).add(t.group.position)
    if (C.z > 2.3 || C.y < 0) continue
    // its footprint as it lies now
    const e = t.half, ax = Math.abs(P.set(1, 0, 0).applyQuaternion(t.group.quaternion).x), ay = Math.abs(P.set(0, 1, 0).applyQuaternion(t.group.quaternion).x)
    const wx = ax * e.x + ay * e.y + (1 - ax) * (1 - ay) * e.z, up = Math.abs(P.set(0, 1, 0).applyQuaternion(t.group.quaternion).y), low = C.y - (up * e.y + (1 - up) * Math.max(e.x, e.z) * 0.8)
    put(C.x, Math.max(0, t.opts.at[1] > 0.6 && !t.broken ? t.opts.at[1] : 0), C.z, wx * 2.7, lerp(Math.max(e.x, e.y) * 0.9, e.z, up) * 2.8, Math.max(0, low - (t.broken ? 0 : t.opts.at[1])))
  }
  const d = 1.35 * duck.size
  put(duck.root.position.x, duck.ground && duck.grounded ? duck.root.position.y : 0, 0, d, d, duck.grounded ? 0 : Math.max(0, duck.root.position.y))
  babies.each((x, y, z, k) => { if (z < 2.3 && y > -0.2) put(x, 0, z, 0.66 * k, 0.6 * k, Math.max(0, y)) })
  blobs.count = n; blobs.instanceMatrix.needsUpdate = true
}

// ——— what everything sounds and feels like
let loud = 0
events.bump = (t, v) => { const n = clock.t; if (n - loud < 0.02) return; loud = n; noise(t.sound, t.x, v * Math.min(1, 0.55 + t.mass * 0.18)); if (v > 13 && t.mass > 2) view.shake = Math.max(view.shake, 0.05) }
let peep = 0, chat = 0
babies.on.squeak = (x, v) => { if (clock.t - peep < 0.05) return; peep = clock.t; sound.hit('quack', x, 0.1 + v * 0.42, rnd(1.7, 2.3)); if (v > 0.5 && clock.t - chat > 0.7 && Math.random() < 0.5) { chat = clock.t; sound.bark(Math.random() < 0.7 ? 'kid' : 'uhoh', x, 0.45) } }
babies.on.wheee = (x) => { if (clock.t - chat < 0.5) return; chat = clock.t; sound.bark(Math.random() < 0.5 ? 'whee' : 'yay', x, 0.6) }
hooks.fact = (id) => {
  found(id); const x = duck.x + duck.face * 1.4
  babies.burst(2, x, 1.5, 0.2, 7); burst(x, 1.8, 0.4, 34, 7, ['#ffd257', '#ff5d73', '#7dffb0', '#79c8ff', '#fff'], 1, 0.13); view.punch = 0.035; if (state.found.size % 3 === 0) after(0.4, () => sound.bark('yay', x, 0.7))
}
wants.threw = () => { once('throw', { wait: 2 }) }
duck.on.step = () => { sound.hit('step', duck.x, 0.5, 1, 0.12); if (duck.size > 1.5) { view.shake = Math.max(view.shake, 0.09); sound.hit('heavy', duck.x, 0.5, 0.9); blast(duck.x, -0.3, 0, 2.6, 5, undefined, true) } }
duck.on.barge = () => sound.hit('quack', duck.x, 0.5, 1.25, 0.1)
duck.on.jump = (second) => { sound.hit('jump', duck.x, second ? 0.8 : 0.6, (second ? 1.25 : 1) / Math.sqrt(duck.size)); if (second && started) once('flip', { wait: 1 }) }
duck.on.land = (v, on) => {
  sound.hit(on && on.sound !== 'none' ? on.sound : 'wood', duck.x, clamp(v / 26, 0.1, 0.6)); if (v > 15) puff(duck.x, 0.1, 0.2, 5, 0.3, '#d9d0c0', 1.6, 0.18)
  const big = duck.size > 1.5; if (v > 21 || (big && v > 8)) { blast(duck.x, duck.y - 0.8, 0, big ? 7 : 3.4, big ? 12 : 6, undefined, true); view.shake = Math.max(view.shake, big ? 0.28 : 0.1); view.punch = big ? 0.05 : 0.02; sound.hit('heavy', duck.x, big ? 1 : 0.5) }
}
duck.on.quack = (big) => {
  state.quacks++
  const low = 1 / Math.sqrt(duck.size)
  if (big) { state.megas++; sound.hit('mega', duck.x, 1, low); view.shake = 0.16 + big * 0.12; view.punch = 0.07; slowmo(0.35, 0.18); puff(duck.x, 0.7, 0.3, 12, 0.7, '#f4ecdc', 7, 0.3); if (state.megas === 1) once('mega', { wait: 4 }) } else { sound.hit('quack', duck.x, 0.8, low, 0.12); view.punch = 0.015 }
  // they all answer
  after(0.16, () => { for (let i = 0; i < Math.min(big ? 7 : 3, babies.count); i++) after(i * 0.05 + rnd(0, 0.04), () => sound.hit('quack', duck.x + rnd(-3, 3), 0.3, rnd(1.6, 2.4))); for (const b of babies.list) if (b.st === 'stack') b.sv = 8 })
  for (const s of sheets) s.push(duck.x, duck.y, big ? 10 : 4, big ? 18 : 9)
}
onLamp.f = (x) => sound.hit('lamp', x, 0.7)
sound.stale = (l) => { const r = rooms.find((q) => q.lines.includes(l.id)); return !!r && (duck.x < r.x0 - 2.5 || duck.x > r.x0 + r.w + 2.5) }

// ——— loading: this room first, then the next ones, then the one behind (all of them before the fast forward)
/** Shaders and pictures of a room go to the GPU before anybody sees it, a few per frame. */
async function prepare(r: Room) {
  const roots = [r.shell.root, r.extra, ...r.things.map((t) => t.group)], was = roots.map((o) => o.visible), tex = new Set<THREE.Texture>()
  for (const o of roots) { o.visible = true; o.traverse((c) => { const m = (c as THREE.Mesh).material; for (const q of Array.isArray(m) ? m : m ? [m] : []) for (const v of Object.values(q)) if ((v as THREE.Texture)?.isTexture && !(v as THREE.Texture).isRenderTargetTexture) tex.add(v as THREE.Texture) }) }
  const done = renderer.compileAsync(scene, camera); roots.forEach((o, i) => (o.visible = was[i])); await done
  let n = 0
  for (const t of tex) { if (t.image) renderer.initTexture(t); if (++n % 3 === 0) await new Promise((ok) => requestAnimationFrame(ok)) }
}
const wanted = new Set<Room>()
let busy = false
function want(r: Room | undefined) { if (!r || r.state !== 'none') return; wanted.add(r); if (!busy) void fetchNext() }
/** One room at a time, always the one the duck gets to first. */
async function fetchNext() {
  busy = true
  while (wanted.size) {
    const x = duck.x + duck.face * 14, r = [...wanted].sort((a, b) => Math.abs(a.x0 + a.w / 2 - x) - Math.abs(b.x0 + b.w / 2 - x))[0]
    wanted.delete(r)
    try { await r.load(); await Promise.race([prepare(r), new Promise((ok) => setTimeout(ok, 5000))]) } catch { await new Promise((ok) => setTimeout(ok, 1500)) /* asked for again when the duck gets there */ }
  }
  busy = false
}
function plan(r: Room | undefined) {
  const i = r ? rooms.indexOf(r) : -1; if (i < 0) return
  const d = duck.face < 0 ? -1 : 1      // the way it is walking first
  want(rooms[i]); for (let k = 1; k <= (coarse ? 2 : 4); k++) { want(rooms[i + k * d]); if (k === 1) want(rooms[i - d]) }
  if (r === sparksLab) rooms.forEach(want)
}
let here: Room | undefined
export { rooms }
const roomOf = (x: number) => rooms.find((q) => x >= q.x0 && x < q.x0 + q.w)
function manage() {
  const x = duck.x, half = view.vw / 2 + 1
  for (const r of rooms) {
    if (r.state !== 'ready') continue
    const seen = view.x + half > r.x0 && view.x - half < r.x0 + r.w, close = x > r.x0 - 7 && x < r.x0 + r.w + 7
    if (close && !r.live) r.wake(); else if (!close && r.live) r.sleep()
    if (!r.live) r.look(seen)
  }
  const r = roomOf(x)
  if (r?.state === 'none') plan(r)
  if (r && r !== here && r.state === 'ready') { here = r; plan(r); chaos.tune = r.music; if (rolling) return; r.visits++; r.enter(); if (started) headline(r.title[0], r.title[1]); if (chaos.now !== 'dark') void sound.play(r.music) }
}

ui.tidy = () => { chaos.tidy(); gravity(-42); duck.grow(1); babies.big = 1; for (const t of things) t.reset(); for (const f of flocks) f.clear(); for (const r of rooms) if (r.state === 'ready') { r.tidy(); const on = r.live; r.live = !on; on ? r.wake() : r.sleep() } for (const s of sheets) s.clear(); state.said.clear() }
ui.home = () => { read(false); duck.teleport(3.2); view.x = 3.2; plan(now) }

// ——— fast forward: from the first year, over everything on the way, to after hours
const ff = $('#ff'), ffYear = $('#ff span')
let rolling = false
sparksLab.onPlay = () => {
  if (rolling) return
  rooms.forEach(want); rolling = state.quiet = true; sound.hush(); void sound.play(''); sound.hit('ff', duck.x, 1); ff.classList.add('in')
  const from = duck.x, to = rooms[0].x0 + 3, T = reduced ? 2.5 : 7.5
  let t = 0, bump = 0
  const wait = () => rooms.every((r) => r.state === 'ready')
  duck.carried = (h) => {
    if (!wait() && t > 0.4) { duck.y = 3 + Math.sin(clock.t * 3) * 0.3; return }
    t += h; const k = Math.min(1, t / T), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2
    const x = lerp(from, to, e), v = Math.abs(x - duck.x)
    duck.x = x; duck.y = 0.7 + Math.min(3.2, t * 6) * (1 - Math.max(0, (k - 0.93) / 0.07)) + Math.sin(t * 5) * 0.7 * Math.min(1, t); duck.face = -1; duck.spin = 0; duck.z = 0; tumble += v * 0.55
    if ((bump += v) > 6) { bump = 0; blast(x, 0.8, -0.6, 4.2, 11, undefined, true); sound.hit(['wood', 'metal', 'glass', 'plastic', 'cardboard'][(Math.random() * 5) | 0], x, 0.8) }
    if (k === 1) { duck.carried = null; rolling = state.quiet = false; tumble = 0; duck.teleport(to, 1); view.shake = 0.15; ff.classList.remove('in'); here = undefined; after(0.5, () => once('ff', { urgent: true })) }
  }
}
let tumble = 0

let last = 0, idle = 0, started = false, camX = 8
function begin() {
  if (started || !ready) return
  started = true; document.body.classList.add('playing'); $('#start').inert = true
  after(0.15, () => once('hello', { wait: 1 })); babies.burst(5, 2.4, 1.6, -0.3, 7); headline('David Yen', 'full-stack engineer')
}
wants.first = () => { begin(); idle = 0 }
const lead = () => view.vw * (view.portrait ? 0.16 : 0.2)
function loop(ms: number) {
  requestAnimationFrame(loop)
  const dt = Math.min(0.05, (ms - last) / 1000 || 0.016); last = ms
  if (reading()) return
  const wt = paced(dt)
  tick(wt); sound.tick(dt)
  const k = step(wt, (h) => {
    duck.tick(h); carry(); babies.step(h); chaos.step(h, started)
    for (const f of flocks) f.step(h, duck.x, duck.y, duck.vx, duck.size)
    if (duck.x < MIN + 0.9) duck.teleport(MIN + 0.9, duck.y); if (duck.x > MAX - 0.9) duck.teleport(MAX - 0.9, duck.y)
    // nobody walks into a year that has not arrived yet
    if (!duck.carried) for (const s of [-1, 1]) { const q = roomOf(duck.x + s * 0.9), at = roomOf(duck.x); if (q && at && q !== at && q.state !== 'ready') { duck.teleport(s > 0 ? q.x0 - 0.92 : q.x0 + q.w + 0.92, duck.y); want(q) } }
    for (const r of rooms) if (r.live && !rolling) { r.tick(h); r.speak() }
  })
  for (const f of flocks) f.after()
  if (duck.mode === 'held') once('held', { wait: 1 })
  duck.talk = sound.speaking ? sound.level() : duck.mime ? Math.max(0, Math.sin(clock.t * 19) * Math.sin(clock.t * 7.3)) : 0
  duck.pose(k, dt)
  if (rolling) { duck.root.rotation.z = tumble; duck.root.position.y += 0.58 - Math.cos(tumble) * 0.58; ffYear.textContent = here?.title[1] ?? '' }
  const t = clock.t
  for (const r of rooms) if (r.state === 'ready' && r.shell.root.visible) r.frame(wt, t)
  const at = here?.id ?? 'now'; babies.draw(k, wt, at); for (const f of flocks) f.draw(k, wt); chaos.frame(wt)
  // the camera looks ahead; before the first step it stands back to read the name
  const x = duck.root.position.x, home = 7.6
  const intro = !duck.moved && here?.id === 'now' && x < 6
  view.zoom = lerp(view.zoom, intro ? (view.portrait ? 1.24 : 1.06) : 1 + Math.max(0, duck.size - 1) * 0.16, ease(1.8, dt))
  camX = intro ? home - (view.portrait ? 0.6 : 0) : x + duck.face * lead()
  const half = view.vw / 2 - 0.6
  if (rolling) view.x = x + 0.12 * view.vw
  frame(clamp(camX, Math.min(MIN + half, 0), Math.max(MAX - half, MAX / 2)), dt, t)
  updateFx(wt); drawBlobs(); manage()
  hudTick(); offer((!rolling && here?.real.find(([q, r]) => Math.abs(x - here!.x0 - q) < r)?.[2]) || '')
  if (duck.sugar > 0) { if (Math.random() < dt * 40) burst(x, duck.root.position.y + rnd(0.2, 0.9), 0.1, 1, 1.6, ['#ffd257', '#ff8fbd', '#79c8ff', '#9be38a'], 0.7, 0.16, -2) }
  if (started && !sound.busy && !state.said.has('stack') && babies.tower.length === babies.high) once('stack', { wait: 1 })
  if (started) { idle += dt; if (duck.dir || input.jump > 0 || chaos.now) idle = 0; if (idle > 16) { idle = 0; const l = ['idle1', 'idle2'].find((q) => !state.said.has(q)); if (l) once(l, { wait: 0 }) } }
  draw()
}

let ready = false
async function boot() {
  resize(); addEventListener('resize', resize)
  await Promise.all([initPhysics(), document.fonts.load('800 40px "Bricolage Grotesque Variable"'), document.fonts.load('700 40px "Courier Prime"'), document.fonts.load('400 40px "Courier Prime"'), document.fonts.load('italic 40px "Instrument Serif"'), loadEnv('now')])
  await Promise.all([loadAll(['duck']), babies.init()]); late.f = () => chaos.glow()
  solid(MIN, MAX, -1, 0, -5.2, 2.4); solid(MIN, MAX, 0, 12.5, -5.6, -5)      // the board and the back wall, under rooms that are still on their way
  duck.init(3.1)
  view.x = 7.6
  await now.load()
  now.wake(); here = now; now.visits = 1; void sound.play('caper')
  await renderer.compileAsync(scene, camera)
  ready = true
  document.body.classList.remove('loading')
  $('#go span').textContent = 'Play'
  $('#how').textContent = coarse ? 'Tap to throw ducks. Drag to grab.' : 'Arrows, space, X. Click to throw ducks. Drag to grab.'
  $('#go').addEventListener('click', () => { sound.unlock(); begin() })
  requestAnimationFrame((t) => { last = t; loop(t) })
  plan(now)
}
// the phone took the graphics memory away: start again, but not over and over
renderer.domElement.addEventListener('webglcontextlost', (e) => { e.preventDefault(); let t = 0; try { t = +(sessionStorage.getItem('lost') ?? 0); sessionStorage.setItem('lost', String(Date.now())) } catch { /* private window */ } if (Date.now() - t > 60000) location.reload() })
void boot(); void Q
