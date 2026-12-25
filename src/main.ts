import './style.css'
import { loadCrowd } from './crowd'
import { fx } from './fx'
import { frame, measure, render, renderer, scene, size, view } from './gfx'
import { Game } from './game'
import { hud, wait } from './hud'
import { input, letGo, wire } from './input'
import { mood } from './paint'
import { loadType } from './paperway'
import { Office } from './office'
import { initPhysics } from './phys'
import { sound } from './sound'
import { loadCast } from './species'
import { OFFICE, STOPS } from './stops'
import { forget, pace, warm } from './warm'

const $ = <T extends HTMLElement>(q: string) => document.querySelector<T>(q)!
const go = $<HTMLButtonElement>('#go'), bar = go.querySelector('i')!, cv = $('#cv'), map = $('#map')
export let game: Game
let last = 0, stopped = false, lost = false
function loop(now: number) {
  requestAnimationFrame(loop); const ms = now - last; last = now; pace.frame++; pace.ms = game?.phase === 'run' ? 6 : 40; if (document.hidden) return
  const dt = Math.min(0.05, ms / 1000); if (!stopped && !lost) { game.update(dt); if (game.phase === 'run') measure(ms); sound.tick(dt) } hud.tick()
  frameNow(dt); render()
}
let t = 0
function frameNow(dt: number) { t += dt; frame(dt, t) }

/** What is heard in the first seconds after the button. */
const opening = () => sound.ahead(['hi', 'nope', 'fifteen', 'back', 'whee1', 'whee2', 'whee3', 'whee4', 'whee5'], ['door', 'splash', 'landwood', 'jump', 'chairroll', 'window', 'whoosh', 'squawk', 'slurp'])
async function boot() {
  void opening()
  let n = 0; const step = <T,>(p: Promise<T>) => p.then((v) => { bar.style.transform = `scaleX(${++n / 7})`; return v })
  await Promise.all([step(loadCast()), step(loadType()), step(loadCrowd()), step(document.fonts.load('700 20px "DynaPuff Variable"')), step(initPhysics())])
  fx.init(); game = new Game(); game.onHome = () => void home(); const office = (game.office = new Office(game.r, OFFICE)); await step(office.load()); view.x = office.frame(); view.zoom = office.zoom; mood(OFFICE, true); size(); frameNow(0)
  game.way.put(-400, STOPS[0].page!); game.update(0.016); last = performance.now(); requestAnimationFrame(loop); const w = warm(scene, true)
  void game.world(0).load(); await step(Promise.race([w, wait(9000)])); game.way.hide(); game.set('title'); go.classList.add('ready'); ready = true; sound.fetchMusic('title'); void sound.rest(); if (wish) wish(); else sound.greet()
}
void boot()
// A phone that needs the memory takes the graphics chip away from the page. The paper covers the picture until everything is back on it; if the chip
// doesn't come back, the page starts again, and if that doesn't help either, there is always the résumé.
{
  const c = renderer.domElement; let n = 0, w = 0
  const gone = () => { if (!lost) return; if (document.hidden) w = 5; if (w-- > 0) return void setTimeout(gone, 1000); const k = 'chip', was = +(sessionStorage.getItem(k) ?? 0); lost = false; if (Date.now() - was < 90000) { hud.cover(false); read(true) } else { sessionStorage.setItem(k, Date.now() + ''); location.reload() } }
  c.addEventListener('webglcontextlost', () => { lost = true; letGo(); hud.cover(true); const me = ++n; setTimeout(() => { if (me === n) gone() }, 7000) })
  c.addEventListener('webglcontextrestored', async () => { const me = ++n; forget(); await Promise.race([warm(scene, true), wait(8000)]); if (me !== n) return; lost = false; hud.cover(false) })
}

