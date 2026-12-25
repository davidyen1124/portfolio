// Pictures of the exported world in three.js (silent headless Chromium): node blender/lib/view.mjs <id> [at=10,30,50,70] [fmt=wide,tall] [kit=a,b|all] [light=1] [who=0]  → build/<id>/view/*.jpg
import { chromium } from 'playwright'
import { createServer } from 'node:http'
import { createReadStream, existsSync, mkdirSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { homedir } from 'node:os'
import { extname, join, normalize } from 'node:path'
import { execFileSync } from 'node:child_process'
const [id, ...rest] = process.argv.slice(2), A = Object.fromEntries(rest.map((a) => a.split('='))), O = `blender/build/${id}/view`; mkdirSync(O, { recursive: true })
const TY = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.wasm': 'application/wasm', '.webp': 'image/webp', '.glb': 'model/gltf-binary' }
const sv = createServer((q, a) => { const f = join('.', normalize(decodeURIComponent(q.url.split('?')[0]))); if (!existsSync(f) || statSync(f).isDirectory()) { a.writeHead(404).end(); return } a.writeHead(200, { 'content-type': TY[extname(f)] ?? 'application/octet-stream' }); createReadStream(f).pipe(a) }).listen(0, '127.0.0.1'); await new Promise((k) => sv.once('listening', k))
// Playwright was updated but its browser wasn't downloaded: take the newest one that is there
const exe = existsSync(chromium.executablePath().replace(/chromium-(\d+).*/, 'chromium_headless_shell-$1')) ? undefined : (() => { const d = join(homedir(), 'Library/Caches/ms-playwright'), l = readdirSync(d).filter((n) => n.startsWith('chromium_headless_shell-')).sort((a, b) => b.split('-')[1] - a.split('-')[1])[0]; return l && join(d, l, 'chrome-headless-shell-mac-arm64/chrome-headless-shell') })()
const b = await chromium.launch({ executablePath: exe, args: ['--mute-audio', '--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] }), out = []
const J = JSON.parse(readFileSync(`public/w/${id}.json`)), jobs = []
if (A.kit) for (const k of A.kit === 'all' ? Object.keys(J.kit) : A.kit.split(',')) jobs.push([`kit_${k}`, `kit=${k}&side=${A.side ?? 14}`, 640, 480])
else for (const f of (A.fmt ?? 'wide').split(',')) for (const x of (A.at ?? '10,30,50,70').split(',')) jobs.push([`${f}_${x}${A.light ? '_light' : ''}`, `x=${x}&fmt=${f}`, ...(f === 'wide' ? [1280, 720] : [590, 1280])])
try { await Promise.all(Array.from({ length: 3 }, async () => { for (let j; (j = jobs.shift());) {
  const [n, p, w, h] = j, g = await b.newPage({ viewport: { width: w, height: h } }); g.on('pageerror', (e) => console.log('PAGE', e.message)); g.on('console', (m) => m.type() === 'error' && console.log('CONSOLE', m.text()))
  await g.goto(`http://127.0.0.1:${sv.address().port}/blender/lib/view.html?id=${id}&${p}${A.light ? '&light=1' : ''}${A.who ? '&who=' + A.who : ''}${A.y ? '&y=' + A.y : ''}`); await g.waitForFunction(() => document.title === 'ready', null, { timeout: 60000 }); await g.screenshot({ path: `${O}/${n}.jpg`, type: 'jpeg', quality: 90 }); out.push(`${O}/${n}.jpg`); console.log('VIEW', n, JSON.stringify(await g.evaluate(() => window.INFO))); await g.close() } })) } finally { await b.close(); sv.close() }
if (A.kit) execFileSync('uv', ['run', '-q', '--with', 'pillow', 'python', 'blender/lib/sheet.py', `${O}/kit.jpg`, '400', ...out.sort()])
