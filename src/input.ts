// Three things to do: jump, slide, banana. Keys, big buttons, or a tap anywhere on the picture (= jump).
type Verb = 'jump' | 'slide' | 'banana'
const KEYS: Record<string, Verb> = { Space: 'jump', ArrowUp: 'jump', KeyW: 'jump', ArrowDown: 'slide', KeyS: 'slide', ShiftLeft: 'slide', KeyX: 'banana', KeyB: 'banana', Enter: 'banana' }
export const input = {
  jump: false, slide: false, lean: 0, touch: matchMedia('(pointer: coarse)').matches,
  /** Presses that nobody has used yet: the time they were made. */
  pressed: { jump: -9, slide: -9, banana: -9 } as Record<Verb, number>, now: 0, on: false,
  any: null as null | (() => void),
  /** Was it pressed in the last s seconds? Uses it up. */
  take(v: Verb, s = 0.14) { if (this.now - this.pressed[v] <= s) { this.pressed[v] = -9; return true } return false },
}
let left = false, right = false
function down(v: Verb) { input.any?.(); if (!input.on) return; input.pressed[v] = input.now; if (v !== 'banana') input[v] = true; document.querySelector(`[data-do=${v}]`)?.classList.add('on') }
function up(v: Verb) { if (v !== 'banana') input[v] = false; document.querySelector(`[data-do=${v}]`)?.classList.remove('on') }
const typing = (e: Event) => !!(e.target as HTMLElement).closest?.('dialog, #cv')
/** Whoever went to a button or a link with the keyboard wants to press that one. A click leaves nothing behind that takes the keys away from the game. */
const chosen = (e: KeyboardEvent) => { const b = (e.target as HTMLElement).closest?.('button, a'); return !!b && (e.code === 'Enter' || (e.code === 'Space' && b.tagName === 'BUTTON')) && (!input.on || b.matches(':focus-visible')) }
addEventListener('click', (e) => (e.target as HTMLElement).closest?.<HTMLElement>('#hud button, #fact a, #go')?.blur())
addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey || typing(e)) return
  if (chosen(e)) return
  if (e.code === 'ArrowLeft') left = true; if (e.code === 'ArrowRight') right = true; input.lean = +right - +left
  const v = KEYS[e.code]; if (!v || e.repeat) { if (v) e.preventDefault(); return } if (input.on || v !== 'banana') e.preventDefault(); if (input.on) (e.target as HTMLElement).closest?.<HTMLElement>('button, a')?.blur(); down(v)
})
addEventListener('keyup', (e) => { if (e.code === 'ArrowLeft') left = false; if (e.code === 'ArrowRight') right = false; input.lean = +right - +left; const v = KEYS[e.code]; if (v) up(v) })
export function letGo() { input.jump = input.slide = left = right = false; input.lean = 0; document.querySelectorAll('[data-do].on').forEach((b) => b.classList.remove('on')) }
addEventListener('blur', letGo); addEventListener('visibilitychange', () => document.hidden && letGo())
export function wire(stage: HTMLElement) {
  for (const b of document.querySelectorAll<HTMLElement>('[data-do]')) {
    const v = b.dataset.do as Verb; b.addEventListener('pointerdown', (e) => { e.preventDefault(); b.setPointerCapture(e.pointerId); down(v) })
    for (const k of ['pointerup', 'pointercancel', 'lostpointercapture'] as const) b.addEventListener(k, () => up(v)); b.addEventListener('contextmenu', (e) => e.preventDefault())
  }
  // a thumb on the picture: the left third slides, the rest jumps
  const who = new Map<number, Verb>()
  stage.addEventListener('pointerdown', (e) => { if (!input.on) return; e.preventDefault(); const v: Verb = e.pointerType !== 'mouse' && e.clientX < innerWidth * 0.33 ? 'slide' : 'jump'; who.set(e.pointerId, v); down(v) })
  for (const k of ['pointerup', 'pointercancel'] as const) addEventListener(k, (e) => { const v = who.get(e.pointerId); if (v) { who.delete(e.pointerId); up(v) } })
  document.addEventListener('gesturestart', (e) => e.preventDefault()); document.addEventListener('dblclick', (e) => e.preventDefault())
}
