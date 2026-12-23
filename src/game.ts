// What is known and broken so far, and the small clock that gags are timed with.
import { FACTS } from './facts'
import { sound } from './sound'
import { pick } from './util'

export const state = { found: new Set<string>(), bill: new Map<string, { n: number; price: number }>(), total: 0, broken: 0, quacks: 0, megas: 0, said: new Set<string>(), /** Fast forward: nothing counts, nobody speaks. */ quiet: false }
export const hooks = { fact: (_id: string) => {}, bill: () => {}, reset: () => {} }

export function fact(id: string) {
  if (state.quiet || state.found.has(id) || !FACTS[id]) return
  state.found.add(id); hooks.fact(id)
}
/** A line that is said once, the first time its moment comes. */
export function once(id: string, o: Parameters<typeof sound.say>[1] = {}) {
  if (state.quiet || state.said.has(id)) return false
  state.said.add(id); sound.say(id, { ...o, lost: () => state.said.delete(id) }); return true
}
export function charge(label: string, price: number) {
  if (!price) return
  const b = state.bill.get(label) ?? { n: 0, price }
  b.n++; state.bill.set(label, b); state.total += price; state.broken++; hooks.bill(); hr(false)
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
  if (wantHR && !state.quiet && !sound.speaking && now > hrAt) { const l = wantHR; wantHR = ''; hrAt = now + 28; once(l, { wait: 0 }) }
}

// ——— Human Resources follow the bill, politely, one step behind
let wantHR = '', hrAt = 6
const LADDER: [number, string][] = [[40, 'hr1'], [420, 'hr3'], [1000, 'hr5'], [2600, 'hr2'], [10000, 'hr7']]
export function hr(fell: boolean, heavy = false) {
  if (state.megas >= 3 && !state.said.has('hr8')) { wantHR = 'hr8'; return }
  const l = [...LADDER].reverse().find(([p, id]) => state.total >= p && !state.said.has(id))
  if (l) { for (const [p, id] of LADDER) if (p < l[0] && l[0] >= 1000) state.said.add(id); wantHR = l[1] }
  else if (fell && !state.said.has('hr6')) wantHR = 'hr6'
  else if (heavy && !state.said.has('hr4')) wantHR = 'hr4'
}
export const some = pick
export const money = (n: number) => '$' + Math.round(n).toLocaleString('en-US')
