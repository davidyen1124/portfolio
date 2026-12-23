// The link preview, the tab icon, the home-screen icon and the README's cover: the game's own ducks, posed and photographed. Needs `npm run dev`.
//   node Tools/cover.mjs [port]     → public/og.jpg, favicon.ico, favicon.png, apple-touch-icon.png, .github/cover.jpg
// Previews and icons are cached for weeks by everybody who has seen them: raise the ?v= in Tools/page.mjs when they change.
import { chromium } from 'playwright'
import { readdirSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import sharp from 'sharp'
const PW = homedir() + '/Library/Caches/ms-playwright/', SHELL = PW + readdirSync(PW).filter((d) => d.startsWith('chromium_headless_shell')).sort().at(-1) + '/chrome-headless-shell-mac-arm64/chrome-headless-shell'
const b = await chromium.launch({ headless: true, executablePath: SHELL, args: ['--use-angle=metal', '--mute-audio', '--enable-gpu', '--ignore-gpu-blocklist'] })
const p = await (await b.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 2 })).newPage()
await p.goto(`http://127.0.0.1:${process.argv[2] ?? 5330}/`); await p.waitForFunction(() => !document.body.classList.contains('loading')); await p.waitForTimeout(1500)
await p.evaluate(async () => { const at = (f) => import(performance.getEntriesByType('resource').map((r) => r.name).find((n) => new URL(n).pathname === f)); const [d, g, f, w] = await Promise.all(['/src/duck.ts', '/src/gfx.ts', '/src/babies.ts', '/src/phys.ts'].map(at)); window.Q = { duck: d.duck, babies: f.babies, things: w.things, ...g } })
const photo = async (pose, k) => Buffer.from((await p.evaluate(pose, k)).split(',')[1], 'base64')

// ——— the family in front of the name. A baby: which one (that is its color), x, y, z, size, turn, roll, pitch
const family = () => {
  const { duck, babies, scene, camera, renderer, things } = Q, D = duck.root, V = D.position.constructor, M = babies.mesh.matrix.constructor, QT = D.quaternion.constructor, E = D.rotation.constructor
  const c = camera.clone(); c.aspect = 1200 / 630; c.fov = 34; c.near = 0.3; c.position.set(8.15, 1.75, 11.0); c.lookAt(7.78, 2.72, 0); c.updateProjectionMatrix()
  scene.traverse((o) => { if (o.material?.colorWrite === false) o.visible = false })      // without the window's bars
  const hero = [11.05, 0, 2.5, 2.05]
  D.position.set(hero[0], hero[1], hero[2]); D.scale.setScalar(hero[3]); D.rotation.set(0, 0, -0.05); duck.holder.rotation.set(0, -0.62, 0); D.updateMatrixWorld(true)
  const mesh = babies.mesh; mesh.count = babies.max; mesh.visible = true
  const put = (i, x, y, z, s, yaw, roll = 0, pitch = 0) => mesh.setMatrixAt(i, new M().compose(new V(x, y, z), new QT().setFromEuler(new E(pitch, yaw, roll, 'YXZ')), new V(s, s, s)))
  for (let i = 0; i < mesh.count; i++) put(i, 0, -50, 0, 0.001, 0)
  const H = hero[0]
  const L = [
    [0, H + 0.14, 2.24, 2.5, 1.45, -0.7, 0], [5, H + 0.06, 3.02, 2.55, 1.3, -0.4, 0.1], [3, H + 0.15, 3.72, 2.55, 1.2, -0.9, -0.12], [2, H + 0.02, 4.36, 2.55, 1.1, -0.5, 0.2],
    // on the letters
    [1, 5.7, 3.36, -1.9, 1.35, 0.7, 0.08], [7, 6.75, 3.36, -1.9, 1.35, -0.5, 0], [10, 7.72, 3.36, -1.9, 1.3, 0.4, 0.1],
    // up in the air
    [6, 6.5, 5.0, 0.4, 1.5, 0.7, 0.5, 0.3], [23, 8.75, 4.95, 0.4, 1.6, -0.6, 0.6, -0.3], [17, 5.0, 4.3, 0.6, 1.2, 0.9, -0.8, 0.4], [13, 7.65, 4.55, 0.9, 1.25, 1.0, 1.4, 0.2], [21, 9.7, 4.35, -0.6, 1.45, 0.9, -0.5, 0.2],
    // running, and hanging on to the letters
    [8, 3.6, 0, 0.6, 1.5, 0.8, 0], [4, 4.75, 0.3, 1.9, 1.35, 0.9, 0.2], [19, 6.2, 0, 2.4, 1.2, 0.8, -0.05], [22, 7.45, 0.12, 2.5, 1.2, 0.8, 0.16], [15, 9.0, 3.6, -1.9, 1.3, 0.9, -0.2, 0], [9, 10.5, 0, -0.9, 1.4, -0.5, 0],
    // into the lens
    [12, 6.05, 0.46, 6.4, 1.3, 0.5, -0.25, 0.1],
  ]
  for (const [i, x, y, z, s, yaw, r, q] of L) put(i, x, y, z, s, yaw, r ?? 0, q ?? 0)
  mesh.instanceMatrix.needsUpdate = true
  // the last D and the N have had enough
  const l = [...things].filter((t) => /^w_name/.test(t.name)); const N = l[l.length - 1], I = l[4]; if (N) { N.group.position.x += 0.12; N.group.rotation.set(0.05, -0.12, -0.17) } if (I) { I.group.position.x += 0.1; I.group.position.y += 0.16; I.group.rotation.set(0, 0, -0.2) }
  Q.key.color.set('#eaf4ff'); Q.key.intensity *= 1.22; scene.traverse((o) => { if (o.material?.name === 'rubber_duck_toy') { o.material.envMapIntensity = 0.55 } })
  renderer.render(scene, c); return renderer.domElement.toDataURL('image/png')
}
const wide = await photo(family)
await sharp(wide).resize(1200, 630).jpeg({ quality: 88, mozjpeg: true }).toFile('public/og.jpg')
await sharp(wide).resize(2400, 1200, { fit: 'cover' }).jpeg({ quality: 84, mozjpeg: true }).toFile('.github/cover.jpg')

