// assets/ph + assets/raw → public/m/<name>.glb: one mesh per part, simplified, textures as KTX2 (ETC1S, a sixth of the GPU
// memory of a WebP), meshopt. node Tools/pack.mjs [name…]   (needs basisu)
import { Logger, NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS, KHRTextureBasisu } from '@gltf-transform/extensions'
import { dedup, flatten, join as joinMeshes, meshopt, prune, simplify, weld, transformMesh, unweld } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'
import sharp from 'sharp'
import { execFile } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'
import { MODELS } from './models.mjs'
const run = promisify(execFile)
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready])
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder })
mkdirSync('public/m', { recursive: true })
const only = process.argv.slice(2)
const LIST = 'src/models.json'
const sizes = existsSync(LIST) ? JSON.parse(readFileSync(LIST)) : {}
const STAMPS = '.cache/pack.json', stamps = existsSync(STAMPS) ? JSON.parse(readFileSync(STAMPS)) : {}
const tmp = mkdtempSync(join(tmpdir(), 'pack-'))

async function ktx2(doc, texSize) {
  const ext = doc.createExtension(KHRTextureBasisu).setRequired(true)
  void ext
  const root = doc.getRoot()
  const normals = new Set(root.listMaterials().map((m) => m.getNormalTexture()))
  const colour = new Set(root.listMaterials().flatMap((m) => [m.getBaseColorTexture(), m.getEmissiveTexture()]))
  let k = 0
  await Promise.all(root.listTextures().map(async (t) => {
    const f = join(tmp, `${process.pid}-${Math.random().toString(36).slice(2)}`), s = t.getSize() ?? [1024, 1024]
    const w = Math.min(texSize, s[0]), h = Math.min(texSize, s[1]), n = normals.has(t)
    await sharp(Buffer.from(t.getImage())).resize(w, h, { fit: 'fill', kernel: 'lanczos3' }).png().toFile(f + '.png')
    await run('basisu', ['-etc1s', '-q', n ? '255' : '215', '-comp_level', '2', '-max_threads', '2', '-mipmap', ...(n ? ['-normal_map', '-mip_renorm'] : colour.has(t) ? ['-srgb', '-mip_srgb'] : ['-linear', '-mip_linear']), '-ktx2', f + '.png', '-output_file', f + '.ktx2'])
    t.setImage(readFileSync(f + '.ktx2')).setMimeType('image/ktx2').setURI(`t${k++}.ktx2`)
  }))
}

