export const { sin, cos, PI, max, min, abs, exp, sqrt, floor, hypot, atan2, sign, round } = Math
export const clamp = (x: number, a = 0, b = 1) => max(a, min(b, x))
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t
export const ss = (a: number, b: number, x: number) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x) }
/** Towards b, the same at every frame rate. */
export const damp = (a: number, b: number, k: number, dt: number) => lerp(a, b, 1 - exp(-k * dt))
export const rand = (a = 1, b?: number) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a))
export const pick = <T,>(a: readonly T[]) => a[floor(Math.random() * a.length)]
export const mod = (a: number, n: number) => ((a % n) + n) % n
export const url = (f: string) => new URL(f, document.baseURI).href
/** Damped spring. */
export class Spring {
  v = 0
  constructor(public x = 0, public k = 160, public c = 14) {}
  to(t: number, dt: number) { const n = max(1, Math.ceil(dt / 0.012)), h = dt / n; for (let i = 0; i < n; i++) { this.v += ((t - this.x) * this.k - this.v * this.c) * h; this.x += this.v * h } return this.x }
  set(x: number) { this.x = x; this.v = 0 }
}
