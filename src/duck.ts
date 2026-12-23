// The rubber duck. It walks in a line (z = 0), hops, and its quack is a push on everything near.
import * as THREE from 'three'
import { plain, scene, make } from './gfx'
import { RAPIER, Thing, blast, clock, solid as _s, things, world } from './phys'
import { clamp, ease, lerp, rad, rnd } from './util'
void _s

export const input = { left: false, right: false, /** wheel or swipe still to be walked, in units */ debt: 0, jump: 0, quack: false }
const RUN = 5.5, JUMP = 14.6, JUMP2 = 13.2

class Duck {
  root = new THREE.Group()
  skin!: THREE.Group
  body!: RAPIER.RigidBody
  col!: RAPIER.Collider
  x = 3.4; y = 0.6; vx = 0; vy = 0
  a = new THREE.Vector3(); b = new THREE.Vector3()
  face = 1; yaw = 0.9; ground: Thing | null = null; grounded = true; coyote = 0; jumps = 0
  walked = 0; squash = 0; squashV = 0; flat = 0; spin = 0; roll = 0; talk = 0; blockT = 0
  held = 0; charge = 0; still = 0; steps = 0; moved = false
  frozen = 0
  /** It talks, and nothing comes out. */
  mime = false
  /** Off its line, while something carries it. */
  z = 0
  /** Something else carries it (the train, the turntable, fast forward). */
  carried: ((dt: number) => void) | null = null
  shipped!: THREE.Mesh
  on = {
    step: (_side: number) => {}, jump: (_second: boolean) => {}, land: (_v: number, _on: Thing | null) => {}, quack: (_big: number) => {}, touch: (_t: Thing, _side: number) => {}, barge: () => {},
  }

