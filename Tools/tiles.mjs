// The rooms' tiling surfaces: Tools/neutral.py's colour, blender/build/pht/<id>/1k's normals → public/t/<id>_{c,n,r}.ktx2 (ETC1S). src/tiles.json: each one's average linear colour.
import { execFile } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { promisify } from 'node:util'
import sharp from 'sharp'
const run = promisify(execFile); mkdirSync('public/t', { recursive: true }); mkdirSync('.cache/t', { recursive: true })
const rooms = JSON.parse(readFileSync('src/rooms.json')), means = JSON.parse(readFileSync('.cache/t/means.json'))
const ids = [...new Set([...rooms.flatMap((r) => Object.values(r.mat).map((m) => m[0]))])], q = ids.flatMap((id) => [['c', 'diff'], ['n', 'nor'], ['r', 'arm']].map((k) => [id, ...k])); let kb = 0
await Promise.all(Array.from({ length: 5 }, async () => { for (let j; (j = q.shift());) {
  const [id, k, f] = j, src = k === 'c' ? `.cache/t/${id}_c.png` : `blender/build/pht/${id}/1k/${f}.jpg`, out = `public/t/${id}_${k}.ktx2`
  if (!existsSync(src)) { console.log('missing', src); continue }
  if (!existsSync(out) || statSync(out).mtimeMs < statSync(src).mtimeMs) { const png = `.cache/t/${id}_${k}.png`; if (k !== 'c') await sharp(src).resize(1024, 1024, { fit: 'fill' }).png().toFile(png); await run('basisu', ['-etc1s', '-q', k === 'n' ? '230' : '190', '-comp_level', '2', '-max_threads', '2', '-mipmap', ...(k === 'c' ? ['-srgb', '-mip_srgb'] : k === 'n' ? ['-normal_map', '-mip_renorm'] : ['-linear', '-mip_linear']), '-ktx2', png, '-output_file', out]) }
  kb += statSync(out).size / 1024 } }))
writeFileSync('src/tiles.json', JSON.stringify(Object.fromEntries(ids.map((i) => [i, means[i]]))))
console.log(ids.length, 'surfaces', Math.round(kb), 'kB')
