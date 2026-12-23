export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t
/** Frame-rate independent approach: how far to go this frame when `rate` is the pull per second. */
export const ease = (rate: number, dt: number) => 1 - Math.exp(-rate * dt)
export const smooth = (x: number, a = 0, b = 1) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t) }
export const rnd = (a: number, b: number) => a + Math.random() * (b - a)
export const pick = <T>(a: readonly T[]) => a[(Math.random() * a.length) | 0]
export const url = (p: string) => new URL(p, document.baseURI).href
export const TAU = Math.PI * 2
export const rad = (d: number) => (d * Math.PI) / 180
export const $ = <T extends Element = HTMLElement>(s: string, root: ParentNode = document) => root.querySelector(s) as T
export const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
export const coarse = matchMedia('(pointer: coarse)').matches