// ——— buttons
let first = false, ready = false, turn = 0, wish: (() => void) | null = null
/** Somebody who taps while it is still loading gets what they tapped, as soon as it is there. */
function soon(f: () => void) { sound.unlock(); if (ready) return f(); wish = f; go.classList.add('soon') }
async function run() {
  if (first) return; first = true; const me = ++turn; if (sound.on) { go.classList.add('soon'); await Promise.race([Promise.all([sound.ready(), sound.ahead(['hi'], ['door'])]), wait(800)]) } if (me !== turn) return // the door and her voice, not only the words
  game.set('intro'); game.office.start(() => void to(0, true))
}
/** To stop i, behind a flying sheet of paper. */
async function to(i: number, talking = false) { turn++; hud.noFact(); if (!talking) sound.hush(); await hud.wipe(async () => { sound.hush(); await game.start(i) }); first = false }
go.onclick = () => soon(run)
$('#stage').addEventListener('pointerdown', () => { sound.unlock(); if (game?.phase === 'intro') game.office.skip() })
input.any = () => { sound.unlock(); if (game?.phase === 'intro' && game.office.t > 0.4) game.office.skip() }
addEventListener('keydown', (e) => { if (e.code === 'Escape') { if (!map.hidden) shut(); else if (document.body.classList.contains('reading')) read(false) } if (game?.phase === 'title' && !document.body.classList.contains('reading') && map.hidden && (e.code === 'Space' || e.code === 'ArrowRight') && (e.target as HTMLElement).tagName !== 'BUTTON' ) { e.preventDefault(); soon(run) } })
wire($('#stage'))
// The speaker shows what can be heard. Any tap anywhere starts the sound, unless he has turned it off.
const speaker = $('#b-sound'); sound.onState = (heard) => { speaker.setAttribute('aria-pressed', String(heard)); speaker.classList.toggle('wait', !heard && sound.on) }; sound.onState(false)
speaker.onclick = () => { sound.toggle(); void opening().then(() => sound.rest()) }; void sound.play('title')
for (const k of ['touchend', 'click', 'keydown'] as const) addEventListener(k, (e) => { if (!sound.heard && !speaker.contains(e.target as Node)) sound.unlock() }, true)
// the résumé
/** Everything stands still behind the map and the résumé, the sentence somebody was saying too. */
function hold() { stopped = document.body.classList.contains('reading') || !map.hidden; sound.pause(stopped) }
function read(on: boolean) { document.body.classList.toggle('reading', on); cv.inert = !on; hold(); if (on) { cv.scrollTop = 0; letGo(); for (const l of cv.querySelectorAll<HTMLElement>('[data-fact]')) l.classList.toggle('got', game?.got.has(l.dataset.fact!)); sound.muffle(true); $('#cv .x').focus({ preventScroll: true }) } else sound.muffle(false) }
cv.inert = true; $('#b-cv').onclick = () => { sound.unlock(); read(!document.body.classList.contains('reading')) }; $('#cv .x').onclick = () => read(false)
// the map
const list = map.querySelector('ol')!
STOPS.forEach((s, i) => { if (!s.map) return; const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<b>${s.map[0]}</b><span>${s.map[1]}</span>`; b.onclick = () => { shut(); soon(() => { if (game.phase === 'title' || game.phase === 'intro') { first = true; game.office.done = null } void to(i) }) }; li.append(b); list.append(li) })
function shut() { map.hidden = true; hold(); sound.muffle(false) }
$('#b-map').onclick = () => { if (!map.hidden) return shut(); sound.unlock(); letGo(); map.hidden = false; hold(); sound.muffle(true); $('#map .x').focus({ preventScroll: true }) }
map.onclick = (e) => { if (e.target === map) shut() }; $('#map .x').onclick = shut
// ——— the end: the same chair, the same noodles
async function home() {
  if (first) return; first = true; hud.noFact(); await hud.wipe(() => { sound.hush(); game.home() }); first = false
}
$('#end-cv').onclick = () => read(true)
