// What is said and what makes a noise in a whole round, and does it really start? Played by the bot at normal speed, silently, with an iPhone's rule: no sound before a tap.
//   node Tools/hear.mjs 402x712t [ms per download] [stop on the map, -1 = the button] [seconds] [http://127.0.0.1:5330/]      needs the dev server; a whole round takes 5½ minutes, three stops at once are fine
import { chromium } from 'playwright'
import { readFileSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
const [size, net = '0', from = '-1', secs = '400', base = 'http://127.0.0.1:5330/'] = process.argv.slice(2), t = size.endsWith('t'), [w, h] = size.split('x').map(parseFloat)
const PW = homedir() + '/Library/Caches/ms-playwright/', d = readdirSync(PW).filter((x) => x.startsWith('chromium_headless_shell')).sort().at(-1)
const b = await chromium.launch({ headless: true, executablePath: `${PW}${d}/chrome-headless-shell-mac-arm64/chrome-headless-shell`, args: ['--use-angle=metal', '--mute-audio', '--enable-gpu', '--ignore-gpu-blocklist'] })
const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: t, isMobile: t, deviceScaleFactor: 1 }), bad = new Set()
await c.addInitScript(() => { const A = window.AudioContext; let yes = false; window.T0 = 0; window.src = []
  for (const k of ['touchend', 'click', 'keydown']) window.addEventListener(k, (e) => { if (e.isTrusted) yes = true }, true)
  window.AudioContext = class extends A { constructor(o) { super(o); super.suspend() } resume() { return yes ? (this.k ??= new Promise((r) => setTimeout(r, 250))).then(() => super.resume()) : new Promise(() => {}) } }
  const P = AudioBufferSourceNode.prototype, st = P.start, sp = P.stop
  P.start = function (...a) { this.at = performance.now(); src.push(this); window.onStart?.(this); return st.apply(this, a) }
  P.stop = function (...a) { if (!a[0]) this.cut ??= performance.now(); return sp.apply(this, a) } })
