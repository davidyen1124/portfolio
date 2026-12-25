// Makes one drawn animal act: strides, springs, necks, tails, faces. The game says where it is and what it does; this file says how.
import { Color, Euler, Matrix4, Quaternion, Vector3 } from 'three'
import { B, DEFS, N, type Def, type Herd } from './species'
import { Spring, abs, atan2, clamp, cos, damp, exp, floor, hypot, lerp, max, min, mod, PI, rand, sign, sin, sqrt, ss } from './util'
import { rgb } from './paint'

export type Mode = 'run' | 'stand' | 'air' | 'slide' | 'swing' | 'sit' | 'tumble' | 'dance' | 'lie'
/** lid = how high the upper lid sits (1.7 open … −.4 shut), slant (− angry, + sad), pupil, brow height, brow slant, smile, open, teeth. */
type Face = [lid: number, la: number, pupil: number, by: number, ba: number, smile: number, open: number, teeth: number]
export const FACES = {
  calm: [1.15, 0, 0.27, 0.1, 0, 0.3, 0, 0], happy: [1.7, 0, 0.32, 0.6, 0.05, 1, 0.4, 1], joy: [1.7, 0, 0.36, 1, 0.12, 1, 0.95, 1], shock: [1.9, 0, 0.12, 1.5, 0.15, -0.3, 0.85, 0], scared: [1.9, 0, 0.13, 1.1, 0.5, -0.8, 0.55, 1], scream: [1.9, 0, 0.11, 1.5, 0.5, -0.2, 1, 1],
  angry: [0.55, -0.6, 0.24, -0.5, -0.6, -0.8, 0.15, 1], shout: [0.75, -0.6, 0.18, -0.4, -0.7, -0.4, 1, 1], sad: [0.6, 0.45, 0.32, 0.3, 0.6, -0.9, 0, 0], smug: [0.3, -0.1, 0.27, 0.4, -0.15, 0.75, 0, 0], sleepy: [0.05, 0.1, 0.3, 0, 0.1, 0, 0.05, 0], asleep: [-0.5, 0, 0.3, -0.1, 0.1, 0.15, 0.2, 0],
  eww: [0.4, 0.2, 0.2, 0, 0.4, -0.9, 0.1, 1], dizzy: [1.7, 0, 0.2, 0.8, 0.3, 0, 0.5, 0], strain: [-0.1, -0.4, 0.2, -0.6, -0.6, -0.5, 0.35, 1], o: [1.5, 0, 0.24, 0.9, 0.1, 0, 0.5, 0], eager: [1.9, 0, 0.17, 0.9, 0.25, 0.9, 0.75, 1], squint: [0.12, -0.2, 0.2, -0.4, -0.2, 0.1, 0, 0],
} satisfies Record<string, Face>
export type FaceName = keyof typeof FACES
const V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z), UP = V(0, 1, 0)
const m1 = new Matrix4(), m2 = new Matrix4(), m3 = new Matrix4(), q1 = new Quaternion(), q2 = new Quaternion(), e1 = new Euler(), a = V(), b = V(), c = V(), d = V(), D = V(), G = V(), F = V(), S = V(), P = [V(), V(), V(), V()]
/** a matrix whose y axis is `y`, z axis near `z` */
function frame(out: Matrix4, at: Vector3, y: Vector3, z: Vector3, s: number, sx = s) { const Y = c.copy(y).normalize(), X = d.crossVectors(Y, z); if (X.lengthSq() < 1e-6) X.set(1, 0, 0); X.normalize(); const Z = F.crossVectors(X, Y); out.makeBasis(X.multiplyScalar(sx), Y.multiplyScalar(s), Z.multiplyScalar(s)); out.setPosition(at); return out }

