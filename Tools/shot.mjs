// Opens a page of the dev server in a silent headless Chromium on the Mac's GPU, runs scripts in it and takes pictures.
//   node Tools/shot.mjs <path> 1400x800 script.js [out-prefix]      the script is the body of an async function (page, shot, js); a t behind the size = touch
import { chromium } from 'playwright'
import { mkdirSync, readFileSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'
const [path, vp, file, pre = ''] = process.argv.slice(2), [w, h] = vp.split('x').map(parseFloat), touch = vp.endsWith('t')
mkdirSync('.cache/shots', { recursive: true })
const b = await chromium.launch({ headless: true, executablePath: SHELL, args: ['--use-angle=metal', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--enable-gpu', '--ignore-gpu-blocklist'] })
const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: touch ? 2 : 1, hasTouch: touch, isMobile: touch }), page = await c.newPage(), errs = new Set(); page.setDefaultTimeout(20000)
page.on('pageerror', (e) => errs.add('PAGE ' + e.message.slice(0, 600))); page.on('console', (m) => (m.type() === 'log' ? console.log(m.text().slice(0, 1500)) : m.type() !== 'debug' && errs.add(m.type() + ' ' + m.text().slice(0, 1200)))); page.on('response', (r) => r.status() >= 400 && errs.add(r.status() + ' ' + r.url()))
const shot = async (n) => { await page.screenshot({ path: `.cache/shots/${pre}${n}.jpg`, type: 'jpeg', quality: 90 }) }, js = (f, ...a) => page.evaluate(f, ...a)
try { await page.goto(path.startsWith('http') ? path : 'http://127.0.0.1:5330/' + path, { timeout: 45000, waitUntil: 'domcontentloaded' }); await new (Object.getPrototypeOf(async () => {}).constructor)('page', 'shot', 'js', readFileSync(file, 'utf8'))(page, shot, js) } catch (e) { console.log('!', e.message.slice(0, 800)) }
for (const e of errs) console.log(e)
await b.close()
