// Photographs a few drawn animals for the crowds: public/art/crowd.webp (8 × 2 cells of 256 × 512). Needs the dev server.
import { chromium } from 'playwright'
import { readdirSync } from 'node:fs'
import { homedir } from 'node:os'
import sharp from 'sharp'
const PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'
const b = await chromium.launch({ headless: true, executablePath: SHELL, args: ['--use-angle=metal', '--mute-audio'] }), p = await b.newPage({ viewport: { width: 512, height: 1024 } })
await p.goto('http://127.0.0.1:5330/Tools/cast.html?clear'); await p.waitForFunction(() => document.title === 'ready')
const cells = await p.evaluate(() => {
  const S = window.S, out = [], T = S.THREE; S.scene.background = null; S.scene.children.forEach((c) => c.type === 'Mesh' && (c.visible = false)); S.mood({ key: [-0.35, 0.85, 0.55], lit: [1, 1, 1], dark: [0.72, 0.64, 0.8] })
  const take = (kind, o, face, w, look, n = 40) => { S.actors.length = 0; const a = S.add(kind, o); a.look = new T.Vector3(...look); a.mood(face); S.step(1 / 60, n); const cam = new T.OrthographicCamera(-w / 2, w / 2, w * 2 - 0.05, -0.05, 0.1, 40); cam.position.set(0, 0, 14); a.x = 0; S.step(1 / 60, 1); S.r.render(S.scene, cam); out.push(S.r.domElement.toDataURL('image/png')) }
  const J = 1.72
  take('ostrich', { mode: 'stand', yaw: 0.3 }, 'eager', J, [2, 2.3, 12]); take('ostrich', { mode: 'stand', yaw: -0.2, hold: 'R' }, 'joy', J, [0, 2.4, 12]); take('ostrich', { mode: 'dance', yaw: 0.15 }, 'joy', J, [1, 2.4, 12], 52); take('ostrich', { mode: 'stand', yaw: 0.6, glasses: true }, 'happy', J, [5, 2, 12]); take('ostrich', { mode: 'dance', yaw: -0.4 }, 'eager', J, [-3, 2.4, 12], 71); take('ostrich', { mode: 'stand', yaw: 0.45 }, 'o', J, [3, 3, 12])
  const O = 0.8; const from = out.length
  take('owl', { mode: 'stand', yaw: 0.2, hold: 'R' }, 'calm', O, [1, 0.6, 12]); take('owl', { mode: 'stand', yaw: -0.25 }, 'shock', O, [-2, 1, 12]); take('owl', { mode: 'dance', yaw: 0 }, 'joy', O, [0, 1, 12], 50); take('owl', { mode: 'stand', yaw: 0.3 }, 'sleepy', O, [2, 0.4, 12])
  take('frog', { mode: 'dance', yaw: 0.15, glasses: true }, 'joy', 0.96, [1, 1, 12], 50); take('frog', { mode: 'dance', yaw: -0.2, glasses: true }, 'happy', 0.96, [-1, 1, 12], 73); take('frog', { mode: 'dance', yaw: 0.3, glasses: true }, 'smug', 0.96, [2, 1, 12], 61); take('frog', { mode: 'stand', yaw: 0, glasses: true }, 'scream', 0.96, [0, 1, 12]); void from
  return out
})
const at = [0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 14, 15], W = 192, H = 384
const parts = await Promise.all(cells.map(async (c, i) => ({ input: await sharp(Buffer.from(c.split(',')[1], 'base64')).resize(W, H, { fit: 'fill' }).png().toBuffer(), left: (at[i] % 8) * W, top: Math.floor(at[i] / 8) * H })))
await sharp({ create: { width: W * 8, height: H * 2, channels: 4, background: { r: 27, g: 24, b: 32, alpha: 0 } } }).composite(parts).webp({ quality: 86, alphaQuality: 90 }).toFile('public/art/crowd.webp')
await sharp('public/art/crowd.webp').flatten({ background: '#7fa3b5' }).jpeg().toFile('.cache/shots/crowd.jpg'); await b.close()