/** Where the camera is: everybody plays to it a little. */
export const eye = V(0, 3, 13)
export class Actor {
  def: Def; /** Sits with the feet up. */ perch = false; scale = 1; x = 0; y = 0; z = 0
  /** Where it looks: 0 = at the camera, π/2 = right along the lane. */
  yaw = PI / 2 - 0.62; dir = 1; slope = 0; speed = 0; vy = 0
  mode: Mode = 'run'; look: Vector3 | null = null; spin = 0; pitch = 0; roll = 0
  /** World points the hands go to. */
  hands: [Vector3 | null, Vector3 | null] = [null, null]
  panic = 0; flap = 0; bow = 0; hold: '' | 'L' | 'R' = ''; hook: Vector3 | null = null; glasses = false; freeze = 0; soft = 0
  /** squeezed: 1 = as it was born, .3 = went through a press */
  flat = 1; private flatS = new Spring(1, 260, 13)
  tint: { pal: number; c: Color } | null = null; private flashC = new Color(); private flashK = 0
  body = new Matrix4(); head = new Matrix4(); headAt = V(); mouthAt = V()
  private f: Face = [...FACES.calm] as Face; private want: FaceName = 'calm'; private base: FaceName = 'calm'; private faceT = 0; private blink = rand(1, 4); private blinkV = 0
  t = rand(20); ph = rand(1); private sq = new Spring(1, 210, 12); private hy = new Spring(0, 110, 13); private hx = new Spring(0, 110, 13); private hz = new Spring(0, 80, 9); private ear = new Spring(0, 130, 7); private op = new Spring(0, 260, 18); private lean = new Spring(0, 90, 11); private lz = new Spring(0, 90, 9)
  private hand = [V(), V()]; private foot = [V(), V()]; private fp = [0, 0]; private tail = [V(), V(), V()]; private nk = V(); private nv = V(); private talkT = 0; private sac = [0, 0]; private sacT = 0; private fresh = true; /** Upside down, back up, out of a somersault: he turns, he doesn't flip from one picture to the next. */ private turn = 0; private hung = false; private spun = false; private q0 = new Quaternion(); private qh = new Quaternion(); private pvt = -1; private eyeP = [0, 0, 0, 0]; private pv = 0
  constructor(public kind: string) { this.def = DEFS[kind] }
  face(n: FaceName, secs = 1.2) { this.want = n; this.faceT = secs }
  mood(n: FaceName) { this.base = n }
  talk(secs = 0.5) { this.talkT = max(this.talkT, secs) }
  thump(v: number) { this.sq.v -= v }
  flash(hex: string, k = 0.7) { this.flashC.copy(rgb(hex)); this.flashK = k }
  /** Everything jumps to where it belongs (after a teleport). */
  settle() { this.fresh = true; for (const v of [...this.hand, ...this.foot, ...this.tail]) v.set(this.x, this.y, this.z); for (const s of [this.hx, this.hy, this.hz, this.lean, this.lz, this.ear]) s.set(0); this.sq.set(1); this.flatS.set(this.flat); this.eyeP = [0, 0, 0, 0] }
  get long() { return !!this.def.neck }

