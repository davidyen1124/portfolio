// Voices (public/audio/v), noises (public/audio/s: cuts of CC0 recordings), music (public/audio/m). Nothing starts before a tap, and a
// context that iOS froze (a call, another app) is thrown away and rebuilt in the next tap.
import lens from './voices.json'
import rounds from './music.json'
import { LINE, type Line } from './script'
import { clamp, pick, rnd, url } from './util'
import { view } from './gfx'
import type { Sound as Kind } from './phys'

const V = lens as Record<string, number>
/** Which cuts a noise can be. Tools/audio/sfx.py makes them. */
const SETS: Record<string, string[]> = {
  quack: ['quack1', 'quack2', 'quack3'], mega: ['mega'], wood: ['wood1', 'wood2', 'wood3'], metal: ['metal1', 'metal2', 'metal3'], plastic: ['plastic1', 'plastic2'], glass: ['glass1', 'glass2'],
  paper: ['paper1', 'paper2'], cardboard: ['cardboard1', 'cardboard2'], soft: ['soft1', 'soft2'], ceramic: ['ceramic1', 'ceramic2'], cookie: ['cookie1', 'cookie2'], tiny: ['tiny1', 'tiny2', 'tiny3'], heavy: ['heavy1', 'heavy2'],
  key: ['key1', 'key2', 'key3', 'key4'], step: ['step1', 'step2'],
}
type Voice = { src: AudioBufferSourceNode; gain: GainNode }

class Sound {
  ctx: AudioContext | null = null
  on = true
  private out!: GainNode; private fx!: GainNode; private talk!: GainNode; private tunes!: GainNode; private meter!: AnalyserNode
  private data = new Map<string, Promise<ArrayBuffer>>()
  private bufs = new Map<string, AudioBuffer>()
  private last = new Map<string, number>()
  private stuck = 0; private lastT = -1
  private line: { l: Line; until: number; src?: AudioBufferSourceNode; done?: () => void } | null = null
  private next: { l: Line; until: number; done?: () => void; lost?: () => void } | null = null
  private loops = new Map<string, Voice>()
  music: { name: string; v: Voice } | null = null
  private wanted = ''
  rate = 1
  now = 0
  onLine: (l: Line | null) => void = () => {}
  onState: (heard: boolean) => void = () => {}

  constructor() {
    try { if (sessionStorage.getItem('shelf-mute')) this.on = false } catch { /* private window */ }
    addEventListener('visibilitychange', () => { if (document.hidden) void this.ctx?.suspend().catch(() => {}); else if (this.on) void this.ctx?.resume().catch(() => {}) })
  }
  get heard() { return this.on && this.ctx?.state === 'running' }

  /** Call inside every tap or key press. */
  unlock() {
    if (!this.on) return
    const nav = navigator as Navigator & { audioSession?: { type: string } }
    try { if (nav.audioSession) nav.audioSession.type = 'playback' } catch { /* not there */ }
    if (this.ctx && (this.ctx.state === 'closed' || this.stuck > 2)) { void this.ctx.close().catch(() => {}); this.ctx = null; this.stuck = 0; this.loops.clear(); this.music = null }
    if (!this.ctx) {
      const c = (this.ctx = new AudioContext({ latencyHint: 'interactive' }))
      this.out = c.createGain()
      const lim = c.createDynamicsCompressor(); lim.threshold.value = -9; lim.ratio.value = 6; lim.attack.value = 0.003; lim.release.value = 0.18
      const trim = c.createGain(); trim.gain.value = 0.72
      this.out.connect(lim).connect(trim).connect(c.destination)
      this.fx = c.createGain(); this.fx.gain.value = 0.8; this.fx.connect(this.out)
      this.talk = c.createGain(); this.talk.gain.value = 1.05; this.meter = c.createAnalyser(); this.meter.fftSize = 512; this.talk.connect(this.meter); this.talk.connect(this.out)
      this.tunes = c.createGain(); this.tunes.gain.value = 0.34; this.tunes.connect(this.out)
      c.onstatechange = () => this.onState(this.heard)
      // buffers belong to no context, so a rebuilt one keeps them
      for (const s of Object.keys(SETS)) this.warm(s)
    }
    if (this.ctx.state !== 'running') void this.ctx.resume().then(() => { this.onState(this.heard); if (this.wanted && !this.music) void this.play(this.wanted) }).catch(() => {})
    if (this.wanted && !this.music) void this.play(this.wanted)
  }
  toggle() {
    this.on = !this.on
    try { this.on ? sessionStorage.removeItem('shelf-mute') : sessionStorage.setItem('shelf-mute', '1') } catch { /* private window */ }
    if (this.on) this.unlock(); else void this.ctx?.suspend()
    this.onState(this.heard)
  }
  private fetch(f: string) {
    let p = this.data.get(f)
    if (!p) { p = fetch(url('audio/' + f + '.mp3')).then((r) => { if (!r.ok) throw new Error(f); return r.arrayBuffer() }); p.catch(() => this.data.delete(f)); this.data.set(f, p) }
    return p
  }
  private async buf(f: string) {
    const b = this.bufs.get(f)
    if (b) return b
    const c = this.ctx!, d = await c.decodeAudioData((await this.fetch(f)).slice(0))
    this.bufs.set(f, d)
    return d
  }
  warm(name: string) { for (const f of SETS[name] ?? [name]) if (this.ctx) void this.buf('s/' + f).catch(() => {}) }
  warmLines(ids: string[]) { if (this.on) for (const i of ids) if (V[i]) void this.fetch('v/' + i).catch(() => {}) }

