// Sculpts the drawn animals (signed-distance shapes, Tools/sdf.mjs) into public/m/cast.bin: one merged mesh per species, every vertex
// tied to a bone, a noodle (arms, legs, neck, tail), an eyeball or the mouth patch. src/species.ts draws any number of them in two calls.
// Metres, y up, facing +z, standing on y = 0; +x is the animal's left.      node Tools/cast.mjs [species…]
import fs from 'node:fs'
import { ell, sph, cap, box, torus, smin, uni, sub, rot, mesh, ss, hypot, flipX, grow, inter } from './sdf.mjs'
import { MeshoptSimplifier as S } from 'meshoptimizer'
const { min, max, abs, sin, cos, PI, atan2, floor, round } = Math
export const BONES = ['body', 'head', 'eyeL', 'eyeR', 'handL', 'handR', 'footL', 'footR', 'earL', 'earR', 'jaw', 'tail', 'browL', 'browR', 'pack', 'held', 'top', 'acc']
export const NOODLES = ['armL', 'armR', 'legL', 'legR', 'back', 'neck']
const only = process.argv.slice(2), want = (k) => !only.length || only.includes(k)
const twin = (f) => uni(f, flipX(f))
const chain = (pts, k = 0.02) => smin(k, ...pts.slice(1).map((p, i) => cap(pts[i].slice(0, 3), p.slice(0, 3), pts[i][3], p[3])))
const rnd = (s) => { let a = s; return () => { a = (a * 16807) % 2147483647; return (a - 1) / 2147483646 } }
const onto = (f, p) => { for (let i = 0; i < 12; i++) { const [x, y, z] = p, e = 0.004, d = f(x, y, z), g = [f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)], l = hypot(...g) || 1; for (let c = 0; c < 3; c++) p[c] -= (g[c] / l) * d * 0.8 } return p }
const blotches = (seed, n, area, r0, r1, f) => { const q = rnd(seed), P = []; for (let t = 0; t < 6000 && P.length < n; t++) { const p = [area[0] + q() * (area[3] - area[0]), area[1] + q() * (area[4] - area[1]), area[2] + q() * (area[5] - area[2]), r0 + q() * (r1 - r0)]; onto(f, p); if (P.every((o) => hypot(p[0] - o[0], p[1] - o[1], p[2] - o[2]) > (p[3] + o[3]) * 1.12)) P.push(p) } return (x, y, z) => { let d = -9; for (const p of P) d = max(d, p[3] - hypot(x - p[0], (y - p[1]) * 0.85, z - p[2])); return d } }
const stripes = (y, a, b, n) => { const t = ((y - a) / (b - a)) * n, s = abs((((t % 1) + 1) % 1) - 0.5); return (0.25 - s) * ((b - a) / n) * 1.4 }
const slab = (f, y0, y1) => (x, y, z) => max(f(x, y, z), y0 - y, y - y1)
/** Fur: hairs that stick out of a surface. [from, dir, length, r] */
const hairs = (list) => uni(...list.map(([a, d, l, r]) => cap(a, [a[0] + d[0] * l, a[1] + d[1] * l, a[2] + d[2] * l], r, 0.004)))

