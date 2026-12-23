// What lies over the picture: the name, the year, the paper, the bill, captions, the robot's window, the résumé.
import { FACTS } from './facts'
import { PROJECTS } from './cv.mjs'
import { hooks, money, state } from './game'
import { sound } from './sound'
import { wants } from './input'
import { $, pick } from './util'

const total = Object.keys(FACTS).length
const count = $('#count'), bill = $('#damages'), label = $('#fact'), cap = $('#caption'), year = $('#year'), snd = $('#sound'), cv = $('#cv'), bot = $('#bot')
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
  clearTimeout(out); out = window.setTimeout(() => { label.classList.remove('in'); if (line.length) setTimeout(nextFact, 260) }, line.length ? 2300 : 4200)
}
hooks.fact = (id) => {
  count.textContent = `${state.found.size}/${total}`; $('#paper').classList.remove('tick'); void $('#paper').offsetWidth; $('#paper').classList.add('tick')
  for (const e of document.querySelectorAll(`#cv [data-fact="${id}"]`)) e.classList.add('seen')
  line.push(id); sound.hit('ding', undefined, 0.35, 1.5)
  if (!label.classList.contains('in')) nextFact()
}
// ——— the bill
let shown = 0
hooks.bill = () => { bill.hidden = false; bill.classList.remove('hit'); void bill.offsetWidth; bill.classList.add('hit') }
export function hudTick(dt: number, y: string) {
  if (shown !== state.total) { const d = state.total - shown; shown = Math.abs(d) < 1 ? state.total : shown + d * Math.min(1, dt * 9); $('b', bill).textContent = money(shown) }
  if (year.textContent !== y) year.textContent = y
}
/** The way to the real thing, while the duck stands by its exhibit. */
let shownAt = ''
export function offer(id: string) {
  if (id === shownAt) return
  shownAt = id; const p = PROJECTS.find((q) => q.fact === id)
  visit.classList.toggle('in', !!p); visit.inert = !p
  if (p) { visit.href = p.live; $('b', visit).textContent = p.name.replace(/\.$/, '') }
}
// ——— captions
sound.onLine = (l) => {
  cap.classList.toggle('in', !!l)
  if (l) { cap.dataset.who = l.who; cap.textContent = l.text.replace(/(\w)-(\w)/g, '$1\u2011$2'); if (l.who === 'bot') $('#said').textContent = l.text }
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
$('#paper').addEventListener('click', () => { sound.unlock(); talk(false); read(true) })
$('.x', cv).addEventListener('click', () => read(false))
cv.addEventListener('click', (e) => { if (e.target === cv) read(false) })
$('#tidy').addEventListener('click', () => { read(false); ui.tidy() })
addEventListener('keydown', (e) => { if (e.key === 'Escape') { read(false); talk(false) } })
wants.blocked = () => reading() || document.activeElement?.closest('#bot input') != null

// ——— DavidBot: a list of regular expressions with a voice
const ASK: [string, string][] = [['Is David any good?', 'bot-good'], ['Should I hire him?', 'bot-hire'], ['What does he use?', 'bot-stack'], ['Tell me a joke', 'bot-joke'], ['Are you alive?', 'bot-alive'], ['What does he do now?', 'bot-now'], ['Where is he?', 'bot-where'], ['What is with the duck?', 'bot-duck']]
const RULES: [RegExp, string][] = [
  [/why.*hire|should.*hire|convince|sell me/i, 'bot-hire'], [/salary|money|pay|rate|equity|\$/i, 'bot-money'], [/duck|rubber|quack/i, 'bot-duck'], [/joke|funny|laugh|humou?r/i, 'bot-joke'],
  [/alive|sentient|conscious|feel|human|\bai\b|robot|who are you/i, 'bot-alive'], [/zoom|sdk|now|current|today/i, 'bot-now'], [/stack|tech|skill|language|typescript|javascript|react|next|node|python|aws|use/i, 'bot-stack'],
  [/where|location|live|based|taiwan|taipei|sunnyvale|bay|boba|tea/i, 'bot-where'], [/mail|contact|reach|write|hire|job|role|contract|interview|email/i, 'bot-mail'], [/good|great|smart|best|bundle|build|typeface|fast/i, 'bot-good'], [/^(hi|hello|hey|yo)\b/i, 'bot-hi'],
]
let left: [string, string][] = []
function chips() {
  if (left.length < 3) left = [...ASK].sort(() => Math.random() - 0.5)
  const box = $('#chips'); box.innerHTML = ''
  for (const [q, id] of left.splice(0, 3)) { const b = document.createElement('button'); b.type = 'button'; b.textContent = q; b.onclick = () => { sound.unlock(); sound.say(id, { urgent: true }); chips() }; box.append(b) }
}
export function talk(on: boolean) {
  if (bot.hidden === !on) return
  bot.hidden = !on
  if (on) { left = []; chips(); $('#said').textContent = ''; sound.say('bot-hi', { urgent: true }) } else (document.activeElement as HTMLElement | null)?.blur?.()
}
$('.x', bot).addEventListener('click', () => talk(false))
$('form', bot).addEventListener('submit', (e) => {
  e.preventDefault()
  const i = $<HTMLInputElement>('input', bot), q = i.value.trim()
  if (!q) return
  i.value = ''; sound.unlock(); sound.say(RULES.find(([r]) => r.test(q))?.[1] ?? pick(['bot-what1', 'bot-what2', 'bot-what3']), { urgent: true })
})
export const talking = () => !bot.hidden
