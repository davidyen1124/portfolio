// One whole round at normal speed, from the button to the noodles.  node Tools/whole.mjs 951x537t prefix
import { chromium } from 'playwright'
import { readFileSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const [size, pre] = process.argv.slice(2), t = size.endsWith('t'), [w, h] = size.replace('t', '').split('x').map(Number)
const PW = homedir() + '/Library/Caches/ms-playwright/', d = readdirSync(PW).filter((x) => x.startsWith('chromium_headless_shell')).sort().at(-1)
const b = await chromium.launch({ headless: true, executablePath: `${PW}${d}/chrome-headless-shell-mac-arm64/chrome-headless-shell`, args: ['--use-angle=metal', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-precise-memory-info'] })
const p = await (await b.newContext({ viewport: { width: w, height: h }, hasTouch: t, isMobile: t, deviceScaleFactor: 1 })).newPage(), bad = new Set()
p.on('pageerror', (e) => bad.add('PAGE ' + e.message.slice(0, 300))); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && bad.add(m.type() + ' ' + m.text().slice(0, 300))); p.on('response', (r) => r.status() >= 400 && bad.add(r.status() + ' ' + r.url()))
const js = (f, ...a) => p.evaluate(f, ...a), st = () => js(() => document.body.dataset.state), shot = (n) => p.screenshot({ path: `.cache/shots/${pre}${n}.jpg`, type: 'jpeg', quality: 80 })
const T0 = Date.now(); await p.goto((process.argv[4] ?? 'http://127.0.0.1:5330/')); await p.waitForFunction(() => document.body.dataset.state === 'title', null, { timeout: 60000 }); console.log('title after', ((Date.now() - T0) / 1000).toFixed(1), 's')
await js(readFileSync('Tools/bot.js', 'utf8')); await js(() => window.bot())
await js(async () => { const n = performance.getEntriesByType('resource').map((e) => e.name).filter((x) => x.includes('/src/gfx.ts')).at(-1), g = await import(n); window.R = g.renderer; window.gaps = []; let l = performance.now(); const f = (x) => { requestAnimationFrame(f); if (x - l > 70) gaps.push([Math.round(x - l), (G.level()?.constructor.name ?? 'page') + ' ' + G.phase]); l = x }; requestAnimationFrame(f) })
await p.waitForTimeout(1200); await js(() => { window.botOn = true; document.querySelector('#go').click() })
let last = '', progs = 0, k = 0; const start = Date.now()
while (Date.now() - start < 520000) {
  await p.waitForTimeout(1000); const s = await js(() => ({ s: document.body.dataset.state, l: G.level()?.constructor.name ?? 'page', x: Math.round(G.r.x - (G.level()?.x0 ?? 0)), pr: R.info.programs.length, tx: R.info.memory.textures, ge: R.info.memory.geometries, heap: Math.round(performance.memory.usedJSHeapSize / 1e6), got: G.got.size, c: G.caught, f: G.falls, g: gaps.splice(0) }))
  const sec = ((Date.now() - start) / 1000).toFixed(0); if (s.l !== last || s.pr !== progs) { console.log(sec + ' s', s.s, s.l, 'x', s.x, 'programs', s.pr, 'textures', s.tx, 'shapes', s.ge, 'heap', s.heap, 'pages', s.got, 'caught', s.c, 'falls', s.f); last = s.l; progs = s.pr }
  if (s.g.length) console.log('   ', sec, 's stops', JSON.stringify(s.g)); if (++k % 9 === 0) await shot(String(k / 9).padStart(2, '0')); if (s.s === 'end') break
}
console.log('end after', ((Date.now() - start) / 1000).toFixed(0), 's, pages', await js(() => G.got.size)); await p.waitForTimeout(2500); await shot('end'); await js(() => document.querySelector('#after').click()); await p.waitForFunction(() => document.body.dataset.state === 'parade', null, { timeout: 30000 }); await p.waitForTimeout(2500)
for (let i = 0; i < 10; i++) { await js(() => document.querySelector('#next').click()); await p.waitForTimeout(1300) } await p.waitForFunction(() => document.body.dataset.state === 'end', null, { timeout: 20000 }); await p.waitForTimeout(4000); await shot('home')
await js(() => document.querySelector('#again').click()); await p.waitForTimeout(6000); console.log('again:', await st(), JSON.stringify(await js(() => ({ pr: R.info.programs.length, tx: R.info.memory.textures, ge: R.info.memory.geometries, heap: Math.round(performance.memory.usedJSHeapSize / 1e6), g: gaps })))); await shot('again')
for (const e of bad) console.log('✗', e); console.log(bad.size ? 'NOT GOOD' : 'no errors'); await b.close()
