// The link preview, the tab icon and the README's cover, photographed in the game itself. Needs `npm run dev`.
//   node Tools/cover.mjs      → public/og.jpg, public/favicon.png, public/apple-touch-icon.png, .github/cover.jpg
import { chromium } from 'playwright'
import { readdirSync } from 'node:fs'
import { homedir } from 'node:os'
import sharp from 'sharp'
const PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'
const b = await chromium.launch({ headless: true, executablePath: SHELL, args: ['--use-angle=metal', '--mute-audio', '--enable-gpu', '--ignore-gpu-blocklist'] })
async function page(width, height, scale) {
  const p = await (await b.newContext({ viewport: { width, height }, deviceScaleFactor: scale })).newPage()
  await p.goto('http://127.0.0.1:5330/'); await p.waitForFunction(() => !document.body.classList.contains('loading'))
  await p.addStyleTag({ content: 'body > *:not(#stage) { display: none !important }' })
  await p.evaluate(async () => { const at = (f) => import(performance.getEntriesByType('resource').map((r) => r.name).find((n) => new URL(n).pathname === f)); const [d, g] = await Promise.all(['/src/duck.ts', '/src/gfx.ts'].map(at)); window.Q = { duck: d.duck, ...g } })
  return p
}
const shot = async (p) => sharp(await p.screenshot({ type: 'png' }))
await Promise.all([
  (async () => { const p = await page(1280, 672, 2); await p.waitForTimeout(1200)
    // the family: a few on its head, the rest on their way
    const more = (n, x, y, z, v) => p.evaluate(async (a) => (await import(performance.getEntriesByType('resource').map((r) => r.name).find((n) => new URL(n).pathname === '/src/babies.ts'))).babies.burst(...a), [n, x, y, z, v])
    await more(9, 3.4, 1, 0.3, 4); await p.waitForTimeout(3800); await more(9, 5.2, 1.6, 0.6, 9); await p.waitForTimeout(420); const im = await (await shot(p)).toBuffer(); await sharp(im).resize(1200, 630, { fit: 'cover' }).jpeg({ quality: 86, mozjpeg: true }).toFile('public/og.jpg'); await sharp(im).resize(2560, 1280, { fit: 'cover' }).jpeg({ quality: 84, mozjpeg: true }).toFile('.github/cover.jpg') })(),
  (async () => {
    const p = await page(512, 512, 1); await p.waitForTimeout(1500)
    // only the duck, in front of a wall of Dcard blue
    const png = await p.evaluate(() => {
      const { duck, scene, camera, renderer } = Q, hidden = []
      const keep = new Set(); duck.root.traverse((o) => keep.add(o)); for (let o = duck.root; o; o = o.parent) keep.add(o)
      scene.traverse((o) => { if ((o.isMesh || o.isPoints || o.isLine) && !keep.has(o) && o.visible) { hidden.push(o); o.visible = false } })
      const c = camera.clone(), P = duck.root.position; scene.background = null
      renderer.setClearColor('#1d63b8', 1); c.aspect = 1; c.fov = 8.6; c.near = 1; c.position.set(P.x + 2.6, P.y + 1.5, P.z + 8.4); c.lookAt(P.x + 0.03, P.y + 0.57, P.z); c.updateProjectionMatrix()
      renderer.render(scene, c); return renderer.domElement.toDataURL('image/png')
    })
    const im = Buffer.from(png.split(',')[1], 'base64'); await sharp(im).resize(180, 180).png({ compressionLevel: 9 }).toFile('public/apple-touch-icon.png')
    const r = 21, mask = Buffer.from(`<svg width="96" height="96"><rect width="96" height="96" rx="${r}"/></svg>`); await sharp(await sharp(im).resize(96, 96).toBuffer()).composite([{ input: mask, blend: 'dest-in' }]).png().toFile('public/favicon.png'); await sharp(im).toFile('.cache/shots/icon.png')
  })(),
])
await b.close()