  /** A noise at a place on the shelf. */
  hit(name: string, x = view.x, vol = 1, rate = 1, vary = 0.08) {
    if (!this.heard) return
    const c = this.ctx!, f = 's/' + pick(SETS[name] ?? [name]), b = this.bufs.get(f)
    if (!b) { void this.buf(f).catch(() => {}); return }
    const t = c.currentTime, d = Math.abs(x - view.x) / (view.vw / 2 + 0.01)
    if (d > 2.2 || t - (this.last.get(f) ?? -1) < 0.035) return
    this.last.set(f, t)
    const s = c.createBufferSource(); s.buffer = b; s.playbackRate.value = rate * (1 + rnd(-vary, vary))
    const g = c.createGain(); g.gain.value = clamp(vol, 0, 1.6) * (d > 1 ? Math.max(0, 1 - (d - 1) * 0.8) : 1)
    const p = c.createStereoPanner(); p.pan.value = clamp((x - view.x) / (view.vw / 2 + 4), -0.8, 0.8)
    s.connect(g).connect(p).connect(this.fx); s.start()
    s.onended = () => { s.disconnect(); g.disconnect(); p.disconnect() }
    return s
  }
  /** A pitched pluck or bell from one recording. */
  note(name: string, semitones: number, x: number, vol = 1) { return this.hit(name, x, vol, Math.pow(2, semitones / 12), 0) }
  async loop(name: string, vol: number, rate = 1) {
    if (!this.heard) return
    const l = this.loops.get(name)
    if (l) { l.gain.gain.setTargetAtTime(vol, this.ctx!.currentTime, 0.08); l.src.playbackRate.setTargetAtTime(rate, this.ctx!.currentTime, 0.08); return }
    if (vol <= 0.01) return
    const c = this.ctx!, b = await this.buf('s/' + name)
    if (this.loops.has(name) || c !== this.ctx) return
    const src = c.createBufferSource(), gain = c.createGain(); src.buffer = b; src.loop = true; gain.gain.value = vol; src.connect(gain).connect(this.fx); src.start(); this.loops.set(name, { src, gain })
  }
  stop(name: string) { const l = this.loops.get(name); if (!l || !this.ctx) return; this.loops.delete(name); l.gain.gain.setTargetAtTime(0, this.ctx.currentTime, 0.06); l.src.stop(this.ctx.currentTime + 0.4) }