async function pack(m) {
  const src = m.src === 'raw' ? `assets/raw/${m.name}.glb` : `assets/ph/${m.src}/${m.src}.gltf`
  if (!existsSync(src)) return null
  const stamp = `${statSync(src).mtimeMs}|${JSON.stringify(m, (k, v) => (v instanceof RegExp ? String(v) : v))}`
  if (stamps[m.name] === stamp && existsSync(`public/m/${m.name}.glb`)) return ''
  const doc = await io.read(src), root = doc.getRoot(), scene = root.getDefaultScene() ?? root.listScenes()[0]
  doc.setLogger(new Logger(Logger.Verbosity.ERROR))
  for (const a of root.listAnimations()) a.dispose()
  const isRaw = m.src === 'raw'
  if (!isRaw) {
    for (const n of root.listNodes()) { if (n.getSkin()) n.setSkin(null) }
    for (const s of root.listSkins()) s.dispose()
    for (const p of root.listMeshes().flatMap((x) => x.listPrimitives())) for (const s of p.listSemantics()) if (/JOINTS|WEIGHTS|COLOR|TEXCOORD_[1-9]|TANGENT/.test(s)) p.setAttribute(s, null)
    for (const n of root.listNodes()) if (n.getMesh() && m.pick && !m.pick.test(n.getName())) n.setMesh(null)
    // bake every node's transform into its mesh, then name the parts
    const world = new Map(root.listNodes().filter((n) => n.getMesh()).map((n) => [n, n.getWorldMatrix()]))
    const seen = new Set(), parts = []
    for (const [n, w] of world) { let mesh = n.getMesh(); if (seen.has(mesh)) mesh = mesh.clone(); seen.add(mesh); for (const p of mesh.listPrimitives()) p.listSemantics().length; parts.push([n.getName(), mesh, w]) }
    for (const n of root.listNodes()) { n.setMesh(null) }
    for (const n of scene.listChildren()) scene.removeChild(n)
    const min = [9e9, 9e9, 9e9], max = [-9e9, -9e9, -9e9]
    for (const [, mesh, w] of parts) { transformMesh(mesh, w); for (const p of mesh.listPrimitives()) { const a = p.getAttribute('POSITION'), v = []; for (let i = 0; i < a.getCount(); i++) { a.getElement(i, v); for (let c = 0; c < 3; c++) { min[c] = Math.min(min[c], v[c]); max[c] = Math.max(max[c], v[c]) } } } }
    const ax = 'xyz'.indexOf(m.size[0]), s = m.size[1] / (max[ax] - min[ax]), c = [(min[0] + max[0]) / 2, min[1], (min[2] + max[2]) / 2]
    const groups = m.parts ? Object.entries(m.parts) : [[m.name, /./]]
    for (const [part, re] of groups) {
      const mine = parts.filter(([n]) => re.test(n)); if (!mine.length) { console.log('  ! nothing for part', part); continue }
      const holder = doc.createNode(part); scene.addChild(holder)
      // a part turns about its own origin in the scan (clock hands, drawers); the whole stands on the middle of its base
      const pivot = m.parts && mine.length === 1 ? [mine[0][2][12], mine[0][2][13], mine[0][2][14]] : c
      holder.setTranslation([(pivot[0] - c[0]) * s, (pivot[1] - c[1]) * s, (pivot[2] - c[2]) * s])
      const M = [s, 0, 0, 0, 0, s, 0, 0, 0, 0, s, 0, -pivot[0] * s, -pivot[1] * s, -pivot[2] * s, 1]
      for (const [n, mesh] of mine) { transformMesh(mesh, M); holder.addChild(doc.createNode(n + '_mesh').setMesh(mesh)) }
    }
  }
  const count = () => root.listMeshes().flatMap((x) => x.listPrimitives()).reduce((a, p) => a + (p.getIndices()?.getCount() ?? p.getAttribute('POSITION').getCount()) / 3, 0)
  const keep = { keepAttributes: true }      // UVs without a texture are for pictures the page draws
  await doc.transform(prune(keep), dedup({ keepUniqueNames: true }), weld())
  if (!m.parts && !isRaw) await doc.transform(flatten(), joinMeshes({ keepNamed: false }))
  const before = count(), want = m.parts && m.name === 'books' ? m.tris * 8 : m.tris
  if (before > want * 1.15) await doc.transform(simplify({ simplifier: MeshoptSimplifier, ratio: want / before, error: m.error ?? 0.02 }))
  await ktx2(doc, m.tex)
  await doc.transform(prune(keep), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeTexcoord: m.uv ?? 13, quantizeNormal: 10 }))
  const out = `public/m/${m.name}.glb`; writeFileSync(out, await io.writeBinary(doc))
  const kb = Math.round(statSync(out).size / 1024); sizes[m.name] = kb; stamps[m.name] = stamp
  return `${m.name.padEnd(12)} ${String(kb).padStart(5)} kB  ${Math.round(before)} → ${Math.round(count())} tris  ${root.listTextures().length} tex  nodes ${root.listNodes().filter((n) => !/_mesh$/.test(n.getName())).map((n) => n.getName()).slice(0, 12).join(' ')}`
}
const todo = MODELS.filter((m) => !only.length || only.includes(m.name)), q = [...todo]; let total = 0
await Promise.all(Array.from({ length: 4 }, async () => { for (let m; (m = q.shift());) { try { const r = await pack(m); if (r) { console.log(r) } else if (only.length && r === null) console.log(m.name, 'not there yet') } catch (e) { console.log(m.name, 'FAILED', e.message?.slice(0, 200)) } } }))
writeFileSync(STAMPS, JSON.stringify(stamps)); rmSync(tmp, { recursive: true, force: true })
writeFileSync(LIST, JSON.stringify(Object.fromEntries(Object.entries(sizes).sort()), null, 0) + '\n')
for (const v of Object.values(sizes)) total += v
console.log('all models', Object.keys(sizes).length, (total / 1024).toFixed(1), 'MB')
