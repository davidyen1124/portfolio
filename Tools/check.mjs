// Plays the built page in silent headless browsers, knowing nothing about its insides:  npm run build && npm run preview &  npm run check
// Somebody who only ever jumps still reaches the end, because nobody can lose. About a minute.
import { chromium } from 'playwright'
import { existsSync, mkdirSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const URL = process.argv[2] ?? 'http://127.0.0.1:5331/', PW = homedir() + '/Library/Caches/ms-playwright/', dir = existsSync(PW) && readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1), exe = dir ? `${PW}${dir}/chrome-headless-shell-mac-arm64/chrome-headless-shell` : undefined
mkdirSync('.cache/shots', { recursive: true })
const b = await chromium.launch({ headless: true, executablePath: exe && existsSync(exe) ? exe : undefined, args: ['--use-angle=metal', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--enable-gpu', '--ignore-gpu-blocklist'] })
const bad = []
async function visit(name, w, h, touch, f) {
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: 1 }), p = await c.newPage(); p.setDefaultTimeout(9000)
  p.on('pageerror', (e) => bad.push(`${name}: ${e.message.slice(0, 200)}`)); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && bad.push(`${name}: ${m.text().slice(0, 200)}`)); p.on('response', (r) => r.status() >= 400 && bad.push(`${name}: ${r.status()} ${r.url()}`))
  const js = (g, ...a) => p.evaluate(g, ...a), state = (s, ms = 30000) => p.waitForFunction((x) => document.body.dataset.state === x, s, { timeout: ms }), wait = (ms) => p.waitForTimeout(ms), ok = (t, what) => { if (!t) bad.push(`${name}: ${what}`) }
  const shot = (n) => p.screenshot({ path: `.cache/shots/check_${name}_${n}.jpg`, type: 'jpeg', quality: 85 }), stop = (i) => js((k) => { document.querySelector('#b-map').click(); [...document.querySelectorAll('#map li button')].at(k).click() }, i)
  const t0 = Date.now(); try { await p.goto(URL); await state('title'); await f({ p, js, state, wait, ok, shot, stop }) } catch (e) { bad.push(`${name}: ${e.message.slice(0, 200)}`) } console.log(name, ((Date.now() - t0) / 1000).toFixed(0) + ' s'); await c.close()
}
const text = (js, q) => js((s) => document.querySelector(s).textContent, q)
await Promise.all([
  visit('start', 951, 537, true, async ({ js, state, wait, ok, shot }) => { // the button, the office, the first page
    await wait(500); await shot('title'); await js(() => document.querySelector('#go').click()); await state('intro'); await state('run', 12000); await wait(5000); await shot('page'); ok(/\d/.test(await text(js, '#n-birds')), 'no counter')
    await js(() => document.querySelector('#b-cv').click()); await wait(400); ok(await js(() => getComputedStyle(document.querySelector('#cv')).visibility === 'visible' && document.querySelectorAll('#cv .projects li').length === 10), 'the résumé does not open'); await shot('cv'); await js(() => document.querySelector('#cv .x').click())
  }),
  visit('end', 1440, 700, false, async ({ p, js, state, wait, ok, shot, stop }) => { // the last company, the end of the page, the parade, the noodles
    await stop(7); await state('run'); for (let i = 0; i < 60 && (await js(() => document.body.dataset.state)) === 'run'; i++) { await p.keyboard.press('Space'); await wait(500) }
    await state('end', 25000); await wait(700); await shot('end'); await js(() => document.querySelector('#after').click()); await state('parade'); await wait(1500)
    for (let i = 0; i < 10; i++) { ok((await text(js, '#float h2')).length > 3, 'an empty card'); if (i % 4 === 1) await shot('float' + i); await js(() => document.querySelector('#next').click()); await wait(900) } await state('end'); await wait(1500); await shot('home')
  }),
  ...[[1, 402, 712], [4, 874, 340]].map(([from, w, h]) => visit('stops' + from, w, h, true, async ({ js, state, wait, ok, shot, stop }) => { // three companies each
    for (let i = from; i < from + 3; i++) { await stop(i - 1); await wait(600); await state('run'); for (let k = 0; k < 9; k++) { await js(() => { const b = document.querySelector('[data-do=jump]'); b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerId: 1 })); setTimeout(() => dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 1 })), 200) }); await wait(1100) } await shot('stop' + i) }
  })),
])
await b.close(); for (const x of new Set(bad)) console.log('✗', x); console.log(bad.length ? 'not good' : 'all good'); process.exit(bad.length ? 1 : 0)
