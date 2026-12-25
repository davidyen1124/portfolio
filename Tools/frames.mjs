// The pictures in the ten photo frames of After hours: photographs of the projects themselves (.cache/ref/en), cut to the frame, every sign in
// them in English.  node Tools/frames.mjs [id …]     → public/art/p/<id>.webp
import { chromium } from 'playwright'
import { readFileSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
import { pathToFileURL } from 'node:url'
import sharp from 'sharp'
const W = 832, H = 537, only = process.argv.slice(2), dir = '.cache/ref/en/', files = readdirSync(dir)
const PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'
/** A patch in the picture's own pixels: x, y, w, h, what is on it. */
const at = (x, y, w, h, css, t = '') => `<div style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;${css}">${t}</div>`
const LED = 'background:#0d0f0e;color:#ffc93a;font:700 21px/1 \'Helvetica Neue\',Arial;', BLUE = 'background:#1f5fae;color:#fff;font:700 17px/1 \'Helvetica Neue\',Arial;'
const SIGN = 'background:#15120c;font:700 9px/1 \'Helvetica Neue\',Arial;gap:3px;'
const P = {
  mrt: [285, 55, 680, at(447, 57, 494, 118, LED + 'transform:skewY(-5.2deg);transform-origin:0 0;top:102px;height:122px;display:grid;grid-template-columns:96px 1fr 120px;grid-template-rows:1fr 1fr;align-items:center;column-gap:10px;', `<b style="background:#2f7fd0;color:#fff;padding:7px 9px;margin-left:9px;font-size:20px">BL 12</b><span style="color:#fff;font-size:24px">3 &nbsp;Exhibition Center</span><span>Departing</span><i style="font-style:normal;margin-left:12px">17:35</i><span style="color:#fff;font-size:24px">4 &nbsp;Dingpu</span><span>Arriving</span>`)
    + at(799, 205, 66, 40, BLUE + 'transform:skewY(-27deg);font-size:19px;', 'EXIT') + at(646, 269, 89, 19, SIGN + 'color:#ffc93a;font-size:8px;', '↑ Exit 2<b style="background:#d8262f;color:#fff;padding:1px 3px">R</b><span style="color:#fff">Red Line</span>') + at(290, 349, 62, 34, 'background:#f2c21c;color:#1d1a10;font:800 11px/1.1 Arial;text-align:center;', 'MIND<br>THE GAP')
    + at(669, 288, 64, 11, SIGN + 'color:#ffc93a;font-size:6.5px;', '<b style="background:#2f7fd0;color:#fff;padding:1px 2px">BL</b>Dingpu &nbsp;2 min') + at(682, 299, 36, 9, SIGN + 'color:#ffc93a;font-size:5px;', 'EXIT 2 →') + at(759, 289, 27, 28, SIGN + 'flex-direction:column;gap:2px;color:#ffc93a;font-size:6px;', '↖ Exits<i style="width:17px;height:2px;background:#ddd"></i><i style="width:17px;height:2px;background:#ddd"></i><i style="width:17px;height:2px;background:#ddd"></i>') + at(405, 338, 24, 28, 'background:#1f6cc9;color:#fff;font:700 10px/1.05 Arial;text-align:center;transform:skewY(4deg);', 'CAR<br>3') + at(837, 288, 13, 14, 'background:#fbe860;') + at(852, 307, 7, 13, 'background:#f6de55;') + at(527, 273, 28, 12, 'background:#10151c;')],
  flop: [118, 0, 974, at(391, 9, 294, 65, LED + 'font-size:27px;', 'NEXT: TAIPEI MAIN') + at(490, 118.5, 34, 19, LED + 'color:#37d08c;font-size:9px;', 'NEXT') + at(523, 118.5, 14, 4.2, LED) + at(558, 118.5, 23, 19, LED + 'font-size:9px;', 'MAIN') + at(580.5, 121, 31, 16, 'background:#2a6fc4;color:#fff;font:700 9px/1 Arial;', 'BLUE') + at(207, 143, 90, 41, 'background:#fff;color:#1c4f9f;font:800 16px/1 Arial;text-align:center;', 'PRIORITY<br>SEAT') + at(438, 175, 19, 16.5, 'background:#1c4497;color:#fff;font:700 7px/1 Arial;', 'SEAT') + at(421, 175, 17.5, 16.5, 'background:#1c4497;')],
  bus: [86, 85, 754, at(503, 228, 78, 21, LED + 'font-size:13px;color:#d7e64a;', 'Taipei Main') + at(298, 510, 31, 13, 'background:#efb404;') + at(319, 510, 10, 37, 'background:#e2a800;') + at(733, 510, 20, 13, 'background:#efb404;') + at(727, 510, 7, 34, 'background:#e2a800;') + at(661, 413, 13, 9, 'background:#efb404;') + at(164, 455, 15, 31, 'background:#d5d5d8;') + at(241, 521, 23, 48, 'background:#a9acb1;')],
  rave: [345, 252, 772, ''],
  rice: [1030, 118, 960, at(1669, 190, 126, 186, 'background:#fbf1d8;color:#d8352a;font:900 78px/.9 \'Arial Black\',Arial;flex-direction:column;border:3px solid #2a1a14;', '<b style="background:#d8352a;color:#fff;font:800 25px/1.5 Arial;width:100%;text-align:center">DEC</b>22<i style="font:800 17px/1.6 Arial;color:#2a1a14">SOUP DAY</i>')],
  pig: [0, 0, 2000, at(210, 330, 640, 470, 'color:#1d3f91;font:700 172px/.92 Puff;text-align:center;white-space:normal;transform:rotate(-3deg)', 'Blue Ribbon Pig')],
  egg: [0, 0, 2000, ''], cake: [0, 16, 1536, ''], bar: [], momo: [],
}
const b = await chromium.launch({ headless: true, executablePath: SHELL }), page = await b.newPage({ viewport: { width: W, height: H } }), font = readFileSync('node_modules/@fontsource-variable/dynapuff/files/' + readdirSync('node_modules/@fontsource-variable/dynapuff/files').find((f) => /latin-wght-normal/.test(f) && !/ext/.test(f))).toString('base64')
for (const [id, spec] of Object.entries(P)) {
  if (only.length && !only.includes(id)) continue
  const f = dir + files.find((n) => n.startsWith(id + '.')), m = await sharp(f).metadata(), w0 = Math.min(m.width, m.height * (W / H)), [x, y, w, over] = spec.length ? spec : [(m.width - w0) / 2, 0, w0, ''], k = W / w
  await page.goto(pathToFileURL(process.cwd() + '/').href).catch(() => {})
  await page.setContent(`<style>@font-face{font-family:Puff;src:url(data:font/woff2;base64,${font});font-weight:400 700}body{margin:0;overflow:hidden;background:#000}main{position:absolute;left:0;top:0;transform-origin:0 0;transform:scale(${k}) translate(${-x}px,${-y}px)}main div{position:absolute;box-sizing:border-box;display:flex;align-items:center;justify-content:center;white-space:nowrap}main .p{white-space:normal}</style><main><img src="data:image/${m.format};base64,${readFileSync(f).toString('base64')}">${over}</main>`)
  await page.evaluate(async () => { await document.fonts.load('700 100px Puff'); await document.fonts.ready; for (const i of document.images) await i.decode() })
  const r = await sharp(await page.screenshot({ type: 'png' })).webp({ quality: 82 }).toFile(`public/art/p/${id}.webp`); console.log(id, (r.size / 1024) | 0, 'KB')
}
await b.close()