// ——— one duck on blue: its face for a tab, with a passenger where there is room
const portrait = (k) => {
  const { duck, babies, scene, camera, renderer } = Q, D = duck.root, V = D.position.constructor, M = babies.mesh.matrix.constructor, QT = D.quaternion.constructor, E = D.rotation.constructor, mesh = babies.mesh
  D.position.set(100, 0, 0); D.scale.setScalar(1); D.rotation.set(0, 0, 0); duck.holder.rotation.set(0, 0.42, 0)
  const keep = new Set([mesh]); D.traverse((o) => keep.add(o)); for (let o = D; o; o = o.parent) keep.add(o)
  scene.traverse((o) => { if ((o.isMesh || o.isPoints) && !keep.has(o)) o.visible = false })
  mesh.count = babies.max; mesh.visible = true
  const put = (i, x, y, z, s, yaw, roll) => mesh.setMatrixAt(i, new M().compose(new V(x, y, z), new QT().setFromEuler(new E(0, yaw, roll, 'YXZ')), new V(s, s, s)))
  for (let i = 0; i < mesh.count; i++) put(i, 0, -50, 0, 0.001, 0, 0); if (k) put(3, 100.0, 1.1, 0.02, 0.86, 0.7, 0.12); mesh.instanceMatrix.needsUpdate = true
  Q.key.color.set('#f4f8ff'); Q.key.intensity = 3.6; scene.traverse((o) => { if (o.material?.name === 'rubber_duck_toy' && !o.isInstancedMesh) { o.material.color.setRGB(1.12, 1.3, 0.75); o.material.envMapIntensity = 0.7 } }); Q.key.position.set(99.4, 6, 6); Q.key.target.position.set(100, 0.5, 0); Q.key.target.updateMatrixWorld()
  const c = camera.clone(); c.aspect = 1; c.near = 0.5; c.fov = k ? 12.2 : 7.6; c.position.set(100.3, 1.2, 7.2); c.lookAt(k ? 100.05 : 100.09, k ? 0.86 : 0.78, 0); c.updateProjectionMatrix()
  renderer.setClearColor('#1163dd', 1); renderer.toneMappingExposure = 1.12; renderer.render(scene, c); return renderer.domElement.toDataURL('image/png')
}
await p.setViewportSize({ width: 512, height: 512 }); await p.waitForTimeout(500)
const face = await photo(portrait, 0), two = await photo(portrait, 1)
const round = async (n) => sharp(await sharp(face).resize(n, n, { kernel: 'lanczos3' }).toBuffer()).composite([{ input: Buffer.from(`<svg width="${n}" height="${n}"><rect width="${n}" height="${n}" rx="${n * 0.22}"/></svg>`), blend: 'dest-in' }]).png({ compressionLevel: 9 }).toBuffer()
writeFileSync('public/favicon.png', await round(96))
await sharp(two).resize(180, 180).removeAlpha().png({ compressionLevel: 9 }).toFile('public/apple-touch-icon.png')      // the phone rounds it
// an .ico is a list of PNGs
const sizes = [16, 32, 48], pics = await Promise.all(sizes.map(round)), head = Buffer.alloc(6 + 16 * sizes.length); head.writeUInt16LE(1, 2); head.writeUInt16LE(sizes.length, 4)
let at = head.length; pics.forEach((q, i) => { const o = 6 + 16 * i; head[o] = head[o + 1] = sizes[i]; head.writeUInt16LE(1, o + 4); head.writeUInt16LE(32, o + 6); head.writeUInt32LE(q.length, o + 8); head.writeUInt32LE(at, o + 12); at += q.length })
writeFileSync('public/favicon.ico', Buffer.concat([head, ...pics]))
await b.close()