class Species {
  constructor(name, def) { this.name = name; this.def = def; this.parts = []; this.pal = []; this.at = { body: [0, 0, 0], ...def.at } }
  colours(a, b, c) { const k = [a, b ?? a, c ?? a], s = k.join(); let i = this.pal.findIndex((p) => p.join() === s); if (i < 0) { i = this.pal.length; this.pal.push(k) } return i }
  /** One shape on a bone. o: a, b, c colours; f0, f1 painted fields (> 0 = b, > 0 = c); h voxel; err; soft: how much it wobbles */
  put(bone, f, o = {}) {
    const B = bounds(f, o.h ?? 0.012), q = (o.f0 || o.f1) && ((x, y, z) => [o.f0, o.f1].map((k) => (k ? max(-0.25, min(0.25, k(x, y, z) * 5)) : 0)))
    const m = mesh(f, B, o.h ?? 0.012, (o.err ?? 0.0011) * (this.def.err ?? 1), 0, q || null), n = m.n
    const p = { n, pos: m.pos, nor: m.nor, idx: [...m.idx], kind: 0, bone, pal: this.colours(o.a, o.b, o.c), f: new Float32Array(n * 2).fill(-1), w: new Float32Array(n), at: this.at[bone] ?? [0, 0, 0] }
    for (let i = 0; i < n; i++) { const x = m.pos[i * 3], y = m.pos[i * 3 + 1], z = m.pos[i * 3 + 2]; if (o.f0) p.f[i * 2] = max(-1, min(1, o.f0(x, y, z) * 5)); if (o.f1) p.f[i * 2 + 1] = max(-1, min(1, o.f1(x, y, z) * 5)); if (o.soft) p.w[i] = o.soft(x, y, z) }
    this.parts.push(p); return p
  }
  /** The same shape on the other side, on another bone. */
  other(p, bone) {
    const at = this.at[bone] ?? [0, 0, 0], q = { ...p, bone, at, pos: p.pos.slice(), nor: p.nor.slice(), idx: p.idx.slice() }
    for (let i = 0; i < p.n; i++) { q.pos[i * 3] *= -1; q.nor[i * 3] *= -1 }
    for (let i = 0; i < q.idx.length; i += 3) { const s = q.idx[i + 1]; q.idx[i + 1] = q.idx[i + 2]; q.idx[i + 2] = s }
    this.parts.push(q); return q
  }
  both(name, f, o) { const p = this.put(name + 'L', f, o); this.other(p, name + 'R'); return p }
  /** A hand or foot in its own space: hands point along +y (away from the arm), feet stand on y = 0 and point along +z. */
  ball(bone) { // eyeball: a unit sphere, the bone carries its size
    const U = this.name === 'flock' ? 10 : this.name === 'david' ? 36 : 26, V = this.name === 'flock' ? 7 : this.name === 'david' ? 16 : 12, pos = [], idx = []
    for (let j = 0; j <= V; j++) for (let i = 0; i < U; i++) { const a = (i / U) * PI * 2, b = (j / V) * PI; pos.push(sin(b) * cos(a), sin(b) * sin(a), cos(b)) }
    for (let j = 0; j < V; j++) for (let i = 0; i < U; i++) { const a = j * U + i, b = j * U + ((i + 1) % U); idx.push(a, a + U, b, b, a + U, b + U) }
    const n = pos.length / 3; this.parts.push({ n, pos: new Float32Array(pos), nor: new Float32Array(pos), idx, kind: 2, bone, pal: 0, f: new Float32Array(n * 2), w: new Float32Array(n), at: [0, 0, 0] })
  }
  /** A tube along a bezier. radius(t) in metres. */
  tube(noodle, radius, o = {}) {
    const R = o.rings ?? 14, U = o.seg ?? 8, pos = [], nor = [], idx = [], f = [], w = []
    for (let j = 0; j <= R; j++) for (let i = 0; i < U; i++) { const a = (i / U) * PI * 2, t = j / R, r = radius(t) * (j ? 1 : noodle === 'neck' ? 1 : 0.35); pos.push(cos(a) * r, sin(a) * r, t); nor.push(cos(a), sin(a), 0); f.push(o.f0 ? o.f0(t, a) : -1, o.f1 ? o.f1(t, a) : -1); w.push(0) }
    for (let j = 0; j < R; j++) for (let i = 0; i < U; i++) { const a = j * U + i, b = j * U + ((i + 1) % U); idx.push(a, a + U, b, b, a + U, b + U) }
    this.parts.push({ n: pos.length / 3, pos: new Float32Array(pos), nor: new Float32Array(nor), idx, kind: 1, bone: noodle, pal: this.colours(o.a, o.b, o.c), f: new Float32Array(f), w: new Float32Array(w), at: [0, 0, 0] })
  }
  /** A patch lying on f, seen from the front, for the drawn mouth. */
  mouth(bone, f, cx, cy, wd, ht, z0 = 1.4, nx = 18, ny = 12, lift = 0.008) {
    const pos = [], nor = [], uv = [], idx = []; let zc = z0; for (let k = 0; k < 200; k++) { const d = f(cx, cy, zc); if (d < 0.0005) break; zc -= max(d * 0.7, 0.0004) }
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
      const x = cx + (i / nx - 0.5) * wd, y = cy + (j / ny - 0.5) * ht
      let z = z0; for (let k = 0; k < 120; k++) { const d = f(x, y, z); if (d < 0.0005) break; z -= max(d * 0.7, 0.0004); if (z < zc - 0.25) { z = zc - 0.12; break } }
      const e = 0.004, g = [f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)], l = hypot(...g) || 1
      for (let c = 0; c < 3; c++) { nor.push(g[c] / l); pos.push([x, y, z][c] + (g[c] / l) * lift) }
      uv.push((i / nx) * 2 - 1, (j / ny) * 2 - 1)
    }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i; idx.push(a, a + 1, a + nx + 2, a, a + nx + 2, a + nx + 1) }
    const n = pos.length / 3; this.def.asp = wd / ht
    this.parts.push({ n, pos: new Float32Array(pos), nor: new Float32Array(nor), idx, kind: 3, bone, pal: 0, f: new Float32Array(uv), w: new Float32Array(n), at: this.at[bone] ?? [0, 0, 0] })
  }
}
/** A box round the shape, found by feeling for it. */
function bounds(f, h) {
  const s = 0.05, lo = [9, 9, 9], hi = [-9, -9, -9]
  for (let x = -1.3; x <= 1.3; x += s) for (let y = -0.4; y <= 2.9; y += s) for (let z = -1.5; z <= 1.5; z += s) if (f(x, y, z) < s * 0.9) { const p = [x, y, z]; for (let c = 0; c < 3; c++) { lo[c] = min(lo[c], p[c]); hi[c] = max(hi[c], p[c]) } }
  return [lo[0] - s - h * 2, lo[1] - s - h * 2, lo[2] - s - h * 2, hi[0] + s + h * 2, hi[1] + s + h * 2, hi[2] + s + h * 2]
}
const CAST = {}
const PEACH = '#f0a58c', PEACH2 = '#e48d78', INK = '#1d1517'
// hands and feet ----------------------------------------------------------------------------------------------------
const monkeyHand = (s = 1) => smin(0.012, ell(0, 0.035 * s, 0, 0.042 * s, 0.045 * s, 0.026 * s),
  ...[-0.75, -0.28, 0.18, 0.62].map((a, i) => { const l = [0.072, 0.092, 0.094, 0.078][i] * s; return smin(0.008, cap([sin(a) * 0.028 * s, 0.05 * s, 0], [sin(a) * (0.03 * s + l), 0.05 * s + cos(a) * l, 0], 0.0135 * s, 0.0125 * s), sph(sin(a) * (0.03 * s + l), 0.05 * s + cos(a) * l, 0, 0.0185 * s)) }),
  cap([0.03 * s, 0.02 * s, 0.005], [0.082 * s, 0.038 * s, 0.012], 0.0145 * s, 0.0135 * s), sph(0.084 * s, 0.039 * s, 0.012, 0.0185 * s))
