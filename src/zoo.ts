// Everybody who is not a recruiter: one herd per species, made when the first of them is needed.
import { scene, view } from './gfx'
import type { Actor } from './actor'
import type { Matrix4 } from 'three'
import { B, Herd } from './species'
import { abs } from './util'

const ROWS: Record<string, number> = { david: 2, goat: 7, moose: 5, hippo: 6, frog: 14, owl: 14, tortoise: 1, cat: 2, pig: 1, santa: 1, ball: 9, ostrich: 6, flock: 8, shade: 8, egg: 14, bunch: 4 }
class Zoo {
  herds = new Map<string, Herd>()
  need(...kinds: string[]) { for (const k of kinds) if (!this.herds.has(k)) { const h = new Herd(k, ROWS[k] ?? 4); this.herds.set(k, h); scene.add(h.group); h.group.visible = false } }
  begin() { for (const h of this.herds.values()) h.begin() }
  draw(a: Actor) { if (abs(a.x - view.x) > view.w * 0.62 + 3 + abs(a.z) * 0.6) return; const h = this.herds.get(a.kind); if (h) a.write(h) }
  /** Something with one bone: a lampshade, a bunch of bananas. */
  thing(kind: string, m: Matrix4) { const h = this.herds.get(kind), r = h ? h.row() : -1; if (h && r >= 0) h.bone(r, B.body, m) }
  end() { for (const h of this.herds.values()) h.end() }
}
export const zoo = new Zoo()
