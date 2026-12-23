// What was found so far, and the small clock that gags are timed with.
import { FACTS } from './facts'
import { sound } from './sound'

export const state = { found: new Set<string>(), quacks: 0, megas: 0, said: new Set<string>(), /** Fast forward: nothing counts, nobody speaks. */ quiet: false }
export const hooks = { fact: (_id: string) => {} }

export function fact(id: string) {
  if (state.quiet || state.found.has(id) || !FACTS[id]) return
  state.found.add(id); hooks.fact(id)
}
/** A line that is said once, the first time its moment comes. */
export function once(id: string, o: Parameters<typeof sound.say>[1] = {}) {
  if (state.quiet || state.said.has(id)) return false
  state.said.add(id); sound.say(id, { ...o, lost: () => state.said.delete(id) }); return true
}

// ——— timers in game time, so a hidden tab doesn't fire them all at once
interface Timer { t: number; f: () => void }
let timers: Timer[] = []
export let now = 0
export function after(t: number, f: () => void) { const q = { t: now + t, f }; timers.push(q); return () => { timers = timers.filter((x) => x !== q) } }
const moves = new Set<{ t: number; d: number; f: (k: number) => void; done?: () => void }>()
/** Runs f(0…1) over d seconds. */
export function tween(d: number, f: (k: number) => void, done?: () => void) { moves.add({ t: 0, d, f, done }) }
export function tick(dt: number) {
  now += dt
  for (const m of moves) { m.t += dt; const k = Math.min(1, m.t / m.d); if (k === 1) moves.delete(m); m.f(k); if (k === 1) m.done?.() }
  for (const t of timers.filter((x) => x.t <= now)) { timers.splice(timers.indexOf(t), 1); t.f() }
}
/** How fast the world runs. A big hit holds it back for a moment. */
export const pace = { now: 1, want: 1, hold: 0 }
export function slowmo(k = 0.3, t = 0.35) { pace.now = Math.min(pace.now, k); pace.want = k; pace.hold = t }
export function paced(dt: number) { pace.hold -= dt; if (pace.hold < 0) pace.want = 1; pace.now += (pace.want - pace.now) * Math.min(1, dt * 9); return dt * pace.now }