  update(dt: number) {
    if (this.freeze > 0) { this.freeze -= dt; return }
    const o = this.def, s = this.scale, t = (this.t += dt), run = this.mode === 'run' || this.mode === 'slide', sp = abs(this.speed), go = run ? clamp(sp / 1.2) : 0, fast = clamp(sp / 6), H = o.height * s, leg = o.leg[1] * s
    // ── stride
    const T = lerp(0.62, this.long ? 0.44 : 0.34, fast) * sqrt(max(s, 0.3)) * (this.long ? 1 : 0.95 + 0.1 * (leg / 0.37)); if (run && this.mode !== 'slide') this.ph += (dt / T) * clamp(sp / 0.4)
    const reach = min(leg * 0.98, sp * T * 0.21) * go, two = sin(this.ph * 4 * PI)
    const bob = this.mode === 'run' ? (0.045 + 0.05 * fast) * H * 0.55 * (0.5 + 0.5 * two) * go : this.mode === 'dance' ? 0.05 * H * abs(sin(t * 7.85)) : 0
    // ── body
    const breathe = this.mode === 'stand' || this.mode === 'sit' ? 0.014 * sin(t * 2.7) : 0, stretch = this.mode === 'air' || this.mode === 'swing' ? clamp(abs(this.vy) * 0.012, 0, 0.14) : 0
    const sq = clamp(this.sq.to(1 + breathe + stretch + (this.mode === 'dance' ? 0.06 * sin(t * 15.7) : 0) + (run ? 0.035 * two * go : 0), dt), 0.45, 1.6), fl = max(0.12, this.flatS.to(this.flat, dt)), sy = sq * fl, sx = min(1.75, 1 / sqrt(sy))
    const lean = this.mode === 'run' ? (this.long ? 0.1 : 0.3) * fast + this.panic * 0.12 : this.mode === 'air' ? (this.long ? 0.1 : 0.42) - clamp(this.vy * 0.02, -0.3, 0.3) : this.mode === 'slide' ? -0.95 : 0
    this.lean.to(lean + this.bow + this.pitch, dt); this.lz.to(this.roll + (run ? 0.05 * sin(this.ph * 2 * PI) * go : 0) + (this.mode === 'dance' ? 0.14 * sin(t * 7.85) : 0), dt)
    const hang = this.mode === 'swing', spins = !!this.spin; if (hang !== this.hung || (this.spun && !spins)) this.turn = 0.2; this.hung = hang; this.spun = spins; this.turn = this.fresh ? 0 : max(0, this.turn - dt)
    const pw = this.mode === 'tumble' || hang || spins ? o.height * 0.42 : this.mode === 'slide' ? 0.1 : o.leg[1], pv = (this.pvt = this.turn > 0 && this.pvt >= 0 ? damp(this.pvt, pw, 22, dt) : pw)
    D.set(this.dir * cos(this.slope), sin(this.slope), 0); G.set(-sin(this.slope) * this.dir, cos(this.slope), 0)
    if (this.mode === 'swing' && this.hook) { // hanging by the tail: upside down, the tail's root points at the hook
      a.set(this.hook.x - this.x, this.hook.y - this.y, 0).normalize(); const sw = atan2(-a.x, a.y)
      q1.setFromAxisAngle(V(0, 0, 1), sw + PI * 0.93); q2.setFromAxisAngle(UP, -this.yaw + 0.3); q1.multiply(q2)
    } else { q1.setFromEuler(e1.set(this.lean.x, this.yaw, 0, 'YXZ')); q2.setFromAxisAngle(V(0, 0, 1), this.lz.x + (this.mode === 'slide' ? 0.15 : 0)); q1.multiply(q2); if (this.spin) { q2.setFromAxisAngle(V(0, 0, 1), this.spin); q1.premultiply(q2) } }
    if (this.turn > 0) q1.copy(this.q0.slerp(q1, 1 - exp(-22 * dt))); else this.q0.copy(q1)
    const lift = this.mode === 'slide' ? 0.03 * s : bob
    this.body.compose(a.set(this.x, this.y + (this.mode === 'sit' ? 0 : pv * s * (this.mode === 'slide' ? 1 : fl)) + lift, this.z), q1, b.set(sx * s, sy * s, sx * s)).multiply(m1.makeTranslation(0, this.mode === 'sit' ? -o.leg[1] : -pv, 0))
    F.set(0, 0, 1).applyQuaternion(q1); const fwd = P[0].copy(F).clone(); S.set(1, 0, 0).applyQuaternion(q1); const side = S.clone()
    // ── head
    let yw = 0, pt = 0; const eyeH = o.eyes[0][1]; this.toCam = atan2(eye.x - this.x, eye.z - this.z)
    if (this.look) { a.copy(this.look).applyMatrix4(m1.copy(this.body).invert()); const h = hypot(a.x, a.z); yw = clamp(atan2(a.x, a.z), -1.1, 1.1); { const face = this.yaw + yw - this.toCam, far = this.cheat; if (this.mode !== 'swing' && abs(face) > far) yw = clamp(this.toCam + sign(face) * far - this.yaw, -1.5, 1.5) } pt = clamp(-atan2(a.y - eyeH, h + 0.15), -0.7, 0.7) }
    const upside = this.mode === 'swing' ? 1 : 0
    this.hy.to(yw * (1 - upside * 0.5), dt); this.hx.to(pt * 0.8 - this.lean.x * (this.long ? 0.6 : 0.75) + (this.long ? 0.12 * sin(this.ph * 4 * PI + 0.6) * go : 0.05 * two * go) + (this.mode === 'dance' ? 0.12 * sin(t * 15.7) : 0), dt); this.hz.to(-this.lz.x * 0.7 + 0.035 * sin(t * 0.9 + H * 3) + (this.mode === 'dance' ? 0.16 * sin(t * 7.85 + 0.5) : 0), dt)
    const hp = o.at.head ?? [0, 0, 0]
    if (o.neck) { // the head is a weight on a spring at the end of a very long neck
      const nb = o.neck[0], nh = o.neck[1], L0 = (nh[1] - nb[1]) * s; a.set(nb[0], nb[1], nb[2]).applyMatrix4(this.body)
      const bobf = go * 0.1 * s * sin(this.ph * 4 * PI + 0.9), rx = this.mode === 'dance' ? 0.16 * s * sin(t * 7.85) : 0
      c.set(nh[0], nh[1], nh[2]).applyMatrix4(this.body); c.addScaledVector(D, bobf + 0.12 * s * fast + rx); if (this.look && this.bow === 0) { d.copy(this.look).sub(c); const l = d.length(); c.addScaledVector(d, min(this.reachOut, l * 0.8) / max(l, 0.01)) }
      if (this.fresh) { this.nk.copy(c); this.nv.set(0, 0, 0) }
      const n = max(1, Math.ceil(dt / 0.01)), h = dt / n; for (let i = 0; i < n; i++) { this.nv.x += ((c.x - this.nk.x) * 170 - (this.nv.x - this.dir * this.speed) * 11) * h; this.nv.y += ((c.y - this.nk.y) * 150 - (this.nv.y - this.vy) * 9) * h; this.nv.z += ((c.z - this.nk.z) * 150 - this.nv.z * 10) * h; this.nk.addScaledVector(this.nv, h) }
      d.copy(this.nk).sub(a); const l = d.length(), lim = L0 * 1.35 + this.reachOut; if (l > lim) { this.nk.copy(a).addScaledVector(d, lim / l); this.nv.multiplyScalar(0.7) } if (this.nk.distanceToSquared(c) > 9) { this.nk.copy(c); this.nv.set(0, 0, 0) } if (this.mode === 'tumble') this.nk.y = max(this.nk.y, this.floorY + 0.5 * s)
      q1.setFromEuler(e1.set(this.hx.x + this.lean.x * 0.8, this.yaw * 0.78 + this.hy.x, 0, 'YXZ')); if (this.spin) { q2.setFromAxisAngle(V(0, 0, 1), this.spin); q1.premultiply(q2) } q1.multiply(q2.setFromAxisAngle(V(0, 0, 1), this.hz.x + clamp((this.nk.x - c.x) * 0.5, -0.5, 0.5))); if (this.turn > 0) q1.copy(this.qh.slerp(q1, 1 - exp(-22 * dt))); else this.qh.copy(q1)
      this.head.compose(this.nk, q1, b.set(s * lerp(1, sx, 0.4), s * lerp(1, sy, 0.6), s * lerp(1, sx, 0.4)))
    } else this.head.copy(this.body).multiply(m1.compose(a.set(hp[0], hp[1], hp[2]), q1.setFromEuler(e1.set(this.hx.x, this.hy.x * 0.85, this.hz.x, 'YXZ')), b.set(1, 1, 1)))
    this.headAt.set(0, eyeH - hp[1], o.eyes[0][2] - hp[2]).applyMatrix4(this.head); this.mouthAt.set(o.mouthAt[0] - hp[0], o.mouthAt[1] - hp[1], o.mouthAt[2] - hp[2]).applyMatrix4(this.head)
    this.ear.to(clamp(-this.vy * 0.05 + (run ? 0.35 * two * go : 0) - fast * 0.35, -0.9, 0.9), dt)
    // ── face
    this.faceT -= dt; const FN = FACES[this.faceT > 0 ? this.want : this.base], k = 1 - exp(-18 * dt); for (let i = 0; i < 8; i++) this.f[i] += (FN[i] - this.f[i]) * (i === 7 ? 1 : k)
    this.blink -= dt; if (this.blink < 0) { this.blink = rand(1.4, 4.8); this.blinkV = 1 } this.blinkV = max(0, this.blinkV - dt * 7)
    this.sacT -= dt; if (this.sacT < 0) { this.sacT = rand(0.35, 1.6); this.sac = [rand(-0.3, 0.3), rand(-0.2, 0.2)] }
    m1.copy(this.head).invert(); for (let i = 0; i < 2; i++) { let ex = this.sac[0], ey = this.sac[1]; const E = o.eyes[i]; if (this.look) { a.copy(this.look).applyMatrix4(m1); a.x -= E[0] - hp[0]; a.y -= E[1] - hp[1]; a.z -= E[2] - hp[2]; const l = a.length() + 0.01; ex = clamp((a.x / l) * 1.15, -0.72, 0.72) + this.sac[0] * 0.12; ey = clamp((a.y / l) * 1.15, -0.62, 0.62) + this.sac[1] * 0.12; if (a.z < 0) { const q = 0.72 / max(0.2, hypot(ex, ey)); ex *= q; ey *= q } }
      a.copy(eye).applyMatrix4(m1).sub(b.set(E[0] - hp[0], E[1] - hp[1], E[2] - hp[2])).normalize(); { const cx = a.x, cy = a.y, off = hypot(ex - cx, ey - cy); if (off > 0.62) { ex = cx + ((ex - cx) * 0.62) / off; ey = cy + ((ey - cy) * 0.62) / off } } this.eyeP[i * 2] = damp(this.eyeP[i * 2], ex, 20, dt); this.eyeP[i * 2 + 1] = damp(this.eyeP[i * 2 + 1], ey, 20, dt) }
    this.talkT = max(0, this.talkT - dt); this.op.to(max(this.f[6], this.talkT > 0 ? 0.3 + 0.65 * abs(sin(t * 21)) : 0), dt); this.flashK = max(0, this.flashK - dt * 2.4)
    // ── hands and feet (in the world, so they stay where they step)
    const air = this.mode === 'air' || this.mode === 'tumble', hk = 1 - exp(-(this.fresh ? 1e4 : 24) * dt), fk = 1 - exp(-(this.fresh ? 1e4 : this.mode === 'run' ? 60 : 16) * dt), shf = this.fresh ? 0 : dt
    for (let i = 0; i < 2; i++) {
      const w = i ? -1 : 1, H1 = this.hand[i], F1 = this.foot[i]; H1.x += (this.dir * this.speed + this.drift) * shf; H1.y += this.vy * shf; F1.x += (this.dir * this.speed + this.drift) * shf; F1.y += this.vy * shf
      // hands
      a.set(o.arm[0] * w, o.arm[1], o.arm[2]).applyMatrix4(this.body); const A = o.reach * s, want = this.hands[i], p = this.ph * 2 * PI + i * PI
      if (want) { b.copy(want); const l = b.distanceTo(a), lim = A * 1.7; if (l > lim) b.sub(a).multiplyScalar(lim / l).add(a) }
      else if (this.mode === 'tumble') b.copy(a).add(c.set(w * 0.6 * A * sin(t * 9 + i), 0.7 * A * cos(t * 11 + i * 2), 0.3 * A))
      else if (this.mode === 'swing') b.copy(a).addScaledVector(D, (side.dot(D) < 0 ? -w : w) * 0.96 * A).add(c.set(0, (0.3 + 0.12 * sin(t * 7 + i * 2)) * A, 0.3 * A)) // both out to the sides: upside down, his face is where his arms would hang
      else if (this.mode === 'slide') b.copy(a).addScaledVector(D, (i ? 0.72 : 0.86) * A).add(c.set(0, (i ? 0.2 : 0.46) * A, (i ? 0.5 : -0.2) * A)) // both out in front: lying back, his face is where his shoulders are
      else if (this.mode === 'dance') b.copy(a).addScaledVector(side, w * 0.55 * A).add(c.set(0, (sin(t * 7.85 + i * PI) > 0 ? 0.85 : 0.1) * A, 0.1 * A))
      else if (this.mode === 'sit') b.copy(a).addScaledVector(fwd, 0.55 * A).addScaledVector(side, w * 0.12 * A).add(c.set(0, -0.5 * A, 0))
      else if (air) { if (this.long) b.copy(a).addScaledVector(side, w * 0.55 * A).add(c.set(0, 0.55 * A * sin(t * 30 + i * 0.4), 0)); else b.copy(a).addScaledVector(D, (i ? -0.86 : 0.98) * A).add(c.set(0, ((i ? -0.12 : 0.2) + 0.1 * sin(t * 15 + i * 2)) * A, (i ? 0.42 : -0.1) * A)) } // one forward, one back: neither is behind his big head
      else if (this.mode === 'run') {
        const st = sin(p); if (this.long) { if (i === 1 && this.hold) b.copy(a).addScaledVector(D, 0.94 * A).add(c.set(0, (0.04 - 0.5 * clamp(this.bow) + 0.12 * sin(t * 8 + H)) * A, 0.3 * A)); else b.copy(a).addScaledVector(D, (0.2 - 0.3 * st) * A).addScaledVector(side, w * 0.3 * A).add(c.set(0, (-0.42 + this.flap * sin(t * 26 + i) * 0.7) * A, 0)) }
        else { b.copy(a).addScaledVector(D, (0.1 - 0.72 * st) * A).add(c.set(0, (-0.5 + 0.32 * abs(st)) * A, w * 0.2 * A)); if (this.panic > 0) { c.copy(a).addScaledVector(D, 0.88 * A); c.y += (0.3 + 0.22 * sin(t * 19 + i * 2.4)) * A; c.z += w * 0.3 * A; b.lerp(c, clamp(this.panic)) } }
      } else b.copy(a).addScaledVector(side, w * 0.26 * A).addScaledVector(fwd, 0.16 * A).add(c.set(0, (-0.78 + 0.03 * sin(t * 2 + i)) * A * lerp(1, sy, 0.6), 0))
      if (fl < 0.8) b.y = lerp(this.y + 0.08, b.y, fl); H1.lerp(b, this.hands[i] ? 1 - exp(-34 * dt) : hk); { const lim = A * (want ? 1.7 : 1.18), l = H1.distanceTo(a); if (l > lim) H1.sub(a).multiplyScalar(lim / l).add(a) } // an arm is an arm, not a rubber band
      // feet
      const hipZ = o.leg[0] * w * s * sx; let pit = 0
      if (this.mode === 'run') {
        const q = mod(this.ph + i * 0.5, 1), C = 0.4; let fx: number, fy: number
        if (q < C) { fx = lerp(reach, -reach * 0.95, q / C); fy = 0; pit = q < 0.06 ? -0.3 * go : 0 } else { const u = (q - C) / (1 - C); fx = lerp(-reach * 0.95, reach, ss(0, 1, u)); fy = sin(PI * u) ** 0.8 * leg * (this.long ? 0.42 : 0.5) * go * (0.35 + 0.65 * fast) + sin(PI * min(1, u * 1.6)) * leg * 0.14 * go; pit = lerp(1.15, -0.45, ss(0, 0.75, u)) * go }
        b.set(this.x, this.y, this.z).addScaledVector(D, fx).addScaledVector(G, fy).addScaledVector(side, hipZ * (1 - 0.45 * go)); b.y -= side.y * hipZ * (1 - 0.45 * go); if (go < 1) { c.set(o.leg[0] * w, 0, o.leg[2]).applyQuaternion(q2.setFromAxisAngle(UP, this.yaw)).multiplyScalar(s); b.lerp(c.add(a.set(this.x, this.y, this.z)), 1 - go) }
      } else if (this.mode === 'slide') { b.set(this.x, this.y + 0.1 * s + 0.12 * s * i, this.z + w * 0.09 * s).addScaledVector(D, leg * (1.05 - 0.35 * i)); pit = -0.9 }
      else if (this.mode === 'sit' && this.perch) { b.set(o.leg[0] * w * 1.7, 0.03, 0).applyQuaternion(q2.setFromAxisAngle(UP, this.yaw)).multiplyScalar(s).add(c.set(this.x, this.y, this.z)).addScaledVector(fwd, leg * 1.15); b.y += 0.02 * max(0, sin(t * 5)) * (i ? 1 : 0); pit = -0.15 }
      else if (this.mode === 'sit') { b.set(o.leg[0] * w * 1.15, 0, 0).applyQuaternion(q2.setFromAxisAngle(UP, this.yaw)).multiplyScalar(s).add(c.set(this.x, this.y, this.z)).addScaledVector(fwd, leg * 0.72); b.y -= leg * (0.42 + 0.07 * sin(t * 3 + i * 2)); pit = 0.25 }
      else if (this.mode === 'swing') { b.set(o.leg[0] * w, o.leg[1], 0).applyMatrix4(this.body).add(c.set(0.12 * w, 0.3 * leg, 0.12 * w)); b.addScaledVector(D, -0.5 * leg); pit = 0.8 }
      else if (air) { b.set(o.leg[0] * w, o.leg[1], o.leg[2]).applyMatrix4(this.body); if (this.mode === 'tumble') b.add(c.set(0.7 * leg * sin(t * 10 + i * 2.6), -0.6 * leg + 0.3 * leg * cos(t * 12 + i), 0.2 * leg * w)); else { const fr = i ? 1 : -1; b.addScaledVector(D, fr * leg * 0.78 + (this.long ? 0.25 * leg * sin(t * 22 + i * PI) : 0)); b.y -= leg * (fr > 0 ? 0.42 : 0.5) - clamp(-this.vy * 0.02, -0.15, 0.2) * leg; pit = fr > 0 ? -0.5 : 1.2 } }
      else { const dn = this.mode === 'dance' ? max(0, sin(t * 15.7 + i * PI)) * 0.12 * leg : 0; b.set(o.leg[0] * w * (this.mode === 'dance' ? 1.35 : 1.1), 0, o.leg[2]).applyQuaternion(q2.setFromAxisAngle(UP, this.yaw)).multiplyScalar(s); b.x += this.x; b.y = this.y + dn; b.z += this.z }
      if (fl < 0.8 && !air) b.y = lerp(this.y + 0.02, b.y, fl); F1.lerp(b, fk); if (this.mode !== 'run' && this.mode !== 'sit') { a.set(o.leg[0] * w, o.leg[1], o.leg[2]).applyMatrix4(this.body); const lim = leg * 1.3, l = F1.distanceTo(a); if (l > lim) F1.sub(a).multiplyScalar(lim / l).add(a) } this.fp[i] = damp(this.fp[i], pit, 26, dt); if (fl < 0.6) { const lid = this.y + 0.04 + H * fl; H1.y = min(H1.y, lid); F1.y = min(F1.y, lid) }
    }
    // ── tail
    if (o.tail) {
      a.set(o.tail[0], o.tail[1], o.tail[2]).applyMatrix4(this.body); const L1 = o.tailLen! * s, wag = sin(t * 5.2) * 0.07 * L1
      if (hang && this.hook) { const k = 1 - exp(-(this.turn > 0 ? 75 : 1e4) * dt); this.tail[2].lerp(this.hook, k); this.tail[1].lerp(b.copy(this.hook).lerp(a, 0.35).add(c.set(0.05, 0, 0.05)), k); this.tail[0].lerp(b.copy(a).lerp(this.hook, 0.3), k) }
      else if (this.mode === 'slide') { // along the ground behind him, not across his face
        for (let i = 0; i < 3; i++) { b.copy(a).addScaledVector(D, -[0.36, 0.76, 0.98][i] * L1); b.y = this.y + [0.05, 0.05, 0.2][i] * L1 + (i === 2 ? wag : 0); b.z = this.z - 0.3 * s; const q = this.tail[i]; q.x += this.dir * this.speed * shf; q.lerp(b, 1 - exp(-(this.fresh ? 1e4 : 24) * dt)) }
      }
      else {
        const back = run || air ? 1 : 0.35, up = 0.28 + 0.06 * two; b.copy(a).addScaledVector(D, -back * 0.42 * L1).addScaledVector(fwd, -(1 - back) * 0.4 * L1).add(c.set(0, (0.06 - this.vy * 0.02) * L1, 0.04))
        c.copy(a).addScaledVector(D, -back * 0.72 * L1).addScaledVector(fwd, -(1 - back) * 0.62 * L1); c.y += (up - this.vy * 0.045) * L1 + wag * 0.6; d.copy(a).addScaledVector(D, -back * 0.88 * L1).addScaledVector(fwd, -(1 - back) * 0.4 * L1); d.y += (up + 0.36 - this.vy * 0.06) * L1 + wag * 1.6; d.z += wag; const T3 = [b, c, d]
        for (let i = 0; i < 3; i++) { const q = this.tail[i]; q.x += (this.dir * this.speed + this.drift * 0.85) * shf; q.y += this.vy * shf * 0.7; q.lerp(T3[i], 1 - exp(-(this.fresh ? 1e4 : [26, 15, 10][i]) * dt)) }
      }
    }
    if (o.tail && !(hang && this.hook)) { d.copy(a); for (let i = 0; i < 3; i++) { const q = this.tail[i], lim = [0.52, 0.52, 0.5][i] * o.tailLen! * s, l = q.distanceTo(d); if (l > lim) q.sub(d).multiplyScalar(lim / l).add(d); d.copy(q) } } // it is as long as it is
    if (fl < 0.6) for (const q of this.tail) q.y = min(q.y, this.y + 0.04 + H * fl * 0.6)
    this.fresh = false; this.pv = sy
  }
  /** How fast something carries him along x, on top of his own running. Without it hands and feet lag behind. */
  drift = 0
  /** Head over heels: nothing of him goes below this. */
  floorY = -1e9
  /** How far from the camera the face may turn (radians). */
  cheat = 0.82; private toCam = 0
  /** How far the neck stretches towards what it looks at (metres). */
  reachOut = 0

