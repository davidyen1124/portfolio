// What happens to every engineer sooner or later. Every quarter of a minute one of these comes by on its own; some rooms set one off themselves.
import * as THREE from 'three'
import { key, load, roomAt, roomEnv, scene, view } from './gfx'
import { blast, clock, gravity, things } from './phys'
import { duck } from './duck'
import { babies } from './babies'
import { balls, people, type Flock } from './flock'
import { sound } from './sound'
import { after, slowmo, state } from './game'
import { burst, puff, smoke } from './fx'
import { warm } from './warm'
import { coarse, pick, rnd } from './util'

type Kind = 'bug' | 'down' | 'friday' | 'scale' | 'dark' | 'leak' | 'traffic'
const LINES: Record<Kind, string> = { bug: 'c-bug', down: 'c-down', friday: 'c-friday', scale: 'c-scale', dark: 'c-dark', leak: 'c-leak', traffic: 'c-traffic' }
class Chaos {
  now: Kind | '' = ''
  t = 0
  private wait = 16
  private deck: Kind[] = []
  private hits = 0
  private bug?: THREE.Group; private windup?: THREE.Object3D; private bugX = 0; private bugV = 0; private bugY = 0; private bugUp = 0; private bugs = 0
  private pearls?: Flock; private users?: Flock; private left = 0; private tick = 0
  /** 0–1: how much of the light is a disco. */
  disco = 0; private beat = 0
  busy = false