const monkeyFoot = () => smin(0.014, ell(0, 0.034, 0.03, 0.05, 0.034, 0.085), ell(0, 0.036, -0.03, 0.04, 0.034, 0.045),
  ...[-0.5, -0.15, 0.2, 0.52].map((a) => smin(0.01, cap([sin(a) * 0.04, 0.026, 0.08], [sin(a) * 0.105, 0.024, 0.085 + cos(a) * 0.075], 0.018, 0.0155), sph(sin(a) * 0.108, 0.025, 0.088 + cos(a) * 0.08, 0.0215))),
  cap([-0.03, 0.026, 0.02], [-0.095, 0.024, 0.06], 0.019, 0.017), sph(-0.098, 0.025, 0.064, 0.022))
const hoofFoot = (s = 1) => smin(0.01, ell(0, 0.045 * s, 0.02, 0.07 * s, 0.055 * s, 0.09 * s))
const wingHand = (s = 1, n = 5) => smin(0.018, ell(0, 0.05 * s, 0, 0.065 * s, 0.075 * s, 0.03 * s), ...Array.from({ length: n }, (_, i) => { const a = -0.62 + (i / (n - 1)) * 1.24, l = (0.17 - abs(a) * 0.04) * s; return cap([sin(a) * 0.03 * s, 0.07 * s, 0], [sin(a) * (0.05 * s + l), 0.07 * s + cos(a) * l, 0], 0.026 * s, 0.016 * s) }))
const mitt = (s = 1) => smin(0.012, ell(0, 0.035 * s, 0, 0.05 * s, 0.055 * s, 0.04 * s), cap([0.03 * s, 0.02 * s, 0.01], [0.075 * s, 0.05 * s, 0.015], 0.02 * s, 0.018 * s))
const brow = (len, r = 0.014) => cap([-len / 2, 0, 0], [len / 2, 0.0, 0], r, r)

