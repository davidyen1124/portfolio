// Plays the built page: node Tools/check.mjs [url]      (npm run build && npm run preview first; default http://127.0.0.1:5331/)
// Four silent browsers at once walk and quack from the desk to the far end, over the fast forward, on a laptop, a small laptop window and a phone both
// ways up. Fails on any error, any missing file, a duck that stops getting anywhere, or a résumé that stays empty. About a minute.
import { chromium } from 'playwright'
import { readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const url = process.argv[2] ?? 'http://127.0.0.1:5331/', PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'
const YEARS = ['2026', '2025 → now', '2023 → 2025', '2021 → 2023', '2017 → 2021', '2014 → 2015', '2013 → 2015', '2012 → 2015', 'after hours']
const b = await chromium.launch({ headless: true, executablePath: SHELL, args: ['--use-angle=metal', '--mute-audio', '--autoplay-policy=no-user-gesture-required', '--enable-gpu', '--ignore-gpu-blocklist'] })
const bad = (await Promise.all([[1512, 826], [1024, 640], [402, 712], [874, 340]].map(async ([w, h]) => {
  const touch = w < 700 || h < 430, p = await (await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch })).newPage(), errs = new Set(), seen = []
  p.on('pageerror', (e) => errs.add(e.message)); p.on('console', (m) => m.type() === 'error' && errs.add(m.text())); p.on('response', (r) => r.status() >= 400 && errs.add(`${r.status()} ${r.url()}`))
  await p.goto(url); await p.waitForFunction(() => !document.body.classList.contains('loading'), null, { timeout: 30000 }); await p.click('#go')
  await p.keyboard.down('ArrowRight')
  const end = Date.now() + 75000
  while (Date.now() < end && seen.at(-1) !== 'after hours') {
    await p.waitForTimeout(700); await p.keyboard.press('x')
    const y = (await p.textContent('#year')).trim(); if (seen.at(-1) !== y) seen.push(y)
  }
  await p.keyboard.up('ArrowRight')
  const n = parseInt(await p.textContent('#count')), missing = YEARS.filter((y) => !seen.includes(y))
  if (missing.length) errs.add('never got to ' + missing.join(', ')); if (n < 18) errs.add(`only ${n} things found`)
  console.log(`${w}×${h}: ${n} found, ${seen.length} rooms${errs.size ? '\n  ' + [...errs].join('\n  ') : ', no errors'}`); return errs.size
}))).some(Boolean)
await b.close(); process.exit(bad ? 1 : 0)