const p = await c.newPage(); p.on('pageerror', (e) => bad.add('PAGE ' + e.message.slice(0, 300))); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && bad.add(m.type() + ' ' + m.text().slice(0, 300))); p.on('response', (r) => r.status() >= 400 && bad.add(r.status() + ' ' + r.url()))
if (+net) await p.route('**/audio/**', async (r) => { await new Promise((k) => setTimeout(k, +net)); await r.continue().catch(() => {}) })
const js = (f, ...a) => p.evaluate(f, ...a); await p.goto(base); await p.waitForFunction(() => document.body.dataset.state === 'title', null, { timeout: 60000 }); await js(readFileSync('Tools/bot.js', 'utf8')); await js(() => window.bot())
await js(async () => {
  const at = (f) => performance.getEntriesByType('resource').map((e) => e.name).filter((x) => x.includes(f)).at(-1), { sound } = await import(at('/src/sound.ts')), { view } = await import(at('/src/gfx.ts')), V = (await import(at('/src/voices.json'))).default; window.S = sound
  const where = () => (window.G?.level()?.constructor.name ?? document.body.dataset.state) + ' ' + Math.round((G.r.x - (G.level()?.x0 ?? 0)))
  const key = (s) => { for (const [k, v] of sound.bufs) if (v === s.buffer) return k; return '?' }
  window.hits = {}; window.lines = []; window.asked = {}; window.over = []; window.music = []; let cur = null
  window.onStart = (s) => { const k = (s.k = key(s)); if (k.startsWith('s/')) { const n = k.slice(2).replace(/\d+$/, ''); (hits[n] ??= { n: 0, played: 0, far: 0, first: where() }).played++ } if (k.startsWith('m/')) music.push(k.slice(2) + ' at ' + where()) ; if (k.startsWith('v/') && cur && k === 'v/' + cur.id && !cur.s) { cur.s = s; cur.wait = Math.round(performance.now() - cur.t) } }
  const hit = sound.hit.bind(sound); sound.hit = (n, o = {}, late) => { const q = (hits[n.replace(/\d+$/, '')] ??= { n: 0, played: 0, far: 0, first: where() }); q.n++; if (!sound.heard) q.mute = (q.mute ?? 0) + 1; if (Math.abs((o.x ?? view.x) - view.x) / (view.w / 2 + 0.01) > 2.4) { q.far++; q.farAt ??= where() + ' d ' + ((o.x - view.x) / (view.w / 2)).toFixed(1) } return hit(n, o, late) }
  const say = sound.say.bind(sound); sound.say = (id, o) => { { const q = (asked[id] ??= { n: 0, said: 0, at: where() }); q.n++; if (sound.speaking) q.while = sound.speaking.id + (sound.queue.length ? '+' + sound.queue.map((x) => x.l.id) : '') } return say(id, o) }
  const speak = sound.speak.bind(sound); sound.speak = (l, d) => { cur = { id: l.id, who: l.who, t: performance.now(), at: where(), heard: sound.heard, words: V[l.id]?.w.at(-1)?.[1] ?? 0, d: V[l.id]?.d ?? 0, file: !!V[l.id] }; lines.push(cur); (asked[l.id] ??= { n: 0, said: 0, at: where() }).said++; return speak(l, d) }
  window.slow = []; let l = performance.now(); const f = () => { requestAnimationFrame(f); const n = performance.now(); if (n - l > 60) slow.push(Math.round(n - l) + ' ' + where()); l = n }; f()
})
await p.waitForTimeout(500); await js(() => { window.botOn = true })
if (+from < 0) { const at = await js(() => { const r = document.querySelector('#go').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }); t ? await p.touchscreen.tap(...at) : await p.mouse.click(...at) }
else { await p.click('#b-map'); await p.locator('#map li button').nth(+from).click() }
const start = Date.now(); while (Date.now() - start < +secs * 1000) { await p.waitForTimeout(1000); if ((await js(() => document.body.dataset.state)) === 'end') { await p.waitForTimeout(9000); break } }
const R = await js(() => ({ pages: G.got.size, state: document.body.dataset.state, icon: document.querySelector('#b-sound').getAttribute('aria-pressed'), music, slow, lines: lines.map((l) => ({ ...l, s: undefined, voice: !!l.s, cut: l.s?.cut ? (l.s.cut - l.s.at) / 1000 : 0 })), hits, asked }))
const L = [`${size} net ${net}: ${R.state}, pages ${R.pages}, icon ${R.icon}, ${Math.round((Date.now() - start) / 1000)} s, lines said ${R.lines.length}`, 'music: ' + R.music.join(' · '), 'stalls > 60 ms: ' + R.slow.join(' · '),
  'NO VOICE: ' + R.lines.filter((l) => !l.voice).map((l) => `${l.id} (${l.at}${l.heard ? '' : ', sound off'}${l.file ? '' : ', no file'})`).join(' · '),
  'CUT before the last word: ' + R.lines.filter((l) => l.cut && l.cut < l.words - 0.05).map((l) => `${l.id} at ${l.cut.toFixed(2)} of ${l.words} (${l.at}, next ${R.lines[R.lines.indexOf(l) + 1]?.id})`).join(' · '),
  'voice late > 150 ms: ' + R.lines.filter((l) => l.wait > 150).map((l) => `${l.id} ${l.wait}`).join(' · '),
  'asked, never said: ' + Object.entries(R.asked).filter(([, a]) => !a.said).map(([k, a]) => `${k} (${a.at}, while ${a.while})`).join(' · '),
  'noises never heard: ' + Object.entries(R.hits).filter(([, q]) => q.n && !q.played).map(([k, q]) => `${k} ×${q.n} (${q.first}, far ${q.far} ${q.farAt ?? ''}${q.mute ? ', off ' + q.mute : ''})`).join(' · '),
  'noises heard: ' + Object.entries(R.hits).filter(([, q]) => q.played).map(([k, q]) => `${k} ${q.played}/${q.n}`).join(' '), 'errors: ' + ([...bad].join(' | ') || 'none')]
console.log(L.join('\n')); await b.close()
