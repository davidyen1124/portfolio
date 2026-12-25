// Everything flat: captions word by word, the fact card, the counters, the pads, the map, the sheet of paper that wipes the screen.
import { FACTS, GOLD, LINKS } from './facts'
import type { Line } from './script'
import { sound } from './sound'
import { input } from './input'
import { clamp, floor } from './util'

const $ = <T extends HTMLElement>(q: string) => document.querySelector<T>(q)!
const cap = $('#cap'), fact = $('#fact'), wipeEl = $('#wipe'), addr = $('#address')
let place = ''
const TEAM: Record<string, string> = { david: 'd', janet: 'j' }
let words: [number, number][] = [], spans: HTMLElement[] = [], groups: [number, number][] = [], shown = -1, cur = -1
/** Groups of three to five words, never across the end of a sentence. */
function split(t: string[]) { const g: [number, number][] = []; let a = 0, len = 0; const most = innerWidth < 560 ? 17 : 25; t.forEach((w, i) => { len += w.length + 1; const next = t[i + 1]; if (!next || len + next.length > most || /[.!?]["”]?$/.test(w) && len > 7) { g.push([a, i + 1]); a = i + 1; len = 0 } }); return g }
sound.onLine = (l: Line | null, w) => {
  if (!l) { cap.classList.remove('on'); spans = []; shown = cur = -1; return }
  const t = l.text.split(' '); words = w; groups = split(t); spans = t.map((x) => { const s = document.createElement('span'); s.textContent = x; return s }); shown = cur = -1; cap.dataset.who = TEAM[l.who] ?? (l.who.startsWith('crowd') ? 'j' : 'l')
}
/** Always one line: two would lie over his legs. */
function fit() { cap.style.fontSize = ''; const room = cap.clientWidth, need = cap.scrollWidth; if (need > room) cap.style.fontSize = (parseFloat(getComputedStyle(cap).fontSize) * room) / need + 'px' }
addEventListener('resize', () => { if (spans.length) fit() })
export const hud = {
  tick() {
    if (!spans.length) return
    const t = sound.clock(); let i = -1; for (let k = 0; k < words.length; k++) if (t >= words[k][0] - 0.04) i = k
    if (i === cur || i < 0) return
    cur = i; const g = groups.findIndex(([a, b]) => i >= a && i < b); if (g !== shown && g >= 0) { shown = g; cap.replaceChildren(...spans.slice(...groups[g]).flatMap((s, k) => (k ? [' ', s] : [s]))); fit(); cap.classList.remove('on'); void cap.offsetWidth; cap.classList.add('on') }
    spans.forEach((s, k) => s.classList.toggle('now', k === i))
  },
  fact(id: string, his: boolean) {
    const f = FACTS[id]; if (!f) return
    fact.innerHTML = ''; const b = document.createElement('b'), s = document.createElement('span'); b.textContent = f[0]; s.textContent = f[1]; fact.append(b, s); if (LINKS.has(id)) { const n = f[1].indexOf('. ') + 1; if (n) { const e = document.createElement('em'); e.textContent = f[1].slice(n); s.replaceChildren(f[1].slice(0, n), e) } } /* on a low screen the first sentence has to do: the picture is right behind */ if (!his) { const i = document.createElement('i'); i.textContent = 'Janet has this page now'; fact.append(i) }
    const to = LINKS.get(id); if (to) { const a = document.createElement('a'); a.href = to; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Open it'; fact.append(a) }
    fact.className = GOLD.has(id) ? 'gold' : to ? 'link' : ''; low = ((fact.offsetTop + fact.offsetHeight) * (innerWidth >= 1600 && innerHeight >= 860 ? 1.25 : 1)) / innerHeight; fact.classList.add('on'); clearTimeout(timer); timer = setTimeout(() => fact.classList.remove('on'), 4200)
  },
  noFact() { clearTimeout(timer); fact.classList.remove('on') },
  /** How much of the picture's height the fact card covers, from the top: 0 when there is none. */
  lid() { return fact.classList.contains('on') ? low : 0 },
  pages(n: number, of: number) { put('#n-pages', `${n}/${of}`) },
  birds(n: number) { put('#n-birds', n.toLocaleString('en-US')) },
  bananas(n: number) { const b = $('[data-do=banana]'); b.classList.toggle('none', n <= 0); put('#n-bananas', '×' + n) },
  /** What to press, the first time it matters. */
  hint(v: 'jump' | 'slide' | 'banana' | '', text = '') {
    document.querySelectorAll('[data-do].hint').forEach((b) => b.classList.remove('hint')); const h = $('#hint'); if (!v) { h.classList.remove('on'); return }
    if (input.touch) { const b = document.querySelector<HTMLElement>(`[data-do=${v}]`)!; b.dataset.say = text; b.classList.add('hint'); h.classList.remove('on'); return } /* on the button itself: in the picture it would lie over him */ h.innerHTML = `<kbd>${{ jump: 'Space', slide: '↓', banana: 'X' }[v]}</kbd> ${text}`
    h.dataset.at = v; h.classList.add('on')
  },
  state(s: string) { document.body.dataset.state = s },
  /** Where the giant address can be tapped: left, top, right, bottom. */
  address(r: number[] | null) { const k = r ? r.map((v) => Math.round(v / 4) * 4).join() : ''; if (k === place) return; place = k; addr.hidden = !r; if (r) Object.assign(addr.style, { left: r[0] + 'px', top: r[1] + 'px', width: r[2] - r[0] + 'px', height: r[3] - r[1] + 'px' }) },
  /** A sheet of paper flies across the screen; when it covers everything, mid() runs. */
  /** The sheet of paper stays over everything until it is told to go. */
  cover(on: boolean) { wipeEl.className = on ? 'in' : 'out' },
  async wipe(mid: () => void | Promise<void>) {
    wipeEl.className = 'in'; await wait(330); await mid(); await wait(60); wipeEl.className = 'out'; await wait(380); wipeEl.className = ''
  },
}
let timer: ReturnType<typeof setTimeout> | undefined, low = 0
export const wait = (ms: number) => new Promise<void>((ok) => setTimeout(ok, ms))
function put(q: string, t: string) { const e = $(q); if (e.textContent === t) return; e.textContent = t; const p = e.closest('.pop'); if (p) { p.classList.remove('hop'); void (p as HTMLElement).offsetWidth; p.classList.add('hop') } }
void clamp; void floor
