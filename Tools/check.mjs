// Plays the built page: node Tools/check.mjs [url]      (npm run build && npm run preview first; default http://127.0.0.1:5331/)
// Four silent browsers at once walk, hop and quack from the desk to the far end and over the fast forward: a laptop, the inside of a folding phone, and a
// phone both ways up. Fails on any error, any missing file, a room nobody gets to, a résumé that stays empty, a button too small for a thumb, or a
// caption that lies on the buttons or on the shelf where the duck walks. A bit more than a minute.
import { chromium } from 'playwright'
import { readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const url = process.argv[2] ?? 'http://127.0.0.1:5331/', PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'
const ROOMS = ['Zoom', 'Typeface', 'Houzz', 'Yahoo', 'CHOCOLABS', 'Dcard', 'Sparks Lab', 'After hours']
const b = await chromium.launch({ headless: true, executablePath: SHELL, args: ['--use-angle=metal', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--enable-gpu', '--ignore-gpu-blocklist'] })
const bad = (await Promise.all([[1512, 826], [951, 537, 1], [402, 712, 1], [874, 340, 1]].map(async ([w, h, touch]) => {
  const p = await (await b.newContext({ viewport: { width: w, height: h }, hasTouch: !!touch, isMobile: !!touch })).newPage(), errs = new Set(), seen = new Set()
  p.on('pageerror', (e) => errs.add(e.message)); p.on('console', (m) => m.type() === 'error' && errs.add(m.text())); p.on('response', (r) => r.status() >= 400 && errs.add(`${r.status()} ${r.url()}`))
  await p.goto(url); await p.waitForFunction(() => !document.body.classList.contains('loading'), null, { timeout: 30000 }); await p.click('#go')
  await p.keyboard.down('ArrowRight')
  const end = Date.now() + 110000, small = new Set(); let n = 0, lines = 0
  while (Date.now() < end && !seen.has('After hours')) {
    await p.waitForTimeout(450); if (++n % 2) await p.keyboard.press('x'); else if (n % 3 === 0) await p.keyboard.press('Space')
    const s = await p.evaluate(() => {
      const box = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] }, cap = document.querySelector('#caption p.in'), said = !!cap, words = cap ? [...cap.children].map(box) : []
      const btn = [...document.querySelectorAll('#home, #paper, #sound, #pads button')].filter((e) => e.offsetParent !== null || getComputedStyle(e).position === 'fixed').map((e) => [e.id || e.dataset.pad, ...box(e)]).filter((r) => r[3] - r[1])
      return { title: document.querySelector('#title').textContent, said, words, btn }
    })
    for (const r of ROOMS) if (s.title.startsWith(r)) seen.add(r)
    for (const [id, l, t, r, m] of s.btn) { if (Math.min(r - l, m - t) < 48) small.add(`${id} is ${Math.round(r - l)}×${Math.round(m - t)}`); if (s.said) for (const q of s.words) if (q[0] < r - 2 && q[2] > l + 2 && q[1] < m - 2 && q[3] > t + 2) small.add(`the caption lies on ${id}`) }
    if (s.said) { lines++; for (const q of s.words) if (q[0] < -1 || q[2] > w + 1 || q[3] > h + 1) small.add('the caption runs off the screen') }
  }
  await p.keyboard.up('ArrowRight')
  const c = parseInt(await p.textContent('#count')), missing = ROOMS.filter((y) => !seen.has(y))
  small.forEach((e) => errs.add(e)); if (missing.length) errs.add('never got to ' + missing.join(', ')); if (c < 14) errs.add(`only ${c} things found`); if (lines < 12) errs.add(`only ${lines} captions seen`)
  console.log(`${w}×${h}: ${c} found, ${seen.size} rooms, ${lines} captions${errs.size ? '\n  ' + [...errs].join('\n  ') : ', no errors'}`); return errs.size
}))).some(Boolean)
await b.close(); process.exit(bad ? 1 : 0)
