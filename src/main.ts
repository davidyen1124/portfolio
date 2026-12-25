import './style.css'
import { loadCrowd } from './crowd'
import { PROJECTS } from './cv.mjs'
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
  const dt = Math.min(0.05, ms / 1000); if (!stopped && !lost) { game.update(dt); if (game.phase === 'run') measure(ms) } sound.tick(dt); hud.tick()
  frameNow(dt); render()
}
let t = 0
function frameNow(dt: number) { t += dt; frame(dt, t) }

async function boot() {
  let n = 0; const step = <T,>(p: Promise<T>) => p.then((v) => { bar.style.transform = `scaleX(${++n / 7})`; return v })
  await Promise.all([step(loadCast()), step(loadType()), step(loadCrowd()), step(document.fonts.load('700 20px "DynaPuff Variable"')), step(initPhysics())])
  fx.init(); game = new Game(); game.onCard = () => end(false); const office = (game.office = new Office(game.r, OFFICE)); await step(office.load()); view.x = office.frame(); view.zoom = office.zoom; mood(OFFICE, true); size(); frameNow(0)
  game.way.put(-400, STOPS[0].page!); game.update(0.016); last = performance.now(); requestAnimationFrame(loop); const w = warm(scene, true)
  void game.world(0).load(); await step(Promise.race([w, wait(9000)])); game.way.hide(); game.set('title'); go.classList.add('ready'); ready = true; wish?.()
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
let first = false, ready = false, wish: (() => void) | null = null
/** Somebody who taps while it is still loading gets what they tapped, as soon as it is there. */
function soon(f: () => void) { sound.unlock(); if (ready) return f(); wish = f; go.classList.add('soon') }
function run() { if (first) return; first = true; game.set('intro'); void sound.play(''); game.office.start(() => void to(0)) }
/** To stop i, behind a flying sheet of paper. */
async function to(i: number) { hud.noFact(); await hud.wipe(async () => { sound.hush(); await game.start(i) }); first = false }
go.onclick = () => soon(run)
$('#stage').addEventListener('pointerdown', () => { sound.unlock(); if (game?.phase === 'intro') game.office.skip() })
input.any = () => { sound.unlock(); if (game?.phase === 'intro' && game.office.t > 0.4) game.office.skip() }
addEventListener('keydown', (e) => { if (e.code === 'Escape') { if (!map.hidden) shut(); else if (document.body.classList.contains('reading')) read(false) } if (game?.phase === 'title' && !document.body.classList.contains('reading') && map.hidden && (e.code === 'Space' || e.code === 'ArrowRight') && (e.target as HTMLElement).tagName !== 'BUTTON' ) { e.preventDefault(); soon(run) } })
wire($('#stage'))
sound.onState = (h) => { const b = $('#b-sound'); b.setAttribute('aria-pressed', String(sound.on)); void h }
$('#b-sound').onclick = () => { sound.toggle() }; $('#b-sound').setAttribute('aria-pressed', String(sound.on))
// the résumé
function read(on: boolean) { document.body.classList.toggle('reading', on); cv.inert = !on; stopped = on || !map.hidden; if (on) { cv.scrollTop = 0; letGo(); for (const l of cv.querySelectorAll<HTMLElement>('[data-fact]')) l.classList.toggle('got', game?.got.has(l.dataset.fact!)); sound.muffle(true); $('#cv .x').focus({ preventScroll: true }) } else sound.muffle(false) }
cv.inert = true; $('#b-cv').onclick = () => { sound.unlock(); read(!document.body.classList.contains('reading')) }; $('#cv .x').onclick = () => read(false)
// the map
const list = map.querySelector('ol')!
STOPS.forEach((s, i) => { const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<b>${s.map[0]}</b><span>${s.map[1]}</span>`; b.onclick = () => { shut(); soon(() => { if (game.phase === 'title' || game.phase === 'intro') { first = true; game.office.done = null } void to(i) }) }; li.append(b); list.append(li) })
{ const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.innerHTML = '<b>After hours</b><span>ten side projects</span>'; b.onclick = () => { shut(); soon(() => { game.office.done = null; void parade() }) }; li.append(b); list.append(li) }
function shut() { map.hidden = true; stopped = document.body.classList.contains('reading'); sound.muffle(false) }
$('#b-map').onclick = () => { if (!map.hidden) return shut(); sound.unlock(); letGo(); map.hidden = false; stopped = true; sound.muffle(true) }
map.onclick = (e) => { if (e.target === map) shut() }; $('#map .x').onclick = shut
// ——— after hours, and the end
const float = $('#float'), open = $<HTMLAnchorElement>('#f-open'), code = $<HTMLAnchorElement>('#f-code')
async function parade() { first = true; hud.noFact(); await hud.wipe(async () => { sound.hush(); await game.after() }); first = false; card(0); sound.say('after', { over: true }) }
/** What stands on the wagon. */
function card(i: number) {
  const p = PROJECTS[i]; float.querySelector('h2')!.textContent = p.name; float.querySelector('p')!.textContent = p.text; open.href = p.live; code.hidden = !p.repo; if (p.repo) code.href = 'https://github.com/davidyen1124/' + p.repo
  $('#prev').style.visibility = i ? 'visible' : 'hidden'; sound.say(p.line, { over: i > 0, wait: 4 })
}
function step(n: number) { sound.unlock(); if (first || game.phase !== 'parade') return; const i = game.parade!.i + n; if (i >= PROJECTS.length) return void home(); if (game.parade!.to(i)) card(i) }
async function home() { first = true; await hud.wipe(() => { sound.hush(); game.home(); end(true) }); first = false }
$('#prev').onclick = () => step(-1); $('#next').onclick = () => step(1)
addEventListener('keydown', (e) => { if (game?.phase !== 'parade' || stopped) return; if (e.code === 'ArrowRight') step(1); if (e.code === 'ArrowLeft') step(-1) })
function end(home: boolean) {
  const n = game.got.size; $('#end-h').textContent = home ? 'And that was fifteen minutes.' : 'That’s it. Just ask.'; $('#end-p').textContent = home ? 'Janet is at the door again.' : n > 3 ? `${n} of 29 pages, 3,214 recruiters, one email address.` : '3,214 recruiters, one email address.'
  $('#after').hidden = home; hud.state('end')
}
$('#after').onclick = () => void parade(); $('#again').onclick = () => { sound.unlock(); game.got.clear(); game.count = 0; hud.pages(0, 29); void to(0) }
