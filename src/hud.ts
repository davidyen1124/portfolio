// What lies over the picture: the name, the paper, one fact at a time, the kid's words, the résumé. Nothing of it may cover the duck.
import { FACTS } from './facts'
import { PROJECTS } from './cv.mjs'
import { hooks, state } from './game'
import { sound } from './sound'
import { wants } from './input'
import { $ } from './util'

const total = Object.keys(FACTS).length
const count = $('#count'), label = $('#fact'), cap = $('#caption'), title = $('#title'), snd = $('#sound'), cv = $('#cv')
const visit = $<HTMLAnchorElement>('#visit')
export const ui = { home: () => {}, tidy: () => {} }

// ——— facts
let out = 0
const line: string[] = []
function nextFact() {
  const id = line.shift()
  if (!id) return
  const [a, b] = FACTS[id]
  label.innerHTML = ''; const h = document.createElement('b'), p = document.createElement('span'); h.textContent = a; p.textContent = b; label.append(h, p)
  label.classList.remove('in'); void label.offsetWidth; label.classList.add('in')
  clearTimeout(out); out = window.setTimeout(() => { label.classList.remove('in'); if (line.length) setTimeout(nextFact, 260) }, line.length ? Math.max(1000, 2000 - line.length * 350) : 3600)
}
export function found(id: string) {
  count.textContent = `${state.found.size}/${total}`; $('#paper').classList.remove('tick'); void $('#paper').offsetWidth; $('#paper').classList.add('tick')
  for (const e of document.querySelectorAll(`#cv [data-fact="${id}"]`)) e.classList.add('seen')
  line.push(id); sound.hit('ding', undefined, 0.35, 1.5)
  if (!label.classList.contains('in')) nextFact()
}
hooks.fact = found
/** The company and the years, for as long as it takes to read them. */
let off = 0
export function headline(a: string, b: string) {
  title.innerHTML = ''; const h = document.createElement('b'), p = document.createElement('span'); h.textContent = a; p.textContent = b; title.append(h, p)
  title.classList.remove('in'); void title.offsetWidth; title.classList.add('in'); clearTimeout(off); off = window.setTimeout(() => title.classList.remove('in'), 2600)
}
/** The way to the real thing, while the duck stands by its exhibit. */
let shownAt = ''
const MAIL = 'mailto:davidyen1124@gmail.com?subject=Hello%20from%20your%20duck'
export function offer(id: string) {
  if (id === shownAt) return
  shownAt = id; const p = PROJECTS.find((q) => q.fact === id), mail = id === 'mail', on = !!p || mail
  visit.classList.toggle('in', on); visit.inert = !on
  if (!on) return
  visit.href = p ? p.live : MAIL; visit.target = p ? '_blank' : ''; $('b', visit).textContent = p ? p.name.replace(/\.$/, '') : 'Email David'; $('span', visit).firstChild!.textContent = p ? 'Open it ' : 'Write to him '
}

// ——— the kid's words: a few at a time, big, on the front edge of the shelf, the one being said lit up
interface Bit { el: HTMLElement; t0: number; t1: number; words: { el: HTMLElement; t: number }[] }
let bits: Bit[] = [], at = -1, word = -1
/** Never more than fits on one line, and never across a full stop. */
function cut(text: string) {
  const out: string[][] = []; let g: string[] = [], n = 0
  const room = cap.clientWidth / (parseFloat(getComputedStyle(cap).fontSize) * 0.6)
  for (const w of text.split(' ')) {
    if (g.length && (g.length === 4 || n + w.length + 1 > Math.min(20, room))) { out.push(g); g = []; n = 0 }
    g.push(w); n += w.length + 1
    if (/[.!?…]["”]?$/.test(w)) { out.push(g); g = []; n = 0 }
  }
  if (g.length) out.push(g)
  return out
}
sound.onLine = (l, times) => {
  cap.innerHTML = ''; bits = []; at = word = -1
  if (!l) return
  let i = 0
  for (const g of cut(l.text)) {
    const p = document.createElement('p'), b: Bit = { el: p, t0: times[i]?.[0] ?? 0, t1: 0, words: [] }
    for (const w of g) { const s = document.createElement('span'); s.textContent = w; p.append(s, ' '); b.words.push({ el: s, t: times[i]?.[0] ?? 0 }); b.t1 = times[i]?.[1] ?? 0; i++ }
    bits.push(b); cap.append(p)
  }
}
export function hudTick() {
  if (!bits.length) return
  const t = sound.clock(); let n = -1
  for (let i = 0; i < bits.length; i++) if (t >= bits[i].t0 - 0.06) n = i
  if (n < 0) n = 0
  if (n !== at) { bits[at]?.el.classList.remove('in'); bits[n].el.classList.add('in'); at = n; word = -1 }
  const W = bits[n].words; let k = -1
  for (let i = 0; i < W.length; i++) if (t >= W[i].t - 0.04) k = i
  if (k !== word) { word = k; W.forEach((w, i) => w.el.classList.toggle('now', i === k)) }
}
sound.onState = (on) => { snd.classList.toggle('off', !on); snd.setAttribute('aria-pressed', String(on)); snd.setAttribute('aria-label', on ? 'Sound is on' : 'Sound is off') }
snd.classList.add('off')
snd.addEventListener('click', () => { if (sound.on && !sound.heard) sound.unlock(); else sound.toggle() })
$('#home').addEventListener('click', () => { sound.unlock(); ui.home() })

// ——— the résumé
const body = document.body
export const reading = () => body.classList.contains('reading')
export function read(on: boolean) {
  if (reading() === on) return
  body.classList.toggle('reading', on); cv.inert = !on
  if (on) { cv.scrollTop = 0; $('.x', cv).focus({ preventScroll: true }); sound.hit('paper') } else $('#paper').focus({ preventScroll: true })
}
cv.inert = true
$('#paper').addEventListener('click', () => { sound.unlock(); read(true) })
$('.x', cv).addEventListener('click', () => read(false))
cv.addEventListener('click', (e) => { if (e.target === cv) read(false) })
$('#tidy').addEventListener('click', () => { read(false); ui.tidy() })
addEventListener('keydown', (e) => { if (e.key === 'Escape') read(false) })
wants.blocked = reading