// ───────────────────────── David, a Formosan macaque in a yellow hoodie
if (want('david')) {
  const s = new Species('david', {
    err: 1.5, at: { head: [0, 0.77, 0], earL: [0.27, 0.99, -0.04], earR: [-0.27, 0.99, -0.04], pack: [0, 0.66, -0.15], browL: [0, 0, 0], held: [0, 0, 0] },
    eyes: [[0.137, 1.055, 0.165, 0.158], [-0.137, 1.05, 0.167, 0.147]], brows: [0.14, 1.235, 0.235], arm: [0.145, 0.665, 0.015], leg: [0.085, 0.37, 0], reach: 0.4, tail: [0, 0.38, -0.13], tailLen: 1.0, height: 1.32, mouthAt: [0, 0.86, 0.33], ink: '#2a1712', lid: '#c98a72', holdY: 0.62,
  })
  const skull = smin(0.1, ell(0, 1.045, -0.03, 0.3, 0.262, 0.255), ell(0, 0.92, 0.03, 0.262, 0.175, 0.205)), muzzle = ell(0, 0.872, 0.205, 0.158, 0.112, 0.128)
  const q = rnd(5), tufts = hairs([
    ...[-0.5, -0.24, 0, 0.26, 0.52].map((a, i) => [[sin(a) * 0.15, 1.24 - abs(a) * 0.05, 0.02 - i * 0.012], [sin(a) * 0.9 + 0.1, 1, -0.25], 0.13 + q() * 0.05, 0.052]),
    ...[1, -1].flatMap((k) => [0, 1, 2].map((i) => [[k * (0.25 - i * 0.012), 0.95 - i * 0.065, 0.02], [k, -0.35 - i * 0.2, -0.25], 0.12, 0.05])),
    ...[1, -1].flatMap((k) => [0, 1].map((i) => [[k * 0.2, 1.17 + i * 0.03, -0.12], [k * 0.8, 0.6, -0.5], 0.1, 0.045])),
  ])
  const head = smin(0.035, smin(0.05, skull, muzzle), tufts)
  const heart = (x, y, z) => min(z - 0.03, max(0.205 - hypot(abs(x) - 0.12, (y - 1.05) * 0.95), 0.205 - hypot(x * 0.93, y - 0.9)))
  s.put('head', head, { a: '#8a5a36', b: '#f3b79b', c: '#a9744a', h: 0.0115, err: 0.0012, f0: heart, f1: (x, y, z) => min(0.05 - abs(((atan2(x, z) * 9 + y * 7) % 1 + 1) % 1 - 0.5) * 0.4 - 0.13, -heart(x, y, z)) })
  s.put('head', smin(0.012, ell(0, 0.925, 0.322, 0.036, 0.024, 0.022)), { a: '#d9786a', h: 0.006, err: 0.0008 })
  s.mouth('head', smin(0.05, skull, muzzle), 0, 0.85, 0.27, 0.165)
  s.ball('eyeL'); s.ball('eyeR')
  s.both('ear', smin(0.03, sub(ell(0.385, 1.0, -0.04, 0.125, 0.135, 0.05), ell(0.395, 1.0, 0.02, 0.085, 0.095, 0.04), 0.02), cap([0.26, 0.98, -0.04], [0.33, 0.99, -0.04], 0.05, 0.05)), { a: '#8a5a36', b: '#f0a08e', h: 0.01, f0: (x, y, z) => min(z + 0.052, 0.1 - hypot(x - 0.392, (y - 1.0) * 0.92)) })
  for (const b of ['browL', 'browR']) s.put(b, brow(0.1, 0.0115), { a: INK, h: 0.009, err: 0.002 })
  const torso = smin(0.09, ell(0, 0.49, 0, 0.165, 0.185, 0.145), ell(0, 0.65, 0, 0.142, 0.13, 0.118))
  s.put('body', torso, { a: '#8a5a36', b: '#e9c39c', h: 0.013, err: 0.0014, f0: (x, y, z) => min(z - 0.04, 0.1 - hypot(x, (y - 0.42) * 0.8)) })
  const hood = smin(0.05, torus(0, 0.765, -0.02, 0.142, 0.052), ell(0, 0.72, -0.16, 0.135, 0.115, 0.075)), shell = slab(grow(torso, 0.02), 0.39, 0.79)
  const pocket = (x, y) => { const w = 0.1 - (y - 0.44) * 0.25, d = max(abs(x) - w, abs(y - 0.485) - 0.055); return 0.0065 - abs(d) }
  s.put('body', smin(0.02, shell, torus(0, 0.4, 0, 0.158, 0.024)), { a: '#ffc62b', b: '#d9920f', c: '#ffd968', h: 0.012, err: 0.0011, f0: (x, y, z) => max(min(z - 0.05, pocket(x, y)), 0.005 - abs(y - 0.425)), f1: (x, y, z) => 0.024 - abs(((atan2(x, z) * 0.17 + y * 0.35) * 16 % 1 + 1) % 1 - 0.5) * 0.1 - 0.012 })
  s.put('body', hood, { a: '#ffc62b', b: '#e09a12', h: 0.012, f0: (x, y, z) => min(0.008 - abs(hypot(x, z + 0.02) - 0.13), y - 0.78) })
  s.put('body', twin(smin(0.01, cap([0.045, 0.735, 0.152], [0.056, 0.585, 0.168], 0.0095, 0.0095), sph(0.057, 0.575, 0.168, 0.0145))), { a: '#fff6e2', h: 0.007, err: 0.001 })
  s.put('body', twin(chain([[0.1, 0.8, -0.1, 0.022], [0.118, 0.795, 0.06, 0.023], [0.135, 0.66, 0.142, 0.024], [0.158, 0.5, 0.09, 0.022], [0.15, 0.45, -0.1, 0.02]], 0.015)), { a: '#c62a2a', b: '#8d1a1e', h: 0.0095 })
  const bag = smin(0.02, box(0, 0.55, -0.255, 0.15, 0.17, 0.09, 0.055), box(0, 0.47, -0.355, 0.105, 0.075, 0.03, 0.028)), flap = box(0, 0.685, -0.26, 0.158, 0.055, 0.1, 0.045)
  s.put('pack', bag, { a: '#cf2e2e', b: '#8d1a1e', h: 0.012, f0: (x, y, z) => max(0.006 - abs(y - 0.52) - max(0, z + 0.36), 0.0065 - abs(abs(x) - 0.12) - max(0, z + 0.3) * 0.5) })
  s.put('pack', flap, { a: '#e23b35', b: '#8d1a1e', h: 0.012, f0: (x, y) => 0.0065 - abs(y - 0.655) })
  s.put('pack', uni(box(0, 0.62, -0.368, 0.024, 0.028, 0.012, 0.006), cap([-0.03, 0.75, -0.25], [0.03, 0.75, -0.25], 0.014)), { a: '#ffd968', h: 0.008 })
  s.tube('armL', (t) => (t < 0.8 ? 0.052 - 0.008 * t : t < 0.84 ? 0.05 : 0.031), { a: '#ffc62b', b: '#8a5a36', c: '#d9920f', f0: (t) => (t > 0.835 ? 1 : -1), f1: (t) => (t > 0.77 && t < 0.83 ? 1 : -1), rings: 18 })
  s.tube('armR', (t) => (t < 0.8 ? 0.052 - 0.008 * t : t < 0.84 ? 0.05 : 0.031), { a: '#ffc62b', b: '#8a5a36', c: '#d9920f', f0: (t) => (t > 0.835 ? 1 : -1), f1: (t) => (t > 0.77 && t < 0.83 ? 1 : -1), rings: 18 })
  for (const l of ['legL', 'legR']) s.tube(l, (t) => 0.062 - 0.024 * t, { a: '#8a5a36', rings: 12 })
  s.tube('back', (t) => (0.036 - 0.008 * t) * (1 + 0.9 * ss(0.8, 0.93, t)) * (1 - ss(0.94, 1.0, t) * 0.92), { a: '#8a5a36', b: '#5f3a22', f0: (t) => (t > 0.86 ? 1 : -1), rings: 30, seg: 8 })
  s.both('hand', monkeyHand(1.08), { a: PEACH, b: PEACH2, h: 0.0075, err: 0.0009 })
  s.both('foot', monkeyFoot(), { a: PEACH, b: PEACH2, h: 0.0085, err: 0.001 })
  // what he eats at two in the morning
  s.put('held', sub(smin(0.01, (x, y, z) => max(hypot(x, z) - (0.085 + y * 0.22), abs(y - 0.1) - 0.1) ), (x, y, z) => max(hypot(x, z) - (0.075 + y * 0.22), 0.17 - y), 0.01), { a: '#fbf3e4', b: '#d8322c', h: 0.0085, f0: (x, y) => max(0.012 - abs(y - 0.165), 0.005 - abs(y - 0.14), 0.02 - abs(y - 0.07) - abs(((atan2(x, 1) * 9) % 1 + 1) % 1 - 0.5) * 0.02) })
  s.put('held', uni(ell(0, 0.165, 0, 0.1, 0.012, 0.1), torus(0.02, 0.18, 0.01, 0.04, 0.0075), torus(-0.03, 0.18, -0.02, 0.035, 0.0075), torus(0, 0.182, 0.03, 0.05, 0.0075)), { a: '#f3c64e', b: '#fff0b0', h: 0.0075, f0: (x, y) => y - 0.178 })
  CAST.david = s
}