  // ——— music
  async play(name: string) {
    this.wanted = name
    if (!this.heard || this.music?.name === name) return
    const c = this.ctx!, old = this.music
    if (!name) { this.fade(old); this.music = null; return }
    try {
      const b = await this.buf('m/' + name)
      if (this.wanted !== name || c !== this.ctx || this.music?.name === name) return
      const src = c.createBufferSource(), gain = c.createGain()
      const len = (rounds as Record<string, number>)[name], from = len ? 0.1 : 0
      src.buffer = b; src.loop = true; src.playbackRate.value = this.rate; if (len) { src.loopStart = from; src.loopEnd = from + len }
      gain.gain.value = 0; gain.gain.setTargetAtTime(1, c.currentTime + 0.25, 0.5)
      src.connect(gain).connect(this.tunes); src.start(c.currentTime + 0.1, from)
      this.fade(this.music); this.music = { name, v: { src, gain } }
    } catch { /* offline: no music */ }
  }
  private fade(m: { v: Voice } | null) { if (!m || !this.ctx) return; m.v.gain.gain.cancelScheduledValues(this.ctx.currentTime); m.v.gain.gain.setTargetAtTime(0, this.ctx.currentTime, 0.35); m.v.src.stop(this.ctx.currentTime + 2) }
  /** The record is a real turntable: whoever stands on it bends the tune. */
  speed(r: number) { this.rate = r; if (this.music && this.ctx) this.music.v.src.playbackRate.setTargetAtTime(Math.max(0.05, r), this.ctx.currentTime, 0.06) }

  // ——— speech: one voice at a time, the newest thing that happened wins over the waiting one
  /** The duck has left what this line is about. */
  stale: (l: Line) => boolean = () => false
  get speaking() { return this.line?.l ?? null }
  /** urgent: cut the current line off. wait: how long it may wait for its turn before it is stale. */
  say(id: string, o: { urgent?: boolean; wait?: number; done?: () => void; /** It never got its turn. */ lost?: () => void } = {}) {
    const l = LINE.get(id)
    if (!l) return
    this.warmLines([id])
    if (this.line && !o.urgent && !this.stale(this.line.l)) { this.next?.lost?.(); this.next = { l, until: this.now + (o.wait ?? 3), done: o.done, lost: o.lost }; return }
    this.speak(l, o.done)
  }
  get busy() { return (!!this.line && !this.stale(this.line.l)) || !!this.next }
  hush() { this.next?.lost?.(); this.next = null; if (this.line) { const d = this.line; this.line = null; try { d.src?.stop() } catch { /* already over */ } this.onLine(null) } }
  private speak(l: Line, done?: () => void) {
    const old = this.line
    if (old) { old.src && (old.src.onended = null); try { old.src?.stop() } catch { /* already over */ } }
    const len = V[l.id] ?? 1 + l.text.length * 0.06, me = (this.line = { l, until: this.now + len + 0.25, done } as NonNullable<typeof this.line>)
    this.onLine(l)
    if (!this.heard) return
    const c = this.ctx!
    void this.buf('v/' + l.id).then((b) => {
      if (this.line !== me || c !== this.ctx) return
      const s = c.createBufferSource(); s.buffer = b; s.connect(this.talk); s.start(); me.src = s; me.until = this.now + b.duration + 0.25
      this.tunes.gain.setTargetAtTime(0.17, c.currentTime, 0.12)
    }).catch(() => {})
  }
  /** How open the mouth is, 0–1. */
  private wave = new Uint8Array(512)
  level() {
    if (!this.line) return 0
    if (!this.heard) return Math.abs(Math.sin(this.now * 17)) * 0.5
    this.meter.getByteTimeDomainData(this.wave)
    let m = 0
    for (let i = 0; i < 512; i += 4) m = Math.max(m, Math.abs(this.wave[i] - 128))
    return clamp(m / 60)
  }
  tick(dt: number) {
    this.now += dt
    if (this.line && this.now > this.line.until) { const d = this.line.done; this.line = null; this.onLine(null); this.ctx && this.tunes?.gain.setTargetAtTime(0.34, this.ctx.currentTime, 0.4); d?.() }
    if (!this.line && this.next) { const n = this.next; this.next = null; if (this.now <= n.until) this.speak(n.l, n.done); else n.lost?.() }
    // a context that says it runs while its clock stands still is dead
    if (this.ctx && this.on && !document.hidden) { if (this.ctx.currentTime === this.lastT) this.stuck += dt; else this.stuck = 0; this.lastT = this.ctx.currentTime }
  }
}
export const sound = new Sound()
export const noise = (k: Kind, x: number, v: number) => { if (k !== 'none') sound.hit(k, x, clamp((v - 1.5) / 11, 0.06, 1), rnd(0.92, 1.08)) }
