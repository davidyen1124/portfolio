// Before 2012 the page is white, and then it ends. It was lying on his desk the whole time: he jumps down.
import { Vector3 } from 'three'
import type { Group } from 'three'
import { fx } from '../fx'
import { view } from '../gfx'
import { input } from '../input'
import { Level } from '../level'
import { PaperWay, ahead, print } from '../paperway'
import { sound } from '../sound'
import { cos, damp, max, ss } from '../util'

/** A white page that ends: he runs up to its edge and hangs on. */
export abstract class Brink extends Level {
  floor = 'paper' as const; bare = true; step = 0; protected s = 0; protected abstract stop: number; protected way!: PaperWay; private drop0 = 0
  cam: (f: { x: number; y: number; zoom: number; k: number; rise: number }) => void = () => {}; onStop: () => void = () => {}
  /** What is printed at its start. */
  protected abstract lines: [string, number][]
  load() { return ahead(this.lines.map(([t, s]) => [t, 'serif', s])) }
  protected paper() {
    this.way = new PaperWay(this.len, -27, 40, 20); this.way.put(this.x0, { name: '', role: '', when: '', what: '' }, true /* none of that is shown here */); this.way.root.children.forEach((c) => { if ((c as Group).isGroup) c.visible = false })
    this.lines.forEach(([t, s], i) => { const m = print(t, 'serif', s); m.position.set(this.x0 + 9.5, [3.7, 2.35, 1.45][i], -5.4); this.root.add(m) })
  }
  protected next() { this.step++; this.s = 0 }
  protected arrive() {
    const G = this.go, R = G.run, a = R.a; this.next(); this.onStop(); R.state = 'off'; R.x = this.x0 + this.stop; R.vx = R.vy = 0; Object.assign(a, { x: R.x, mode: 'stand', speed: 0, vy: 0, bow: 0.5, panic: 1, spin: 0, pitch: 0 })
    a.face('shock', 1.2); a.thump(3); G.sfx('slide'); fx.burst('sheet', R.x + 0.8, 0.1, 5, { vx: 3, vy: 2 }); sound.hush(); void sound.play('')
  }
  /** Whoever arrives in the air comes down first. */
  protected down(dt: number) { const R = this.go.run, a = R.a; if (R.y <= 0) return; this.drop0 += 36 * dt; R.y = max(0, R.y - this.drop0 * dt); a.y = R.y; a.mode = R.y > 0 ? 'air' : 'stand'; if (R.y === 0) { a.thump(3); this.go.sfx('landpaper') } }
  /** Arms going round, looking down. True when he has his balance back. */
  protected teeter() { const a = this.go.run.a, s = this.s; a.bow = 0.5 * cos(s * 7) * (1 - ss(0.5, 1.1, s)); a.look = new Vector3(a.x + 3, -2, 1); if (s < 1.35) return false; a.panic = 0; a.bow = 0; return true }
  protected close(dx: number, k: number, rise = 0) { this.cam({ x: this.x0 + this.stop + dx, y: 0, zoom: view.tall ? 0.9 : 0.82, k, rise }) }
  protected lips() { const who = sound.speaking?.who; if (who === 'david') this.go.run.a.talk(0.12); else if (who === 'janet') this.go.flock.lead().a.talk(0.12) }
  drop() { super.drop(); this.way?.drop() }
  leave() { this.go.flock.stopAt = Infinity }
}
export class Edge extends Brink {
  len = 41.7; protected stop = 40; onLeap: () => void = () => {}; /** The desk is there. */ ready = () => true; private told = false
  protected lines: [string, number][] = [['Education', 1.5], ['Tamkang University', 1], ['B.S. Computer Science, 2015', 0.62]]
  make() {
    const G = this.go; this.paper()
    this.page(17, 0.85, 'school'); this.at(22, () => G.say('edge', { over: true })); this.tick((dt) => this.play(dt))
  }
  private play(dt: number) {
    const G = this.go, R = G.run, a = R.a, x = R.x - this.x0; this.s += dt; this.speed = x > 22 ? 4.3 : 6.4; if (x > 20) G.flock.stopAt = this.x0 + this.stop - 3.4
    if (this.step === 0) { if (x >= this.stop) { this.arrive(); this.close(-1.2, 1.5) } return }
    if (this.step > 2) return
    this.down(dt)
    if (this.step === 1) { if (this.teeter()) { this.next(); this.close(0.6, 2.2); sound.say('after', { over: true }) } }
    else { a.yaw = damp(a.yaw, 0.76, 8, dt); a.bow = 0.15; a.look = new Vector3(R.x + 5, -1, 3); if (this.s > 0.9 && !this.told) { this.told = true; G.hint('jump', 'jump') } if (this.ready() && (this.s > 3.4 || (this.s > 0.5 && input.take('jump', 0.3)))) { this.next(); G.hint(''); this.onLeap() } }
    this.lips()
  }
}