// ───────────────────────── The recruiters
function ostrich(name, o) {
  const s = new Species(name, {
    err: o.err, at: { head: [0, 2.14, 0.3], jaw: [0, 2.1, 0.4], tail: [0, 1.3, -0.52], top: [0, 2.36, 0.28], acc: [0, 2.27, 0.36], held: [0, 0, 0], pack: [0, 1.2, 0.5] },
    eyes: [[0.142, 2.285, 0.345, 0.172], [-0.142, 2.28, 0.347, 0.16]], brows: [0.145, 2.475, 0.42], arm: [0.29, 1.34, 0.2], leg: [0.165, 0.92, -0.06], reach: 0.75, neck: [[0, 1.46, 0.2], [0, 2.17, 0.26]], height: 2.5, mouthAt: [0, 2.1, 0.8], ink: '#1b1a26', lid: '#e88a96', holdY: 1.3,
  })
  const egg = smin(0.12, ell(0, 1.17, -0.14, 0.37, 0.33, 0.5), ell(0, 1.22, 0.2, 0.29, 0.31, 0.24)), thigh = twin(ell(0.17, 0.95, -0.08, 0.15, 0.17, 0.19))
  const q = rnd(11), drape = hairs(Array.from({ length: o.lod ? 14 : 30 }, (_, i) => { const a = (i / (o.lod ? 14 : 30)) * PI * 2; return [[sin(a) * 0.3, 1.03 + q() * 0.05, -0.16 + cos(a) * 0.36], [sin(a) * 0.55, -0.75, cos(a) * 0.5 - 0.35], 0.19 + q() * 0.08, 0.075] }))
  const body = smin(0.05, smin(0.08, egg, thigh), drape)
  const scal = (x, y, z) => { const a = atan2(x, z + 0.1) * 3.1, r = y * 9 + (((floor(a) % 2) + 2) % 2) * 0.5, u = abs(((a % 1) + 1) % 1 - 0.5), v = ((r % 1) + 1) % 1; return 0.02 - abs(v - 0.3 - u * u * 1.8) * 0.11 }
  s.put('body', body, { a: '#2a2730', b: '#4b4757', c: '#f2ebdf', h: o.lod ? 0.024 : 0.0165, err: 0.0024, f0: scal, f1: (x, y, z) => min(0.95 - y, abs(x) - 0.1), soft: (x, y, z) => ss(0.1, -0.6, z) * 0.6 })
  // plumes
  const pq = rnd(29), quills = []
  for (let i = 0, n = o.lod ? 7 : 15; i < n; i++) { const u = i / (n - 1), a = -1.15 + u * 2.3, k = i % 2, e = 0.35 + (1 - abs(a) / 1.2) * 0.75 + k * 0.32, l = 0.36 + pq() * 0.1 - k * 0.06, x = sin(a) * 0.12, dx = sin(a) * l * cos(e) * 1.05, dy = sin(e) * l, dz = -cos(a) * cos(e) * l
    quills.push(chain([[x, 1.3, -0.52, 0.06], [x + dx * 0.55, 1.3 + dy * 0.7, -0.54 + dz * 0.6, 0.07], [x + dx, 1.3 + dy, -0.56 + dz, 0.052], [x + dx * 1.22, 1.27 + dy * 0.92, -0.58 + dz * 1.2, 0.022]], 0.03)) }
  s.put('tail', smin(0.012, ...quills, sph(0, 1.27, -0.5, 0.14)), { a: '#fbf5ea', b: '#c9bdb4', h: o.lod ? 0.026 : 0.0165, err: 0.0026, f0: (x, y, z) => 0.008 - abs(((atan2(x, -z - 0.35) * 6.5) % 1 + 1) % 1 - 0.5) * 0.12, soft: (x, y, z) => ss(-0.55, -0.9, z) })
  const cq = rnd(17), cover = twin(smin(0.014, ell(0.335, 1.1, -0.22, 0.075, 0.09, 0.17), ...Array.from({ length: o.lod ? 3 : 6 }, (_, i) => { const y = 1.13 - i * (o.lod ? 0.06 : 0.032), l = 0.22 + cq() * 0.1; return chain([[0.345, y, -0.24, 0.04], [0.385, y - 0.05, -0.24 - l * 0.6, 0.043], [0.36, y - 0.1, -0.26 - l, 0.018]], 0.02) })))
  s.put('body', cover, { a: '#fbf5ea', b: '#c9bdb4', h: o.lod ? 0.026 : 0.0155, err: 0.0022, f0: (x, y, z) => 0.006 - abs(((y * 14 + z * 3) % 1 + 1) % 1 - 0.5) * 0.1 })
  // blazer, shirt, tie
  const coat = inter(slab(grow(egg, 0.028), 0.98, 1.53), (x, y, z) => -z - 0.02 + (1.5 - y) * 0.02, 0.02)
  const vee = (x, y, z) => min((y - 1.13) * 0.5 - abs(x), z - 0.1), lap = (x, y, z) => min(0.016 - abs(abs(x) - (y - 1.13) * 0.5 - 0.05 * ss(1.2, 1.42, y)), z - 0.1)
  s.put('body', smin(0.02, coat, twin(ell(0.27, 1.38, 0.14, 0.1, 0.1, 0.12))), { a: '#27396b', b: '#fffaf0', c: '#5f78b8', h: o.lod ? 0.022 : 0.0145, err: 0.0016, f0: vee, f1: (x, y, z) => max(lap(x, y, z), min(0.007 - abs(x), z - 0.1, 1.13 - y), min(z, 0.012 - abs(y - 1.0))) })
  s.put('body', smin(0.02, ell(0, 1.475, 0.42, 0.045, 0.035, 0.03), rot(uni(box(0, 1.33, 0.47, 0.036, 0.12, 0.014, 0.012), box(0, 1.2, 0.485, 0.052, 0.07, 0.014, 0.012)), [0, 1.4, 0.45], 'x', -0.16)), { a: '#d92c3a', b: '#ffd34d', h: 0.011, err: 0.0015, f0: (x, y) => stripes(y + x * 0.8, 1.1, 1.5, 7) })
  s.put('body', torus(0, 1.5, 0.2, 0.125, 0.034), { a: '#fffaf0', h: 0.013 })
  if (!o.lod) {
    s.put('body', twin(sph(0.075, 1.06, 0.462, 0.018)), { a: '#ffce3a', h: 0.009 })
    s.put('body', twin(chain([[0.11, 1.49, 0.29, 0.011], [0.075, 1.36, 0.468, 0.011], [0.0, 1.17, 0.512, 0.011]], 0.004)), { a: '#38b6ff', h: 0.008, err: 0.0014 })
    s.put('pack', uni(box(0, 1.07, 0.525, 0.07, 0.092, 0.011, 0.01), box(0, 1.17, 0.522, 0.018, 0.016, 0.009, 0.005)), { a: '#fffaf0', b: '#38b6ff', c: '#8a93a8', h: 0.0085, f0: (x, y) => y - 1.125, f1: (x, y) => max(min(0.028 - hypot(x + 0.026, y - 1.08), 1), min(0.004 - abs(y - 1.025), 0.045 - abs(x)), min(0.004 - abs(y - 1.008), 0.03 - abs(x))) })
  } else s.put('pack', box(0, 1.07, 0.525, 0.07, 0.092, 0.011, 0.01), { a: '#fffaf0', b: '#38b6ff', h: 0.014, f0: (x, y) => y - 1.125 })
  // neck and head
  s.tube('neck', (t) => 0.098 - 0.026 * t + 0.02 * (1 - ss(0, 0.12, t)), { a: '#f2909b', b: '#dd6f80', f0: (t, a) => (((t * 13) % 1 + 1) % 1 < 0.16 && t > 0.14 ? 0.6 : -0.6), rings: o.lod ? 12 : 26, seg: o.lod ? 6 : 9 })
  const skull = smin(0.06, ell(0, 2.24, 0.29, 0.155, 0.15, 0.165), ell(0, 2.13, 0.33, 0.115, 0.09, 0.12))
  s.put('head', smin(0.03, skull, o.lod ? sph(0, 2.2, 0.2, 0.1) : hairs([1, -1].flatMap((k) => [0, 1, 2].map((i) => [[k * 0.11, 2.2 - i * 0.05, 0.2], [k * 0.7, -0.1 - i * 0.2, -0.8], 0.1, 0.04])))), { a: '#f2909b', b: '#f9c3c3', h: o.lod ? 0.018 : 0.0125, err: 0.0013, f0: (x, y, z) => min(2.16 - y, z - 0.3) })
  const beak = smin(0.03, ell(0, 2.135, 0.58, 0.135, 0.05, 0.25), ell(0, 2.165, 0.5, 0.085, 0.06, 0.13))
  s.put('head', beak, { a: '#ff9d2b', b: '#8c2430', c: '#8a4a10', h: o.lod ? 0.017 : 0.011, err: 0.0012, f0: (x, y, z) => min(2.117 - y, z - 0.36), f1: (x, y, z) => 0.012 - hypot(abs(x) - 0.04, (z - 0.6) * 0.6) - max(0, 2.15 - y) })
  s.put('jaw', smin(0.02, ell(0, 2.075, 0.56, 0.118, 0.036, 0.215)), { a: '#f58a1f', b: '#a52f3c', h: o.lod ? 0.017 : 0.011, err: 0.0012, f0: (x, y, z) => y - 2.082 })
  if (!o.lod) s.put('jaw', ell(0, 2.095, 0.55, 0.06, 0.022, 0.13), { a: '#f0707c', b: '#c94f60', h: 0.01, f0: (x) => 0.006 - abs(x) })
  s.ball('eyeL'); s.ball('eyeR')
  const tq = rnd(o.seed ?? 3)
  s.put('top', smin(0.03, sph(0, 2.37, 0.25, 0.06), hairs((o.lod ? [-0.7, 0, 0.7] : [-0.95, -0.6, -0.28, 0.05, 0.36, 0.68, 1]).map((a) => [[a * 0.05, 2.37, 0.26], [a * 0.95, 1, -0.35 + tq() * 0.3], 0.2 + tq() * 0.09, 0.034]))), { a: '#fff3e4', b: '#f2a9ae', h: o.lod ? 0.017 : 0.0115, err: 0.0013, f0: (x, y) => 2.42 - y, soft: (x, y) => ss(2.4, 2.6, y) })
  for (const b of ['browL', 'browR']) s.put(b, brow(0.13, 0.013), { a: INK, h: 0.011, err: 0.003 })
  if (!o.lod) { // clip-on: big round glasses; a hair clip for Janet is painted by the same bone
    s.put('acc', uni(rot(torus(0.145, 2.285, 0.5, 0.15, 0.016), [0.145, 2.285, 0.5], 'x', PI / 2), rot(torus(-0.145, 2.285, 0.5, 0.15, 0.016), [-0.145, 2.285, 0.5], 'x', PI / 2)), { a: '#7a2fd0', h: 0.012, err: 0.0016 })
  }
  for (const l of ['armL', 'armR']) s.tube(l, (t) => (t < 0.86 ? 0.088 - 0.012 * t : 0.062), { a: '#27396b', b: '#fffaf0', c: '#ffce3a', f0: (t) => (t > 0.875 ? 1 : -1), rings: o.lod ? 8 : 15, seg: o.lod ? 6 : 8 })
  for (const l of ['legL', 'legR']) s.tube(l, (t) => 0.068 - 0.018 * t + 0.022 * Math.exp(-(((t - 0.5) * 9) ** 2)), { a: '#f2909b', b: '#dd6f80', f0: (t) => (((t * 11) % 1 + 1) % 1 < 0.17 && t > 0.2 ? 0.6 : -0.6), rings: o.lod ? 9 : 20, seg: o.lod ? 6 : 8 })
  s.both('hand', wingHand(1.05), { a: '#fff3e4', b: '#d9cabb', h: o.lod ? 0.018 : 0.0125, err: 0.0014 })
  s.both('foot', smin(0.03, ell(0.0, 0.05, 0.1, 0.07, 0.052, 0.19), ell(0.095, 0.04, 0.05, 0.038, 0.038, 0.12), ell(0, 0.06, -0.06, 0.06, 0.05, 0.07)), { a: '#f2909b', b: '#8a4a50', h: o.lod ? 0.018 : 0.0125, err: 0.0014, f0: (x, y, z) => z - 0.255 })
  // a business card
  s.put('held', box(0, 0.24, 0, 0.115, 0.07, 0.006, 0.004), { a: '#fffdf6', b: '#27396b', c: '#9aa3b8', h: o.lod ? 0.018 : 0.0075, err: 0.0007, f0: (x, y) => 0.03 - hypot(x + 0.062, y - 0.245), f1: (x, y) => max(min(0.005 - abs(y - 0.265), 0.045 - abs(x - 0.045)), min(0.004 - abs(y - 0.24), 0.035 - abs(x - 0.035)), min(0.004 - abs(y - 0.22), 0.04 - abs(x - 0.04))) })
  CAST[name] = s
}
if (want('ostrich')) ostrich('ostrich', { err: 1.9 })
if (want('flock')) ostrich('flock', { lod: 1, err: 4.6 })
await import('./cast-locals.mjs').then((m) => m.default({ Species, CAST, want, brow, hairs, monkeyHand, hoofFoot, wingHand, mitt, twin, chain, rnd, blotches, stripes, slab, INK, PEACH })).catch((e) => { if (!/Cannot find module/.test(e.message)) throw e })

