// Voices (public/audio/v), effects (public/audio/s: cuts of CC0 recordings), music (public/audio/m). Nothing starts before a tap, and a
// context that iOS froze (a call, another app) is thrown away and rebuilt in the next tap.
import lens from './voices.json'
import tunes from './music.json'
import cuts from './sfx.json'
import { LINE, type Line } from './script'
import { abs, clamp, max, min, mod, pick, rand, url } from './util'
import { view } from './gfx'

/** A line's length, and when each of its words starts and ends. */
const V = lens as unknown as Record<string, { d: number; w?: [number, number][] }>
const S = cuts as unknown as Record<string, { n: number; loop?: [number, number]; gain?: number }>
const M = tunes as unknown as Record<string, { bpm: number; start: number; end: number; beat0: number }>
export type Say = { over?: boolean; wait?: number; done?: () => void; began?: () => void; key?: boolean }
type Voice = { src: AudioBufferSourceNode; gain: GainNode }
const files = (n: string) => { const c = S[n]; return !c ? [] : c.n > 1 ? Array.from({ length: c.n }, (_, i) => n + (i + 1)) : [n + '1'] }

class Sound {
  ctx: AudioContext | null = null; /** What he wants. What can be heard is `heard`: a phone is silent until the first tap. */ on = true; now = 0; private since = -1e9
  private out!: GainNode; private fx!: GainNode; private talk!: GainNode; private band!: GainNode; private dull!: BiquadFilterNode
  private data = new Map<string, Promise<ArrayBuffer>>(); private bufs = new Map<string, AudioBuffer>(); private made = new Map<string, Promise<AudioBuffer>>(); private desk: OfflineAudioContext | null = null; private whole = false; private barked = -9; private last = new Map<string, number>(); private stuck = 0; private lastT = -1; private shout: GainNode | null = null; private shouted = -9
  private line: { l: Line; until: number; from: number; at?: number; src?: AudioBufferSourceNode; done?: () => void; /** Held here, in seconds: the map or the résumé is open. */ held?: number } | null = null; private still = false
  private queue: { l: Line; until: number; done?: () => void; began?: () => void; key?: boolean }[] = []
  private loops = new Map<string, Voice>(); music: { name: string; v: Voice; at: number } | null = null; private wanted = ''
  /** The line that starts, and when each word of it is said. */
  onLine: (l: Line | null, words: [number, number][]) => void = () => {}
  onState: (heard: boolean) => void = () => {}
  constructor() {
    try { if (sessionStorage.getItem('run-mute')) this.on = false } catch { /* private window */ }
    addEventListener('visibilitychange', () => { if (document.hidden) void this.ctx?.suspend().catch(() => {}); else if (this.on) void this.ctx?.resume().catch(() => {}) })
  }
  /** Where the browser lets a page play without a tap, it starts by itself. Asked with a context of its own: one that had to wait is no good on an iPhone. */
  greet() { if (!this.on || this.ctx) return; try { const c = new AudioContext(); setTimeout(() => { const ok = c.state === 'running'; void c.close().catch(() => {}); if (ok && !this.ctx) this.unlock() }, 250) } catch { /* no sound here */ } }
  get heard() { return this.on && this.ctx?.state === 'running' }
  /** Call inside every tap or key press. */
  unlock() {
    if (!this.on) return
    const nav = navigator as Navigator & { audioSession?: { type: string } }
    try { if (nav.audioSession) nav.audioSession.type = 'playback' } catch { /* not there */ }
    if (this.ctx && (this.ctx.state === 'closed' || this.stuck > 2)) { void this.ctx.close().catch(() => {}); this.ctx = null; this.stuck = 0; this.loops.clear(); this.music = null }
    if (!this.ctx) {
      const c = (this.ctx = new AudioContext({ latencyHint: 'interactive' })), lim = c.createDynamicsCompressor(), trim = c.createGain()
      this.out = c.createGain(); lim.threshold.value = -9; lim.ratio.value = 6; lim.attack.value = 0.003; lim.release.value = 0.18; trim.gain.value = 0.64; this.out.connect(lim).connect(trim).connect(c.destination)
      this.fx = c.createGain(); this.fx.gain.value = 0.75; this.fx.connect(this.out); this.talk = c.createGain(); this.talk.gain.value = 1.1; this.talk.connect(this.out)
      this.band = c.createGain(); this.band.gain.value = 0.44; this.dull = c.createBiquadFilter(); this.dull.type = 'lowpass'; this.dull.frequency.value = 20000; this.band.connect(this.dull).connect(this.out)
      c.onstatechange = () => { if (c !== this.ctx) return; if (this.heard) { this.since = performance.now(); if (this.wanted && !this.music) void this.play(this.wanted) } this.onState(this.heard) }
      for (const s of ['jump', 'land', 'page', 'landpaper', 'slide', 'whoosh', 'bump', 'peel', 'slip', 'squawk', 'pile', 'boing', 'grab', 'swing', 'pop']) this.warm(s)
      for (const b of ['hup', 'ow', 'whee', 'aah', 'yes']) for (let i = 1; i < 6; i++) if (V[b + i]) void this.buf('v/' + b + i).catch(() => {})
    }
    if (this.ctx.state !== 'running') void this.ctx.resume().then(() => { this.onState(this.heard); if (this.wanted && !this.music) void this.play(this.wanted) }).catch(() => {})
    if (this.wanted && !this.music) void this.play(this.wanted)
  }
  /** The button. While nothing can be heard it turns the sound on, whatever the reason was. (The same tap may have started it a moment ago.) */
  toggle() {
    if (this.on && (!this.heard || performance.now() - this.since < 400)) { this.unlock(); return }
    this.on = !this.on
    try { this.on ? sessionStorage.removeItem('run-mute') : sessionStorage.setItem('run-mute', '1') } catch { /* private window */ }
    if (this.on) this.unlock(); else { const l = this.line; if (l?.at !== undefined && l.held === undefined) { l.from = this.now - this.clock(); l.at = undefined; if (l.src) { l.src.onended = null; try { l.src.stop() } catch { /* already over */ } } } /* the words go on without the voice */ void this.ctx?.suspend() }
    this.onState(this.heard)
  }
  private fetch(f: string, low = false) { let p = this.data.get(f); if (!p) { p = fetch(url('audio/' + f + '.mp3'), low ? { priority: 'low' } : {}).then((r) => { if (!r.ok) throw new Error(f); return r.arrayBuffer() }); p.catch(() => this.data.delete(f)); this.data.set(f, p) } return p }
  /** Unpacked once, on a desk of its own: that needs no tap, so the first sounds are ready before anybody touches the screen. */
  private buf(f: string) { let p = this.made.get(f); if (!p) { p = this.fetch(f).then((d) => (this.desk ??= new OfflineAudioContext(1, 1, 48000)).decodeAudioData(d.slice(0))).then((b) => { this.bufs.set(f, b); return b }); p.catch(() => this.made.delete(f)); this.made.set(f, p) } return p }
  /** Lines and noises that must be there at once. Settles when they are, or can't be. */
  async ahead(lines: string[], noises: string[] = []) { if (this.on) await Promise.allSettled([...lines.filter((i) => V[i]).map((i) => 'v/' + i), ...noises.flatMap(files).map((f) => 's/' + f)].map((f) => this.buf(f))) }
  /** Everything that is ever said or makes a noise (5 MB), a few files at a time behind everything else. Unpacking waits until it is needed: that takes milliseconds. */
  async rest() { if (!this.on || this.whole) return; this.whole = true; const l = [...LINE.keys()].filter((i) => V[i]), all = Object.keys(S).flatMap(files).flatMap((f, i) => (l[i] ? ['s/' + f, 'v/' + l[i]] : ['s/' + f])); await Promise.all([0, 1, 2, 3, 4, 5].map(async () => { for (let f = all.shift(); f; f = all.shift()) await this.fetch(f, true).catch(() => { this.whole = false }) })) }
  /** Until the tap that has just come can be heard: a phone needs a moment to start. */
  async ready() { for (let n = 0; n < 90 && this.on && this.ctx && !this.heard; n++) await new Promise((k) => setTimeout(k, 16)) }
  warm(...names: string[]) { if (this.ctx) for (const n of names) for (const f of files(n)) void this.buf('s/' + f).catch(() => {}) }
  warmLines(...ids: string[]) { if (this.on) for (const i of ids) if (V[i]) void this.fetch('v/' + i).catch(() => {}) }
  /** A noise at a place in the world. v = how loud, r = how fast (pitch). */
  hit(name: string, o: { v?: number; r?: number; x?: number } = {}, late = '') {
    const of = S[name] ? name : name.slice(0, -1) /* bell2: this very one */; if (!this.heard || !S[of]) return
    const c = this.ctx!, f = late || 's/' + (of === name ? pick(files(name)) : name), b = this.bufs.get(f); if (!b) { const was = performance.now(); if (!late) void this.buf(f).then(() => { if (performance.now() - was < 160) this.hit(name, o, f) }).catch(() => {}); return } // a moment late is better than silent
    const x = o.x ?? view.x, t = c.currentTime, d = abs(x - view.x) / (view.w / 2 + 0.01); if (d > 2.4 || t - (this.last.get(f) ?? -1) < 0.035) return
    this.last.set(f, t); const s = c.createBufferSource(), g = c.createGain(), p = c.createStereoPanner(); s.buffer = b; s.playbackRate.value = (o.r ?? 1) * rand(0.95, 1.05); g.gain.value = clamp((o.v ?? 1) * (S[of].gain ?? 1), 0, 1.8) * (d > 1 ? max(0, 1 - (d - 1) * 0.7) : 1); p.pan.value = clamp((x - view.x) / (view.w / 2 + 3), -0.75, 0.75)
    s.connect(g).connect(p).connect(this.fx); s.start(); s.onended = () => { s.disconnect(); g.disconnect(); p.disconnect() }
  }
  /** A little shout, over everything, without a caption. */
  bark(name: string, v = 0.9, r = 1) { const pain = name === 'ow' || name === 'aah'; if (!this.heard || (this.line && (!pain || this.line.l.who === 'david')) || this.now - this.barked < 0.9) return 0; const n = [1, 2, 3, 4, 5].filter((i) => V[name + i]); if (!n.length) return 0; const id = name + pick(n), b = this.bufs.get('v/' + id), t = this.now; if (t - (this.last.get('b/' + name) ?? -9) < (name === 'ow' ? 3.2 : 1.5)) return 0; if (!b) { void this.buf('v/' + id).catch(() => {}); return 0 } const c = this.ctx!, s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = r * rand(0.97, 1.04); this.last.set('b/' + name, t); this.barked = t; g.gain.value = this.line ? v * 0.3 : v; s.connect(g).connect(this.talk); s.start(); this.shout = g; this.shouted = t + b.duration; return b.duration } // words first
  async loop(name: string, v: number, r = 1) {
    if (!this.heard || !S[name]) return
    const l = this.loops.get(name), g = v * (S[name].gain ?? 1); if (l) { l.gain.gain.setTargetAtTime(g, this.ctx!.currentTime, 0.08); l.src.playbackRate.setTargetAtTime(r, this.ctx!.currentTime, 0.08); return }
    if (v <= 0.01) return
    const c = this.ctx!, b = await this.buf('s/' + files(name)[0]).catch(() => null); if (!b || this.loops.has(name) || c !== this.ctx) return
    const src = c.createBufferSource(), gain = c.createGain(), q = S[name].loop; src.buffer = b; src.loop = true; if (q) { src.loopStart = q[0]; src.loopEnd = q[1] } gain.gain.value = 0; gain.gain.setTargetAtTime(g, c.currentTime, 0.1); src.connect(gain).connect(this.fx); src.start(0, q?.[0] ?? 0); this.loops.set(name, { src, gain })
  }
  stop(name?: string) { for (const n of name ? [name] : [...this.loops.keys()]) { const l = this.loops.get(n); if (!l || !this.ctx) continue; this.loops.delete(n); l.gain.gain.setTargetAtTime(0, this.ctx.currentTime, 0.08); l.src.stop(this.ctx.currentTime + 0.5) } }
  // ——— music: every world has its own band, all at the same speed, so they change places on a bar
  fetchMusic(name: string) { if (this.on) void this.fetch('m/' + name).catch(() => {}) }
  prepare(name: string) { if (this.ctx && this.on) void this.buf('m/' + name).catch(() => {}) }
  async play(name: string) {
    this.wanted = name; if (!this.heard || this.music?.name === name) return
    const c = this.ctx!; if (!name) { this.fade(this.music); this.music = null; return }
    try {
      const b = await this.buf('m/' + name); if (this.wanted !== name || c !== this.ctx || this.music?.name === name) return
      const m = M[name], src = c.createBufferSource(), gain = c.createGain(), old = this.music; src.buffer = b; src.loop = true; if (m) { src.loopStart = m.start; src.loopEnd = m.end }
      let at = c.currentTime + 0.08, from = m?.start ?? 0
      if (old && m && M[old.name] && M[old.name].bpm === m.bpm) { const q = M[old.name], bar = 240 / m.bpm, len = q.end - q.start, pos = mod(at - old.at, len) + q.start - q.beat0; at += bar - mod(pos, bar); from = max(m.start, m.beat0) }
      gain.gain.setValueAtTime(0.0001, c.currentTime); gain.gain.setValueAtTime(0.0001, at - 0.02); gain.gain.linearRampToValueAtTime(name === 'title' ? 1.8 : 1 /* nothing else sounds there */, at + (old ? 0.12 : 0.02)); src.connect(gain).connect(this.band); src.start(at, from); this.fade(old, at); this.music = { name, v: { src, gain }, at: at - (from - (m?.start ?? 0)) }
    } catch { /* offline: no music */ }
  }
  private fade(m: { v: Voice } | null, at = this.ctx?.currentTime ?? 0) { if (!m || !this.ctx) return; const g = m.v.gain.gain; g.cancelScheduledValues(at); g.setTargetAtTime(0, at, 0.12); m.v.src.stop(at + 1.2) }
  /** The same music through a wall, or under water. */
  muffle(on: boolean) { if (this.ctx) this.dull.frequency.setTargetAtTime(on ? 380 : 20000, this.ctx.currentTime, 0.06) }
  /** Seconds into a beat (0 … 1), for what jumps to the music. */
  beat() { const m = this.music, q = m && M[m.name]; if (!m || !q || !this.ctx) return (this.now * 150) / 60; return (mod(this.ctx.currentTime - m.at, q.end - q.start) + q.start - q.beat0) * (q.bpm / 60) }
  // ——— speech: one voice at a time; what happens now wins over what waits
  get speaking() { return this.line?.l ?? null }
  get busy() { return !!this.line || !!this.queue.length }
  /** Whoever has begun a sentence ends it. over: it is said as soon as he is done. wait: how long it may wait for its turn. key: what the page is about; chatter doesn't push it out. */
  say(id: string, o: Say = {}) {
    const l = LINE.get(id); if (!l) return
    const left = this.line ? this.line.until - this.now : 0
    if (this.line) {
      const q = this.queue, n = { l, until: this.now + (o.over ? left + 2.5 : o.wait ?? 2.2), done: o.done, began: o.began, key: o.key || o.over }; this.warmLines(id); if (q.some((x) => x.l === l)) return
      if (n.key) { q.splice(q.filter((x) => x.key).length, 9, n); if (q.length > 3) q.shift() } else if (!q.some((x) => x.key)) q.splice(0, 9, n)
      return
    }
    o.began?.(); this.speak(l, o.done)
  }
  hush() { this.queue = []; if (this.line) { const d = this.line; this.line = null; try { d.src?.stop() } catch { /* already over */ } this.onLine(null, []); this.duck(false) } }
  private duck(on: boolean) { if (!this.ctx) return; const t = this.ctx.currentTime, k = on ? 0.08 : 0.35; this.band.gain.setTargetAtTime(on ? 0.21 : 0.44, t, k); this.fx.gain.setTargetAtTime(on ? 0.46 : 0.75, t, k); if (on) this.shout?.gain.setTargetAtTime(0, t, 0.05) }
  private speak(l: Line, done?: () => void) {
    const old = this.line; if (old) { if (old.src) old.src.onended = null; try { old.src?.stop() } catch { /* already over */ } }
    const v = V[l.id], len = v?.d ?? 0.6 + l.text.length * 0.06, n = l.text.split(' '), words = v?.w ?? n.map((_, i): [number, number] => [(i / n.length) * len, ((i + 1) / n.length) * len])
    const me = (this.line = { l, until: this.now + len + 0.2, from: this.now, done } as NonNullable<typeof this.line>)
    if (!this.heard) { this.onLine(l, words); return }
    const c = this.ctx!; this.onLine(null, []); me.until += 1.5      // the words wait for the voice
    void this.buf('v/' + l.id).then((b) => { if (this.line !== me || c !== this.ctx) return; const s = c.createBufferSource(); s.buffer = b; s.connect(this.talk); const gap = this.now < this.shouted ? 0.16 : 0 /* a shout fades first, or it covers the first word */; this.duck(true); s.start(c.currentTime + gap); me.src = s; me.at = c.currentTime + gap + (c.outputLatency || 0); me.until = this.now + gap + b.duration + 0.15; this.onLine(l, words); if (this.still) { this.still = false; this.pause(true) } }).catch(() => { if (this.line === me) { me.until = this.now + len; me.from = this.now; this.onLine(l, words) } })
  }
  /** The game stands still: so does whoever is talking. Afterwards the sentence goes on where it was. */
  pause(on: boolean) {
    if (on === this.still) return; this.still = on; const l = this.line, c = this.ctx; if (!l || !c) return
    if (on) { if (l.at === undefined) return; l.held = this.clock(); if (l.src) { l.src.onended = null; try { l.src.stop() } catch { /* already over */ } } }
    else if (l.held !== undefined) { const at = max(0, l.held); void this.buf('v/' + l.l.id).then((b) => { if (this.line !== l || c !== this.ctx || this.still) return; const s = c.createBufferSource(); s.buffer = b; s.connect(this.talk); s.start(0, min(at, b.duration)); l.src = s; l.at = c.currentTime + (c.outputLatency || 0) - at; l.held = undefined }).catch(() => { l.held = undefined }) }
  }
  length(id: string) { return V[id]?.d ?? 2 }
  /** Seconds into the line that is being said. */
  clock() { const l = this.line; return !l ? 0 : l.held !== undefined ? l.held : l.at !== undefined && this.ctx ? this.ctx.currentTime - l.at : this.now - l.from }
  tick(dt: number) {
    this.now += dt
    if (this.line && this.now > this.line.until) { const d = this.line.done; this.line = null; this.onLine(null, []); this.duck(false); d?.() }
    while (!this.line && this.queue.length) { const n = this.queue.shift()!; if (this.now <= n.until) { n.began?.(); this.speak(n.l, n.done) } }
    // a context that says it runs while its clock stands still is dead
    if (this.ctx && this.on && !document.hidden) { if (this.ctx.currentTime === this.lastT) this.stuck += dt; else this.stuck = 0; this.lastT = this.ctx.currentTime }
  }
}
export const sound = new Sound()