  init(x: number) {
    this.x = x
    this.skin = make('duck', 'now')
    const holder = new THREE.Group(); holder.add(this.skin); this.root.add(holder); this.holder = holder
    scene.add(this.root)
    this.body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x, 0.62, 0).lockRotations().enabledTranslations(true, true, false).setCcdEnabled(true).setCanSleep(false))
    this.col = world.createCollider(RAPIER.ColliderDesc.capsule(0.17, 0.41).setMass(1.4).setFriction(0).setRestitution(0), this.body)
    this.b.set(x, 0.62, 0); this.a.copy(this.b)
    const c = document.createElement('canvas'); c.width = 512; c.height = 224
    const g = c.getContext('2d')!; g.strokeStyle = g.fillStyle = 'rgba(196,20,24,.92)'; g.lineWidth = 14; g.strokeRect(12, 12, 488, 200); g.font = '800 122px "Bricolage Grotesque Variable", sans-serif'; g.textAlign = 'center'; g.fillText('SHIPPED', 256, 156, 440)
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace
    this.shipped = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.38), plain('now', { map: t, transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2 }))
    this.shipped.visible = false
    holder.add(this.shipped)
  }
  holder!: THREE.Group

  get dir() { const d = (input.right ? 1 : 0) - (input.left ? 1 : 0); return d || (Math.abs(input.debt) > 0.15 ? Math.sign(input.debt) : 0) }

  jump(v?: number) {
    if (this.carried || this.frozen > 0) return
    const first = this.coyote > 0
    if (!first && this.jumps >= 2) return
    if (!first && this.jumps === 0) this.jumps = 1
    this.jumps++; this.coyote = 0; this.grounded = false; this.ground = null
    this.vy = v ?? (first ? JUMP : JUMP2); this.body.setLinvel({ x: this.vx, y: this.vy, z: 0 }, true)
    this.squashV = 5
    if (!first) this.spin = 1
    this.on.jump(!first)
  }
  launch(vx: number, vy: number) { this.vx = vx; this.vy = vy; this.grounded = false; this.coyote = 0; this.jumps = 1; this.push(vx) ; this.spin = 1 }
  private flung = 0
  private stuck = 0; private mark = 0; private markD = 0
  private push(vx: number) { this.flung = 0.5; this.vx = vx }

  quack(power: number) {
    const big = power > 0.65
    this.squashV = big ? -9 : -5
    blast(this.x, this.y + 0.3, 0, big ? 9 : 3.4, big ? lerp(11, 17, power) : 8.5)
    this.on.quack(big ? power : 0)
  }
  teleport(x: number, y = 0.62) { this.x = x; this.y = y; this.vx = this.vy = 0; this.body.setTranslation({ x, y, z: 0 }, true); this.body.setLinvel({ x: 0, y: 0, z: 0 }, true); this.b.set(x, y, 0); this.a.copy(this.b); input.debt = 0 }

  /** Before each physics step. */
  tick(h: number) {
    if (this.carried) { this.a.copy(this.b); this.carried(h); this.b.set(this.x, this.y, this.z); this.body.setTranslation({ x: this.x, y: this.y, z: 0 }, true); this.body.setLinvel({ x: 0, y: 0, z: 0 }, true); return }
    const p = this.body.translation(), l = this.body.linvel()
    this.a.copy(this.b); this.z *= 0.8; this.b.set(p.x, p.y, this.z)
    const went = p.x - this.x
    this.x = p.x; this.y = p.y
    if (Math.abs(input.debt) > 0) { const s = Math.sign(input.debt); input.debt -= went; if (Math.sign(input.debt) !== s) input.debt = 0; input.debt *= 1 - h * 0.5; if (Math.abs(input.debt) < 0.05) input.debt = 0 }
    this.frozen = Math.max(0, this.frozen - h); this.flung = Math.max(0, this.flung - h)

    // what is it standing on?
    let ground: Thing | null = null, hit = false
    for (const dx of [0, -0.26, 0.26]) {
      const r = world.castRay(new RAPIER.Ray({ x: p.x + dx, y: p.y, z: 0 }, { x: 0, y: -1, z: 0 }), dx ? 0.62 : 0.68, true, undefined, undefined, this.col)
      if (r) { hit = true; ground ??= (r.collider.parent()?.userData as Thing) ?? null }
    }
    const was = this.grounded, fall = -this.vy
    if (this.vy > 1) hit = false
    this.grounded = hit
    if (hit) {
      this.coyote = 0.1; this.jumps = 0; this.ground = ground
      if (!was && fall > 3) { this.squashV = -clamp(fall * 0.42, 1, 8); this.on.land(fall, ground); ground?.onLand?.(fall) }
      ground?.onStand?.()
    } else { this.coyote -= h; if (this.coyote <= 0) this.ground = null }

    // walk
    const d = this.frozen > 0 ? 0 : this.dir, fast = Math.abs(input.debt) > 3 ? 1.45 : 1
    const want = d * RUN * fast, k = this.flung > 0 ? 0 : this.grounded ? 13 : 6
    this.vx = lerp(this.flung > 0 ? this.vx : l.x, want, k ? ease(k, h) : 0)
    if (d) { this.face = d; this.still = 0; this.moved = true } else this.still += h
    // gravity by hand: light on the way up while the key is held, heavy on the way down
    const vy0 = this.vy
    this.vy = hit && this.vy <= 0 ? Math.min(0, l.y) : Math.max(-26, this.vy - 42 * h * (this.vy > 0 && !this.lift ? 1.5 : this.vy < 0 ? 1.12 : 1))
    if (!hit && vy0 > 2 && l.y < vy0 * 0.2) this.vy = Math.min(this.vy, 0)
    if (input.jump > 0) { input.jump -= h; if (this.coyote > 0 || (this.jumps < 2 && input.jump > 0.08)) { this.jump(); input.jump = 0 } }
    this.body.setLinvel({ x: this.vx, y: this.vy, z: 0 }, true)

    // something in the way: shoulder it aside, or hop up if it is part of the shelf
    if (d && Math.abs(went) < Math.abs(want) * h * 0.35 && this.flung <= 0) this.blockT += h; else this.blockT = Math.max(0, this.blockT - h * 3)
    const side = d || this.face
    const r = world.castRay(new RAPIER.Ray({ x: p.x, y: p.y - 0.3, z: 0 }, { x: side, y: 0, z: 0 }), 0.62, true, undefined, undefined, this.col) ??
      world.castRay(new RAPIER.Ray({ x: p.x, y: p.y + 0.25, z: 0 }, { x: side, y: 0, z: 0 }), 0.62, true, undefined, undefined, this.col)
    if (!r && d && this.blockT > 0.4 && this.grounded) { this.blockT = 0; this.jump() }      // a corner beside the lane
    if (r && d) {
      const t = r.collider.parent()?.userData as Thing | undefined
      if (t) { t.onTouch?.(side); this.on.touch(t, side) }
      if (this.blockT > 0.12) {
        if (t && t.body!.isDynamic() && !t.solid) {
          this.blockT = 0; this.squashV = -3
          // out of the lane, to the side it is on already
          const w = 6 / Math.pow(Math.max(t.mass, 0.3), 0.35), off = t.mid.clone().applyQuaternion(t.b.q).add(t.b.p).z
          t.kick(side * w * 0.8, w * 0.55, (Math.abs(off) > 0.12 ? Math.sign(off) : Math.random() < 0.5 ? -1 : 1) * w * rnd(0.6, 1), 1)
        } else if (this.grounded) { this.blockT = -0.25; this.jump() }
        else if (this.jumps < 2 && this.vy < 4) { this.blockT = -0.25; this.jump() }
      }
    }
    // walking and getting nowhere: it loses its patience with the whole pile
    if (d && this.flung <= 0) { this.stuck += h; if (Math.abs(p.x - this.mark) > 0.7 || d !== this.markD) { this.mark = p.x; this.markD = d; this.stuck = 0 } } else { this.stuck = 0; this.mark = p.x }
    if (this.stuck > 0.55) { this.stuck = 0; this.on.barge(); blast(p.x + d * 0.7, p.y - 0.2, 0, 2.1, 9); this.grounded = true; this.coyote = 0.1; this.jump(); this.vx = d * RUN; this.flung = 0.18 }
    if (this.grounded && Math.abs(this.vx) > 0.6) {
      const n = Math.floor(this.walked / 0.62); this.walked += Math.abs(went)
      if (Math.floor(this.walked / 0.62) !== n) { this.steps++; this.on.step(this.steps % 2 ? 1 : -1) }
    }
    if (input.quack) this.held += h
    this.charge = lerp(this.charge, input.quack && this.held > 0.22 ? clamp((this.held - 0.22) / 0.85) : 0, ease(14, h))
  }
  lift = false
  press(down: boolean) {
    if (down && !input.quack) { input.quack = true; this.held = 0 }
    else if (!down && input.quack) { input.quack = false; this.quack(clamp((this.held - 0.22) / 0.85)); this.held = 0 }
  }

  /** Every frame: the waddle, the squash, where it looks. */
  pose(k: number, dt: number) {
    this.root.position.lerpVectors(this.a, this.b, k)
    this.root.position.y -= 0.58
    const run = clamp(Math.abs(this.vx) / RUN, 0, 1.3), ph = (this.walked / 0.62) * Math.PI
    this.yaw += (this.face * (run > 0.05 ? 1.02 : 0.62) - this.yaw) * ease(9, dt)
    this.squashV += (-this.squash * 210 - this.squashV * 13) * dt; this.squash = clamp(this.squash + this.squashV * dt, -0.5, 0.5)
    this.flat = Math.max(0, this.flat - dt)
    const talk = this.talk * 0.13
    let sy = 1 + this.squash * 0.75 + talk - this.charge * 0.24
    if (this.flat > 0) sy = lerp(sy, 0.2, clamp(this.flat * 3)) 
    const sx = 1 / Math.sqrt(Math.max(0.16, sy))
    this.holder.scale.set(sx, sy, sx)
    this.spin = Math.max(0, this.spin - dt * 2.1)
    const s = 1 - this.spin, tw = this.spin > 0 ? (s * s * (3 - 2 * s)) * Math.PI * 2 : 0
    this.holder.rotation.set(0, this.yaw, 0)
    this.root.rotation.z = Math.sin(ph) * 0.13 * run * (this.grounded ? 1 : 0.2) - this.vx * 0.012 - this.face * tw + (this.charge ? rnd(-1, 1) * 0.03 * this.charge : 0)
    this.root.rotation.x = 0
    // turning over goes round its middle
    if (tw) { this.root.position.x += Math.sin(this.root.rotation.z) * 0.58; this.root.position.y += 0.58 - Math.cos(this.root.rotation.z) * 0.58 }
    this.holder.position.y = this.grounded ? Math.abs(Math.cos(ph)) * 0.06 * run : 0
    if (this.shipT > 0) { this.shipT -= dt; this.shipped.visible = true; (this.shipped.material as THREE.MeshStandardMaterial).opacity = clamp(this.shipT / 3) } else this.shipped.visible = false
  }
  shipT = 0
  stamp() { this.flat = 1.5; this.shipT = 40; this.frozen = 1.1; this.squashV = 0 }
}
export const duck = new Duck()
void things; void clock; void rad
