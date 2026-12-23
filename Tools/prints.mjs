// art/raw/<name>.png → public/p/<name>.webp at the size the shelf ever shows it
import { mkdirSync, readdirSync } from 'node:fs'
import sharp from 'sharp'
mkdirSync('public/p', { recursive: true })
const W = { boss: 720, band: 640, noodles: 640, night: 900, garden: 900, pebbles: 768 }
for (const f of readdirSync('art/raw').filter((f) => f.endsWith('.png'))) {
  const n = f.slice(0, -4), w = W[n] ?? 640
  const r = await sharp('art/raw/' + f).resize({ width: w }).webp({ quality: 84, effort: 6 }).toFile(`public/p/${n}.webp`)
  console.log(n, `${r.width}×${r.height}`, Math.round(r.size / 1024), 'kB')
}
