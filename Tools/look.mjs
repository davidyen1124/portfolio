// Drives the page in a silent headless Chromium on the Mac's GPU and takes pictures.
// A size with a t behind it (951x537t) is a touch screen.
//   node Tools/look.mjs 1512x826 "go; wait 1; right 2; shot name; x 60; js duck.quack(1)" [port]
// js runs with the page's own modules in reach (dev server only): duck, gfx, game, things, input, rooms…
import { chromium } from 'playwright'
import { mkdirSync, readFileSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'      // whichever is installed
const [vp, script, port = '5330'] = process.argv.slice(2), [w, h] = vp.split('x').map(parseFloat), touch = vp.endsWith('t') || w < 700 || h < 430
mkdirSync('.cache/shots', { recursive: true })
const b = await chromium.launch({ headless: true, executablePath: SHELL, args: ['--use-angle=metal', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--enable-gpu', '--ignore-gpu-blocklist'] })
const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: touch ? 2 : 1, hasTouch: touch, isMobile: touch }), p = await c.newPage()
const errs = new Set(); p.on('pageerror', (e) => errs.add('PAGE ' + e.message.slice(0, 400))); p.on('console', (m) => m.type() !== 'log' && m.type() !== 'debug' && errs.add(m.type() + ' ' + m.text().slice(0, 300))); p.on('requestfailed', (r) => errs.add('FAILED ' + r.url())); p.on('response', (r) => r.status() >= 400 && errs.add(r.status() + ' ' + r.url()))
const t0 = Date.now(); await p.goto(`http://127.0.0.1:${port}/`)
await p.waitForFunction(() => !document.body.classList.contains('loading'), null, { timeout: 20000 }).catch(() => errs.add('never ready')); console.log('ready', Date.now() - t0, 'ms')
const js = (s) => p.evaluate(async (s) => { const [d, g, gm, ph, sd, fx, mn] = await Promise.all(['/src/duck.ts', '/src/gfx.ts', '/src/game.ts', '/src/phys.ts', '/src/sound.ts', '/src/fx.ts', '/src/main.ts'].map((f) => import(performance.getEntriesByType('resource').map((r) => r.name).find((n) => new URL(n).pathname === f) ?? f))); return await new Function('duck', 'input', 'gfx', 'game', 'phys', 'sound', 'fx', 'main', 'return (async()=>{' + (/\breturn\b/.test(s) ? s : 'return ' + s) + '})()')(d.duck, d.input, g, gm, ph, sd.sound, fx, mn) }, s)
for (const s of script.split(';').map((s) => s.trim()).filter(Boolean)) {
  const [k, ...r] = s.split(' '), a = r.join(' ')
  try {
    if (k === 'go') await p.click('#go')
    else if (k === 'wait') await p.waitForTimeout(+a * 1000)
    else if (k === 'right' || k === 'left') { const key = k === 'right' ? 'ArrowRight' : 'ArrowLeft'; await p.keyboard.down(key); await p.waitForTimeout(+a * 1000); await p.keyboard.up(key) }
    else if (k === 'key') await p.keyboard.press(a)
    else if (k === 'hold') { const [key, t] = a.split(' '); await p.keyboard.down(key); await p.waitForTimeout(+t * 1000); await p.keyboard.up(key) }
    else if (k === 'click') { const [x, y] = a.split(' ').map(Number); await p.mouse.click(x, y) }
    else if (k === 'tap') await p.click(a)
    else if (k === 'touch') { const [x, y] = a.split(' ').map(Number); await p.touchscreen.tap(x, y) }
    else if (k === 'wheel') await p.mouse.wheel(0, +a)
    else if (k === 'shot') { await p.screenshot({ path: `.cache/shots/${a}.jpg`, type: 'jpeg', quality: 88 }); console.log('shot', a) }
    else if (k === 'x') console.log(await js(`duck.teleport(${+a}, 1), gfx.view.x = ${+a}`))
    else if (k === 'fps') console.log('fps', await p.evaluate((t) => new Promise((ok) => { let n = 0; const s = performance.now(); const f = () => { n++; performance.now() - s < t * 1000 ? requestAnimationFrame(f) : ok(Math.round(n / t)) }; requestAnimationFrame(f) }), +a || 2))
    else if (k === 'js') console.log(JSON.stringify(await js(a)))
    else if (k === 'file') console.log(JSON.stringify(await js(readFileSync(a, 'utf8')), null, 1))
    else console.log('?', s)
  } catch (e) { console.log('!', s, e.message.slice(0, 300)) }
}
for (const e of errs) console.log(e)
await b.close()
