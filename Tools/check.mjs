// Plays the built page in silent headless browsers, knowing nothing about its insides:  npm run build && npm run preview &  npm run check
// Somebody who only ever jumps still reaches the end, because nobody can lose. About a minute and a half.
import { chromium } from 'playwright'
import { existsSync, mkdirSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const URL = process.argv[2] ?? 'http://127.0.0.1:5331/', PW = homedir() + '/Library/Caches/ms-playwright/', dir = existsSync(PW) && readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1), exe = dir ? `${PW}${dir}/chrome-headless-shell-mac-arm64/chrome-headless-shell` : undefined
mkdirSync('.cache/shots', { recursive: true })
const b = await chromium.launch({ headless: true, executablePath: exe && existsSync(exe) ? exe : undefined, args: ['--use-angle=metal', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--enable-gpu', '--ignore-gpu-blocklist'] })
const bad = []
/** An iPhone's rule, which this browser doesn't have: no sound before the first real tap. */
const strict = () => { const A = window.AudioContext; let yes = false; for (const k of ['touchend', 'click', 'keydown']) window.addEventListener(k, (e) => { if (e.isTrusted) yes = true }, true); window.AudioContext = class extends A { constructor(o) { super(o); if (!yes) super.suspend() } resume() { return yes ? super.resume() : new Promise(() => {}) } } }
async function visit(name, w, h, touch, f) {
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: 1 }); await c.addInitScript(strict); const p = await c.newPage(); p.setDefaultTimeout(9000)
  p.on('pageerror', (e) => bad.push(`${name}: ${e.message.slice(0, 200)}`)); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && bad.push(`${name}: ${m.text().slice(0, 200)}`)); p.on('response', (r) => r.status() >= 400 && bad.push(`${name}: ${r.status()} ${r.url()}`))
  const js = (g, ...a) => p.evaluate(g, ...a), state = (s, ms = 30000) => p.waitForFunction((x) => document.body.dataset.state === x, s, { timeout: ms }), wait = (ms) => p.waitForTimeout(ms), ok = (t, what) => { if (!t) bad.push(`${name}: ${what}`) }
  const shot = (n) => p.screenshot({ path: `.cache/shots/check_${name}_${n}.jpg`, type: 'jpeg', quality: 85 }), stop = (i) => js((k) => { document.querySelector('#b-map').click(); [...document.querySelectorAll('#map li button')].at(k).click() }, i)
  const t0 = Date.now(); try { await p.goto(URL); await state('title'); await f({ p, js, state, wait, ok, shot, stop }) } catch (e) { bad.push(`${name}: ${e.message.slice(0, 200)}`) } console.log(name, ((Date.now() - t0) / 1000).toFixed(0) + ' s'); await c.close()
}
const text = (js, q) => js((s) => document.querySelector(s).textContent, q)
await Promise.all([
  visit('start', 951, 537, true, async ({ p, js, state, wait, ok, shot }) => { // the button, the office, the first page
    const on = () => js(() => document.querySelector('#b-sound').getAttribute('aria-pressed') === 'true'); await wait(900); await shot('title'); ok(!(await on()), 'the speaker says there is sound before anybody tapped'); await p.touchscreen.tap(40, 330); await wait(700); ok(await on(), 'a tap does not start the sound'); ok(await js(() => performance.getEntriesByType('resource').some((e) => e.name.includes('/m/title'))), 'no music in the opening scene')
    await js(() => document.querySelector('#go').click()); await state('intro'); await state('run', 12000); await wait(5000); await shot('page'); ok(/\d/.test(await text(js, '#n-birds')), 'no counter')
    await js(() => document.querySelector('#b-cv').click()); await wait(400); ok(await js(() => getComputedStyle(document.querySelector('#cv')).visibility === 'visible' && document.querySelectorAll('#cv .projects li').length === 10), 'the résumé does not open'); await shot('cv'); await js(() => document.querySelector('#cv .x').click())
  }),
  visit('edge', 1440, 700, false, async ({ p, js, wait, ok, shot, stop }) => { // the last company, the end of the page, and off it onto the desk
    const page = () => js(() => document.querySelector('#fact.link a')?.href ?? ''), end = Date.now() + 62000; await stop(7); await wait(900); while (Date.now() < end && !(await page())) { await p.keyboard.press('Space'); await wait(500) } ok(await page(), 'he never gets to the projects'); await shot('desk')
  }),
  visit('after', 402, 712, true, async ({ p, js, state, wait, ok, shot, stop }) => { // the ten projects on the desk, the email after them, and the noodles
    const seen = (q) => js((q) => [...document.querySelectorAll(q)].filter((e) => e.offsetParent).length, q); await stop(8); await state('run', 15000); const cards = new Set(), end = Date.now() + 80000
    while (Date.now() < end && (await js(() => document.body.dataset.state)) === 'run') { cards.add(await js(() => document.querySelector('#fact.link a')?.href ?? '')); await p.keyboard.press('Space'); await wait(500) }
    cards.delete(''); ok(cards.size > 3, `only ${cards.size} cards with a link`); const t = Date.now(); await state('ask', 25000); console.log('the buttons are there', ((Date.now() - t) / 1000).toFixed(0), 's after the page ends'); ok(await seen('#end a, #end button') === 3, 'not three buttons on the last page'); const full = async () => /^(\d+)\/\1$/.test((await text(js, '#n-pages')).trim()), late = Date.now() + 25000 /* a busy computer plays slower */; await wait(5000); while (Date.now() < late && !(await full()) && (await js(() => document.body.dataset.state)) === 'ask') await wait(250); await shot('ask'); ok((await js(() => document.body.dataset.state)) === 'ask', 'the noodles come before the pages')
    ok(await js(() => { const r = document.querySelector('#address').getBoundingClientRect(); return document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2)?.closest('a')?.href.startsWith('mailto:') }), 'the big address is no link'); ok(await full(), 'not every page came back: ' + (await text(js, '#n-pages')))
    await state('end', 25000); await wait(1500); await shot('home'); ok(await seen('#end a, #end button') === 3, 'not three buttons at the end')
  }),
  ...[[1, 402, 712], [4, 874, 340]].map(([from, w, h]) => visit('stops' + from, w, h, true, async ({ js, state, wait, ok, shot, stop }) => { // three companies each
    for (let i = from; i < from + 3; i++) { await stop(i - 1); await wait(600); await state('run'); for (let k = 0; k < 9; k++) { await js(() => { const b = document.querySelector('[data-do=jump]'); b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 1 })); setTimeout(() => dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 1 })), 200) }); await wait(1100) } await shot('stop' + i) }
  })),
])
await b.close(); for (const x of new Set(bad)) console.log('✗', x); console.log(bad.length ? 'not good' : 'all good'); process.exit(bad.length ? 1 : 0)
