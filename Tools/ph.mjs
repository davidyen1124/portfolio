// Poly Haven CC0 models → assets/ph/<id>/ (git-ignored, 1k or 2k glTF). node Tools/ph.mjs [res] id…
import { mkdirSync, writeFileSync, existsSync } from 'node:fs'
import { dirname, join } from 'node:path'
const [res, ...ids] = process.argv.slice(2)
const H = { 'user-agent': 'asset-fetch' }
const get = async (u) => { for (let i = 0; ; i++) { try { const r = await fetch(u, { headers: H }); if (!r.ok) throw Error(r.status + ' ' + u); return Buffer.from(await r.arrayBuffer()) } catch (e) { if (i > 3) throw e } } }
const one = async (id) => {
  const d = `assets/ph/${id}`
  if (existsSync(`${d}/ok-${res}`)) return `${id} have`
  const f = JSON.parse(await get(`https://api.polyhaven.com/files/${id}`))
  const g = (f.gltf[res] ?? f.gltf['1k']).gltf
  const files = [[`${id}.gltf`, g.url], ...Object.entries(g.include).map(([k, v]) => [k, v.url])]
  await Promise.all(files.map(async ([k, u]) => { const p = join(d, k); mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, await get(u)) }))
  writeFileSync(`${d}/ok-${res}`, '')
  return `${id} ok ${files.length}`
}
const q = [...ids]
await Promise.all(Array.from({ length: 10 }, async () => { for (let id; (id = q.shift());) console.log(await one(id).catch((e) => id + ' FAILED ' + e.message)) }))