// ───────────────────────── one file
const chunks = []; let off = 0
const add = (a) => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength), pad = (4 - (b.length % 4)) % 4; chunks.push(b, Buffer.alloc(pad)); const o = off; off += b.length + pad; return o }
const out = 'public/m/cast.bin', head = { bones: BONES, noodles: NOODLES, species: {} }
if (only.length && fs.existsSync(out)) { // keep the others
  const old = fs.readFileSync(out), hl = old.readUInt32LE(0), h = JSON.parse(old.subarray(4, 4 + hl).toString())
  for (const [k, d] of Object.entries(h.species)) if (!CAST[k]) { const c = { ...d }; for (const [f, bytes] of [['pos', 8], ['nor', 4], ['ak', 4], ['f', 4], ['idx', 0]]) { const len = bytes ? d.n * bytes : d.ni * (d.i32 ? 4 : 2); c[f] = add(new Uint8Array(old.subarray(4 + hl + d[f], 4 + hl + d[f] + len))) } head.species[k] = c }
}
for (const [k, s] of Object.entries(CAST)) {
  const n = s.parts.reduce((a, p) => a + p.n, 0); let r = 1
  for (const p of s.parts) if (p.kind === 0 || p.kind === 3) for (let i = 0; i < p.n * 3; i++) r = max(r, abs(p.pos[i] - p.at[i % 3]))
  const pos = new Int16Array(n * 4), nor = new Int8Array(n * 4), ak = new Uint8Array(n * 4), f = new Int16Array(n * 2), idx = []; let b = 0
  for (const p of s.parts) {
    const bone = p.kind === 1 ? NOODLES.indexOf(p.bone) : BONES.indexOf(p.bone); if (bone < 0) throw Error('no bone ' + p.bone)
    for (let i = 0; i < p.n; i++) {
      for (let c = 0; c < 3; c++) { const v = p.pos[i * 3 + c] - (p.kind === 0 || p.kind === 3 ? p.at[c] : 0); pos[(b + i) * 4 + c] = round((v / r) * 32767); nor[(b + i) * 4 + c] = round(p.nor[i * 3 + c] * 127) }
      pos[(b + i) * 4 + 3] = round((p.w[i] ?? 0) * 32767); ak.set([p.kind, bone, p.pal, 0], (b + i) * 4)
      for (let c = 0; c < 2; c++) f[(b + i) * 2 + c] = round(max(-1, min(1, p.f[i * 2 + c])) * 32767)
    }
    for (const i of p.idx) idx.push(i + b); b += p.n
  }
  const ix = n > 65535 ? new Uint32Array(idx) : new Uint16Array(idx), d = { ...s.def }; delete d.err
  head.species[k] = { ...d, bonesUsed: [...new Set(s.parts.filter((p) => p.kind !== 1).map((p) => BONES.indexOf(p.bone)))], pal: s.pal, n, r, i32: n > 65535, ni: idx.length, pos: add(pos), nor: add(nor), ak: add(ak), f: add(f), idx: add(ix) }
  console.log(k, 'tris', idx.length / 3, 'verts', n, 'colours', s.pal.length)
}
let j = Buffer.from(JSON.stringify(head)); j = Buffer.concat([j, Buffer.alloc((4 - (j.length % 4)) % 4, 32)])
const h = Buffer.alloc(4); h.writeUInt32LE(j.length); fs.mkdirSync('public/m', { recursive: true }); const all = Buffer.concat([h, j, ...chunks]); fs.writeFileSync(out, all); console.log(out, (all.length / 1024).toFixed(0), 'KB')
void S