  /** Everything loose near the duck gets a push. */
  private kick(p: number, up = 1) { const r = view.vw / 2 + 2; for (const t of things) if (!t.away && t.body?.isDynamic() && t.body.isEnabled() && Math.abs(t.x - duck.x) < r) t.kick(rnd(-p, p) * 0.7, rnd(0.4, 1) * p * up, rnd(-p, p) * 0.4, 0.8) }
  fire(k: Kind, talk = true) {
    if (this.now) this.end()
    this.now = k; this.t = 0; this.hits = 0; this.tick = 0
    if (talk) sound.say(LINES[k], { urgent: true })
    sound.bark(k === 'dark' || k === 'scale' ? 'yay' : 'uhoh', duck.x, 0.6)
    if (k === 'down') { sound.hit('zap', duck.x, 0.8); gravity(-1.2); this.kick(3.2, 1.4); babies.scatter(5); if (!duck.carried) duck.launch(duck.vx, 7) }
    if (k === 'scale') { duck.grow(2.1); sound.hit('inflate', duck.x, 1); babies.scatter(4) }
    if (k === 'dark') { babies.dance = 9; void sound.play('hoedown', 1.12) }
    if (k === 'leak') { this.left = coarse ? 44 : 110; }
    if (k === 'traffic') { this.left = coarse ? 34 : 70 }
    if (k === 'bug') { this.bugs = 0; this.hatch() }
  }
  /** Everything it throws around is made before it is needed. */
  async init() {
    const [src, users] = await Promise.all([load('bug'), people('now')])
    this.users = users; this.pearls = balls('now', coarse ? 60 : 130, '#1c0f0a', { r: 0.17, mass: 0.05, bounce: 0.62, slip: 0.2, rough: 0.08, shadow: !coarse })
    const g = src.clone(true); g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.material = (m.material as THREE.MeshStandardMaterial).clone(); (m.material as THREE.MeshStandardMaterial).envMap = roomEnv('now'); m.castShadow = true } }); this.bug = new THREE.Group(); this.bug.add(g); this.bug.visible = false; scene.add(this.bug); this.windup = g.getObjectByName('key')
    await warm(); this.armed = true
  }
  private armed = false
  private hatch() {
    this.bug!.visible = true; this.bugX = duck.x + duck.face * (view.vw * 0.45); this.bugV = -duck.face * 7; this.bugY = 0; babies.lure = { x: () => this.bugX, z: 0.4 }; sound.hit('ratchet', this.bugX, 1, 1.4); sound.hit('ticks', this.bugX, 1.2, 1.3)
  }
  private catch() {
    const n = ++this.bugs; sound.hit('squeal', this.bugX, 0.7, 1.4); burst(this.bugX, 0.6, 0.6, 26, 6, ['#ffd257', '#7dffb0', '#ff5d73', '#fff'], 0.8, 0.13); puff(this.bugX, 0.4, 0.6, 7, 0.3); sound.bark('yay', this.bugX, 0.7)
    this.bugY = 0.01; this.bugUp = 11; this.bugV = (Math.random() < 0.5 ? -1 : 1) * (6 + n * 1.5)
    if (n >= 3) { sound.say('c-bug2', { urgent: true }); babies.burst(3, this.bugX, 0.6, 0.4, 8); this.end() }
  }
  end() {
    const k = this.now; this.now = ''; this.wait = rnd(13, 20)
    if (k === 'down') { gravity(-42); after(0.02, () => {}); after(0.55, () => { sound.hit('boom', duck.x, 0.8); view.shake = 0.3; blast(duck.x, -0.5, 0, 12, 7, undefined, true) }) }
    if (k === 'scale') { duck.grow(1); sound.hit('squeal', duck.x, 0.7, 1.2) }
    if (k === 'dark') { babies.dance = 0; void sound.play(this.tune) }
    if (k === 'bug') { babies.lure = null; const b = this.bug; if (b) b.visible = false }
  }
  /** What the room plays, for after the party. */
  tune = 'caper'
  step(h: number, playing: boolean) {
    this.t += h
    if (!this.now) {
      if (!playing || !this.armed || this.busy || state.quiet || duck.carried) return
      if ((this.wait -= h) > 0 || sound.busy) return
      if (!this.deck.length) this.deck = (['bug', 'scale', 'down', 'traffic', 'friday', 'dark', 'leak'] as Kind[]).map((k) => ({ k, r: Math.random() })).sort((a, b) => a.r - b.r).map((q) => q.k)
      this.fire(this.deck.pop()!); return
    }
    const k = this.now, t = this.t
    if (k === 'down') { for (const o of things) if (!o.away && o.awake && o.body!.isDynamic() && o.pos.y > 5.6 && o.vel.y > 0) o.body!.setLinvel({ x: o.vel.x, y: -1, z: o.vel.z }, true); if (duck.y > 5.4 && duck.vy > 0) duck.vy = -1; if (t > 6.5) this.end() }
    else if (k === 'friday') { view.shake = Math.max(view.shake, 0.11); if ((this.tick -= h) < 0) { this.tick = 0.16; this.kick(3.4); babies.blast(duck.x, -1, 0, 12, 4); sound.hit(pick(['heavy', 'wood', 'metal', 'glass']), duck.x + rnd(-6, 6), 0.5) } if (t > 3.6) this.end() }
    else if (k === 'scale') { if (t > 9) this.end() }
    else if (k === 'dark') { if ((this.beat -= h) < 0) { this.beat = 0.42; this.kick(2.6); if (duck.grounded && !duck.dir && !duck.carried) duck.jump(8) } if (t > 9) this.end() }
    else if (k === 'leak') { if (this.left > 0 && (this.tick -= h) < 0) { this.tick = 0.045; this.left--; this.pearls!.light(roomAt(duck.x).id); this.pearls!.drop(duck.x + rnd(-1.2, 1.2) + duck.face * 2.6, rnd(6.8, 8), rnd(-1.6, 1.3), rnd(-3, 3), -6, 0); if (this.left % 4 === 0) sound.hit('tiny', duck.x, 0.5, 1.4) } if (t > 8) this.end() }
    else if (k === 'traffic') { if (this.left > 0 && this.users && (this.tick -= h) < 0) { this.tick = 0.05; this.left--; this.users.light(roomAt(duck.x).id); const s = -duck.face; this.users.drop(duck.x - s * (view.vw * 0.5 + 1), rnd(0.6, 2.6), rnd(-1.5, 1.4), s * rnd(9, 15), rnd(1, 6), 0); if (this.left % 5 === 0) sound.hit('wood', duck.x - s * 5, 0.5, 1.3) } if (t > 7) this.end() }
    else if (k === 'bug' && this.bug?.visible) {
      this.bugX += this.bugV * h; if (Math.abs(this.bugX - duck.x) > view.vw * 0.46) this.bugV = Math.sign(duck.x - this.bugX) * Math.abs(this.bugV); if (Math.random() < h * 0.7) this.bugV *= -1
      if (this.bugY > 0 || this.bugUp > 0) { this.bugUp -= 42 * h; this.bugY = Math.max(0, this.bugY + this.bugUp * h); if (!this.bugY) this.bugUp = 0 } else if (Math.random() < h * 1.4) this.bugUp = 9
      this.hits -= h
      if (this.hits <= 0 && (Math.abs(this.bugX - duck.x) < 0.8 && Math.abs(this.bugY - (duck.y - 0.6)) < 1 || babies.list.some((b) => (b.st === 'loose' || b.st === 'fly') && b.v.length() > 9 && Math.abs(b.b.x - this.bugX) < 0.6 && Math.abs(b.b.y - this.bugY) < 0.8))) { this.hits = 0.9; this.catch() }
      if (t > 15) this.end()
    }
  }
  frame(dt: number) {
    const t = clock.t
    if (this.windup) this.windup.rotation.y = t * 9
    if (this.bug?.visible) { this.bug.position.set(this.bugX, this.bugY + Math.abs(Math.sin(t * 22)) * 0.07, 0.4); this.bug.rotation.y = this.bugV > 0 ? Math.PI / 2 : -Math.PI / 2; this.bug.rotation.x = 0; if (Math.random() < dt * 14) smoke.add(this.bugX, 0.15, 0.5, 0, 0.4, 0, 0.5, 0.2, '#cfc8bd', { grow: 0.5, a: 0.3 }) }
    this.disco += ((this.now === 'dark' ? 1 : 0) - this.disco) * Math.min(1, dt * 5)
    this.users?.light(roomAt(duck.x).id); this.pearls?.light(roomAt(duck.x).id)
  }
  /** After the room's own light has been set. */
  glow() { if (this.disco > 0.02) { key.color.lerp(C.setHSL((clock.t * 0.62) % 1, 0.95, 0.55), this.disco); key.intensity *= 1 + this.disco * (0.5 + Math.sin(clock.t * 15) * 0.5) } }
  tidy() { if (this.now) this.end(); this.pearls?.clear(); this.users?.clear(); this.wait = 16 }
}
const C = new THREE.Color()
export const chaos = new Chaos()
void slowmo