  write(h: Herd) {
    const r = h.row(); if (r < 0) return
    const o = this.def, s = this.scale, hp = o.at.head ?? [0, 0, 0], head = this.head, body = this.body
    h.bone(r, B.body, body); h.bone(r, B.head, head)
    const lid = lerp(this.f[0], -0.5, this.blinkV > 0.45 ? 1 : this.blinkV * 2), wide = 1 + 0.12 * ss(1.72, 1.9, this.f[0])
    for (let i = 0; i < 2; i++) {
      const E = o.eyes[i], w = i ? -1 : 1, R = E[3] * wide; h.bone(r, B.eyeL + i, m2.copy(head).multiply(m1.compose(a.set(E[0] - hp[0], E[1] - hp[1], E[2] - hp[2]), q1.setFromEuler(e1.set(-0.04, w * 0.16, 0)), b.set(R, R * 1.05, R * 0.94))))
      const swirl = this.faceT > 0 && this.want === 'dizzy' ? 1 : 0; h.eye(r, i, this.eyeP[i * 2] - w * 0.1, this.eyeP[i * 2 + 1], this.f[2] * (i ? 0.92 : 1.06), swirl, lid, -this.f[1] * w, this.f[5] > 0.85 ? -1.0 : lid < 0 ? lid - 0.02 : -1.7)
      const br = o.brows; h.bone(r, B.browL + i, m2.copy(head).multiply(m1.compose(a.set(br[0] * w, br[1] - hp[1] + this.f[3] * 0.05 * (R / 0.15), br[2] - hp[2]), q1.setFromEuler(e1.set(0, w * 0.25, -this.f[4] * w)), b.set(1, 1, 1))))
      const ea = o.at[i ? 'earR' : 'earL']; if (ea) h.bone(r, B.earL + i, m2.copy(head).multiply(m1.compose(a.set(ea[0] - hp[0], ea[1] - hp[1], ea[2] - hp[2]), q1.setFromEuler(e1.set(0, -w * (0.12 + abs(this.ear.x) * 0.5), w * this.ear.x * 0.5)), b.set(1, 1, 1))))
    }
    const op = clamp(this.op.x, 0, 1.15); h.mouth(r, this.f[5], clamp(op), 0.62 + 0.3 * abs(this.f[5]) - (op > 0.4 && abs(this.f[5]) < 0.35 ? 0.22 : 0), this.f[7])
    if (o.at.jaw) h.bone(r, B.jaw, m2.copy(head).multiply(m1.compose(a.set(0, o.at.jaw[1] - hp[1], o.at.jaw[2] - hp[2]), q1.setFromAxisAngle(V(1, 0, 0), op * 0.72), b.set(1, 1, 1))))
    if (o.at.top) h.bone(r, B.top, m2.copy(head).multiply(m1.compose(a.set(0, o.at.top[1] - hp[1], o.at.top[2] - hp[2]), q1.setFromEuler(e1.set(-this.nv.x * 0.012 * this.dir - 0.1, 0, sin(this.t * 6) * 0.08)), b.set(1, 1, 1))))
    if (this.glasses && o.at.acc) h.bone(r, B.acc, m2.copy(head).multiply(m1.makeTranslation(0, o.at.acc[1] - hp[1], o.at.acc[2] - hp[2])))
    if (o.at.tail) h.bone(r, B.tail, m2.copy(body).multiply(m1.compose(a.set(o.at.tail[0], o.at.tail[1], o.at.tail[2]), q1.setFromEuler(e1.set(0.2 * sin(this.ph * 4 * PI) * (this.mode === 'run' ? 1 : 0.2), 0.14 * sin(this.ph * 2 * PI + 1), 0)), b.set(1, 1, 1))))
    if (o.at.pack) h.bone(r, B.pack, m2.copy(body).multiply(m1.compose(a.set(o.at.pack[0], o.at.pack[1], o.at.pack[2]), q1.setFromEuler(e1.set(0.16 * sin(this.ph * 4 * PI + 1) * (this.mode === 'run' ? 1 : 0), 0, 0.1 * sin(this.ph * 2 * PI))), b.set(1, 1, 1))))
    // arms
    const fat = clamp(1 / sqrt(max(0.35, this.pv)), 0.8, 1.3) * s
    for (let i = 0; i < 2; i++) {
      const w = i ? -1 : 1, X = P[0].set(o.arm[0] * w, o.arm[1], o.arm[2]).applyMatrix4(body), Y = P[3].copy(this.hand[i]), A = o.reach * s, len = X.distanceTo(Y), sag = max(0.03 * s, (A * 1.02 - len) * 0.62)
      S.set(1, 0, 0).transformDirection(body); P[1].copy(X).lerp(Y, 0.34).addScaledVector(S, w * sag * 0.75); P[1].y -= sag * 0.55; P[2].copy(X).lerp(Y, 0.72).addScaledVector(S, w * sag * 0.5); P[2].y -= sag * 0.5; h.noodle(r, N.armL + i, P, fat, fat)
      a.copy(Y).sub(P[2]); if (a.lengthSq() < 1e-5) a.set(0, -1, 0); G.set(0.25 * w, 0.2, 1); const hs = s * 1.0; frame(m1, Y, a, G, hs); if (i) m1.scale(b.set(1, 1, 1)); h.bone(r, B.handL + i, m1)
      if ((this.hold === 'R' && i === 1) || (this.hold === 'L' && !i)) { a.copy(P[3]).sub(P[2]).normalize(); b.set(0, 1, 0).addScaledVector(a, 0.4).normalize(); G.set(0.1, 0, 1); const low = this.long ? 0.085 * s : 0 /* a card is held by its lower edge */; h.bone(r, B.held, frame(m3, a.copy(Y).addScaledVector(b, -low), b, G, s * 1.25)) }
      // legs
      const HP = P[0].set(o.leg[0] * w, o.leg[1], o.leg[2]).applyMatrix4(body), FT = P[3].copy(this.foot[i]), fs = s; FT.y += 0.05 * s; const L1 = o.leg[1] * s, slack = max(0, L1 * 1.02 - HP.distanceTo(FT)), kn = this.long ? -(0.1 * L1 + slack * 0.55) : 0.08 * L1 + slack * 0.75, tr = this.mode === 'sit' ? 0 : 1
      P[1].copy(HP).lerp(FT, 0.36); P[2].copy(HP).lerp(FT, 0.72); D.set(this.dir, 0, 0); if (this.long) { P[1].addScaledVector(D, -kn * 0.45 * tr); P[2].addScaledVector(D, kn * tr); P[2].y += slack * 0.2 } else { P[1].addScaledVector(D, kn * tr); P[2].addScaledVector(D, kn * 0.4 * tr) } if (this.mode === 'sit') { P[1].y += 0.12 * L1 } h.noodle(r, N.legL + i, P, fat, fat)
      const yaw = this.mode === 'run' || this.mode === 'air' || this.mode === 'slide' ? lerp(this.yaw, this.dir * PI / 2, 0.55) : this.yaw; q1.setFromEuler(e1.set(this.fp[i], yaw + w * 0.12, 0, 'YXZ')); if (this.slope && this.mode === 'run') q1.premultiply(q2.setFromAxisAngle(V(0, 0, 1), this.slope)); if (this.mode === 'swing') q1.multiply(q2.setFromAxisAngle(V(1, 0, 0), 2.4)); a.copy(this.foot[i]); if (this.mode === 'run') a.y += max(0, sin(this.fp[i])) * (this.long ? 0.2 : 0.1) * s /* he pushes off with the toes: they stay above the floor */; h.bone(r, B.footL + i, m1.compose(a, q1, b.set(fs, fs, fs)))
    }
    if (o.tail) { P[0].set(o.tail[0], o.tail[1], o.tail[2]).applyMatrix4(body); P[1].copy(this.tail[0]); P[2].copy(this.tail[1]); P[3].copy(this.tail[2]); h.noodle(r, N.back, P, s, s) }
    if (o.neck) { const nb = o.neck[0]; P[0].set(nb[0], nb[1], nb[2]).applyMatrix4(body); P[3].copy(this.nk); a.set(0, 1, 0).transformDirection(body); b.set(0, 1, 0).transformDirection(head); const L0 = P[0].distanceTo(P[3]); P[1].copy(P[0]).addScaledVector(a, L0 * 0.42); P[2].copy(P[3]).addScaledVector(b, -L0 * 0.36).addScaledVector(D.set(sin(this.yaw), 0, cos(this.yaw)), -0.1 * s); h.noodle(r, N.neck, P, s, s) }
    if (this.flashK > 0) h.flash(r, this.flashC, clamp(this.flashK)); if (this.tint) h.tint(r, this.tint.pal, this.tint.c)
    if (this.soft) h.jiggle(r, 0, this.soft * sin(this.t * 20) * 0.03, 0)
  }
}
void floor; void min
