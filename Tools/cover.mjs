// The link preview, the tab icon, the home-screen icon and the README's cover: photographs of the game itself. Needs `npm run dev`.
//   node Tools/cover.mjs [icons|photo|wide|worlds [name]]     → public/monkey.ico, monkey.png, monkey-home.png, public/og.jpg, .github/cover.jpg
// Previews and icons are cached for weeks by everybody who has seen them: raise V in Tools/page.mjs when they change.
import { chromium } from 'playwright'
import { mkdirSync, readdirSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import sharp from 'sharp'
const what = process.argv[2] ?? 'both', PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'
const b = await chromium.launch({ headless: true, executablePath: SHELL, args: ['--use-angle=metal', '--mute-audio', '--enable-gpu', '--ignore-gpu-blocklist'] }); mkdirSync('.github', { recursive: true }); mkdirSync('.cache/shots', { recursive: true })
const open = async (path, w, h, s) => { const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: s })).newPage(); p.setDefaultTimeout(40000); p.on('pageerror', (e) => console.log('!', e.message)); await p.goto('http://127.0.0.1:5330/' + path, { waitUntil: 'domcontentloaded' }); return p }

if (what === 'icons' || what === 'both') { // ——— his face, when he hears the door
  const p = await open('Tools/cast.html', 1024, 1024, 1); await p.waitForFunction(() => document.title === 'ready')
  const face = (o) => p.evaluate((o) => {
    const { THREE, scene, cam, r } = S; scene.background = new THREE.Color(o.bg); scene.children.filter((c) => c.isMesh).forEach((c) => (c.visible = false)); S.actors.length = 0
    const a = S.add('david', { yaw: o.yaw, mode: 'stand' }); a.mood(o.face); a.look = new THREE.Vector3(...o.look); if (o.bird) { const j = S.add('ostrich', { x: -0.5, y: -0.72, z: -0.45, yaw: 0.55, mode: 'stand', scale: 0.95 }); j.mood('joy'); j.look = new THREE.Vector3(0.6, 1.2, 1) }
    S.mood({ key: [-0.4, 0.7, 0.6], lit: [1.12, 1.08, 1], dark: [0.74, 0.62, 0.78], rim: [0.4, 0.3, 0.2] }, true); S.step(1 / 60, 90); for (const q of S.actors) { q.blinkT = 9 } cam.position.set(o.cam[0], o.cam[1], o.cam[2]); cam.fov = o.fov; cam.aspect = 1; cam.lookAt(o.at[0], o.at[1], 0); cam.updateProjectionMatrix(); S.step(1 / 60, 2); return r.domElement.toDataURL('image/png')
  }, o).then((d) => Buffer.from(d.split(',')[1], 'base64'))
  const tab = await face({ bg: '#3fb4e6', yaw: 0.12, face: 'shock', look: [0.5, 1.1, 4], cam: [0, 1.05, 4], at: [0.0, 1.04], fov: 12 }), home = await face({ bg: '#3fb4e6', yaw: 0.2, face: 'scream', look: [1.4, 1.1, 4], bird: true, cam: [-0.12, 1.2, 4.6], at: [-0.12, 1.2], fov: 17.5 })
  const round = (n) => Buffer.from(`<svg width="${n}" height="${n}"><rect width="${n}" height="${n}" rx="${n * 0.22}" fill="#fff"/></svg>`), cut = (buf, n) => sharp(buf).resize(n, n, { kernel: 'lanczos3' }).composite([{ input: round(n), blend: 'dest-in' }]).png().toBuffer()
  writeFileSync('public/monkey.png', await cut(tab, 96)); await sharp(home).resize(180, 180).png().toFile('public/monkey-home.png')
  const sizes = [16, 32, 48], png = await Promise.all(sizes.map((n) => cut(tab, n))), head = Buffer.alloc(6 + 16 * 3); head.writeUInt16LE(1, 2); head.writeUInt16LE(3, 4); let at = head.length; png.forEach((q, i) => { const o = 6 + 16 * i; head[o] = head[o + 1] = sizes[i]; head.writeUInt16LE(1, o + 4); head.writeUInt16LE(32, o + 6); head.writeUInt32LE(q.length, o + 8); head.writeUInt32LE(at, o + 12); at += q.length }); writeFileSync('public/monkey.ico', Buffer.concat([head, ...png]))
  await sharp({ create: { width: 940, height: 520, channels: 3, background: '#888' } }).composite([{ input: await sharp(tab).resize(400).toBuffer(), left: 10, top: 10 }, { input: await sharp(home).resize(400).toBuffer(), left: 420, top: 10 }, ...png.map((q, i) => ({ input: q, left: 20 + i * 70, top: 440 })), { input: 'public/monkey.png', left: 240, top: 418 }]).jpeg({ quality: 90 }).toFile('.cache/shots/icons.jpg')
}
if (what === 'photo') { // ——— the photo that loads faster at Houzz: a portrait nobody asked him about
  const p = await open('Tools/cast.html', 1024, 712, 1); await p.waitForFunction(() => document.title === 'ready')
  const d = await p.evaluate(() => {
    const { THREE, scene, cam, r } = S, c = document.createElement('canvas'); c.width = 1024; c.height = 712; const g = c.getContext('2d'), q = g.createRadialGradient(512, 260, 60, 512, 330, 760); q.addColorStop(0, '#a9c4d4'); q.addColorStop(0.5, '#5f86a0'); q.addColorStop(1, '#22394c'); g.fillStyle = q; g.fillRect(0, 0, 1024, 712); for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(255,255,255,${0.02 + 0.03 * Math.random()})`; g.beginPath(); g.ellipse(Math.random() * 1024, Math.random() * 712, 60 + Math.random() * 140, 30 + Math.random() * 70, Math.random() * 3, 0, 7); g.fill() }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; scene.background = t; scene.children.filter((c) => c.isMesh).forEach((c) => (c.visible = false)); S.actors.length = 0
    const eye = new THREE.Vector3(0, 1.4, 6), a = S.add('david', { yaw: 0.05, scale: 1.12, y: 0.35 }); a.mode = 'stand'; a.mood('scared'); a.look = eye
    ;[[-0.75, -0.35, -0.5, 0.3, 1.04, 'joy'], [0.8, -0.5, -0.55, -0.3, 1, 'happy'], [-1.7, -0.6, -0.9, 0.45, 0.96, 'eager'], [1.75, -0.45, -1, -0.45, 1, 'joy']].forEach(([x, y, z, yaw, scale, m], i) => { const j = S.add('ostrich', { x, y, z, yaw, scale, mode: 'stand', glasses: i === 3 }); j.mood(m); j.look = eye })
    S.mood({ key: [-0.4, 0.7, 0.6], lit: [1.12, 1.06, 1], dark: [0.7, 0.62, 0.8], rim: [0.4, 0.4, 0.4] }, true); cam.position.set(0, 1.45, 6); cam.fov = 24; cam.aspect = 1024 / 712; cam.lookAt(0, 1.33, 0); cam.updateProjectionMatrix(); for (let i = 0; i < 90; i++) S.step(1 / 60); return r.domElement.toDataURL('image/png')
  }); await sharp(Buffer.from(d.split(',')[1], 'base64')).webp({ quality: 84 }).toFile('public/art/photo.webp'); await sharp('public/art/photo.webp').jpeg().toFile('.cache/shots/photo.jpg')
}
if (what === 'wide' || what === 'both' || what === 'worlds') { // ——— moments of the real game, played by the bot the checks use, without the buttons
  const { readFileSync } = await import('node:fs'), bot = readFileSync('Tools/bot.js', 'utf8')
  /** Runs from stop i until he is at x with his feet off the ground (or on it), or until the level is at its step o.step for o.wait ms, then stops the clock. */
  async function moment(i, x, w, h, s, o = {}) {
    const p = await open('', w, h, s); await p.waitForFunction(() => document.body.dataset.state === 'title', null, { timeout: 60000 }); await p.evaluate(bot); await p.evaluate(() => window.bot())
    await p.addStyleTag({ content: '#hud, #cap, #hint, #address, #fact, #pads, #end { display: none !important }' + (o.css ?? '') })
    await p.evaluate(({ i, birds }) => { window.botOn = true; document.querySelector('#title').style.display = 'none'; void G.start(i); if (birds) setTimeout(() => { G.count = birds; G.flock.grow(birds, G.r.x, 0) }, 1500) }, { i, birds: o.birds })
    if (o.step) { await p.waitForFunction((n) => G.level()?.step === n, o.step, { timeout: 60000, polling: 'raf' }); await p.waitForTimeout(o.wait) }
    await p.waitForFunction(({ x, air }) => { const L = G.level(); if (!L || G.r.x - L.x0 < x || (air !== undefined && (G.r.state === 'air') !== air)) return false; G.time = 0; return true }, { x, air: o.air }, { timeout: 60000, polling: 'raf' }); if (o.after) await p.evaluate(o.after); await p.waitForTimeout(500); const b = await p.screenshot({ type: 'png' }); await p.context().close(); return b
  }
  if (what !== 'worlds') {
    // the canyon at Yahoo: blue blazers on red rock. Closer than the game ever goes, and everybody at their loudest.
    const css = ` #title { display: block !important } #title p, #go { display: none !important } #title h1 { left: auto !important; right: 34px; top: 34px !important; text-align: right; transform: rotate(4deg) !important; font-size: 124px !important; line-height: .93 !important }`
    const after = async () => {
      const at = (f) => performance.getEntriesByType('resource').map((e) => e.name).filter((n) => n.includes(f)).at(-1), { view } = await import(at('/src/gfx.ts')), { fx } = await import(at('/src/fx.ts')), r = G.r; for (const [k, v] of Object.entries({ zoom: view.zoom * 0.64, x: r.x + 0.75, y: r.y - 0.6, rise: 0.03 })) Object.defineProperty(view, k, { get: () => v, set() {} })
      r.a.face('scream', 99); r.a.blinkT = 9; G.flock.birds.forEach((b, i) => { b.x += 0.45; b.a.face(['joy', 'eager', 'happy'][i % 3], 99); b.a.blinkT = 9 }); for (const [x, y] of [[-2.6, 3.6], [0.4, 3.1], [1.7, 2.2], [-1, 2.9], [2.6, 1.2]]) fx.burst('sheet', r.x + x, r.y + y - 0.6, 1, { spread: 0.1 }); G.time = 0.04
    }
    const og = await moment(3, +(process.argv[3] ?? 118), 1200, 630, 2, { birds: 26, css, air: true, after }); await sharp(og).resize(1200, 630).jpeg({ quality: 88, mozjpeg: true }).toFile('public/og.jpg'); await sharp(og).resize(2400, 1200, { fit: 'cover' }).jpeg({ quality: 82, mozjpeg: true }).toFile('.github/cover.jpg')
  }
  if (what === 'worlds') for (const [name, i, x, o] of [['zoom', 0, 31, { birds: 12 }], ['typeface', 1, 103, { birds: 15 }], ['houzz', 2, 52, { birds: 19 }], ['yahoo', 3, 80, { birds: 24 }], ['chocolabs', 4, 112, { birds: 15 }], ['dcard', 5, 38, { birds: 15 }], ['sparks', 6, 96, { birds: 19 }], ['edge', 7, 38, { step: 1, wait: 700 }], ['after', 8, 84, { birds: 15 }], ['email', 9, 38, { step: 8, wait: 600 }]]) { if (process.argv[3] && process.argv[3] !== name) continue; await sharp(await moment(i, x, 1000, 600, 1.6, o)).resize(1200, 720).jpeg({ quality: 80, mozjpeg: true }).toFile(`.github/${name}.jpg`); console.log(name) }
}
await b.close()
