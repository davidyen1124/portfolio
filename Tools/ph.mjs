// Poly Haven, CC0 (everything lands in assets/ph, git-ignored; licence notes: node Tools/ph.mjs sources <world> id…)
//   node Tools/ph.mjs 1k id…            models as glTF           → assets/ph/<id>/<id>.gltf
//   node Tools/ph.mjs blend 1k id…      models as .blend (plants: leaves with alpha and light through them) → assets/ph/<id>/blend/<id>.blend
//   node Tools/ph.mjs tex 2k id…        surfaces                 → assets/ph/tex/<id>/<res>/{diff,nor,arm,disp}.jpg
//   node Tools/ph.mjs hdri 8k id…       skies                    → assets/ph/hdri/<id>_<res>.hdr
import { mkdirSync, writeFileSync, existsSync, statSync } from 'node:fs'
import { dirname, join } from 'node:path'
let [mode, res, ...ids] = process.argv.slice(2)
if (/^\d+k$/.test(mode)) { ids = [res, ...ids]; res = mode; mode = 'gltf' }
const H = { 'user-agent': 'asset-fetch' }
const get = async (u) => { for (let i = 0; ; i++) { try { const r = await fetch(u, { headers: H }); if (!r.ok) throw Error(r.status + ' ' + u); return Buffer.from(await r.arrayBuffer()) } catch (e) { if (i > 3) throw e } } }
const save = async (p, u) => { mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, await get(u)) }
const one = async (id) => {
  const d = mode === 'tex' ? `assets/ph/tex/${id}/${res}` : mode === 'hdri' ? 'assets/ph/hdri' : mode === 'blend' ? `assets/ph/${id}/blend` : `assets/ph/${id}`
  const mark = mode === 'hdri' ? `${d}/${id}_${res}.hdr` : `${d}/ok-${res}`
  if (existsSync(mark)) return `${id} have`
  const f = JSON.parse(await get(`https://api.polyhaven.com/files/${id}`))
  if (mode === 'hdri') { await save(mark, f.hdri[res].hdr.url); return `${id} ok ${statSync(mark).size >> 20} MB` }
  let n = 0
  if (mode === 'tex') {
    await Promise.all([['Diffuse', 'diff'], ['nor_gl', 'nor'], ['arm', 'arm'], ['Rough', 'rough'], ['Displacement', 'disp']].map(async ([k, o]) => { const u = f[k]?.[res]?.jpg?.url; if (u) { n++; await save(join(d, o + '.jpg'), u) } }))
  } else {
    const F = f[mode], g = (F[res] ?? F[Object.keys(F).sort()[0]])[mode]
    const files = [[`${id}.${mode}`, g.url], ...Object.entries(g.include ?? {}).map(([k, v]) => [k, v.url])]
    await Promise.all(files.map(([k, u]) => save(join(d, k), u))); n = files.length
  }
  writeFileSync(`${d}/ok-${res}`, '')
  return `${id} ok ${n}`
}
const q = [...ids]
await Promise.all(Array.from({ length: 10 }, async () => { for (let id; (id = q.shift());) console.log(await one(id).catch((e) => id + ' FAILED ' + e.message)) }))
