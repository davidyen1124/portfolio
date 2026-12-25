// blender/build/<id>/{raw.glb, meta.json, lm.json, out/*} → public/w/<id>.glb (KTX2 ETC1S + meshopt), .webp, _env.hdr, .json.   node Tools/packworld.mjs <id>   (needs basisu)
import { Logger, NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS, EXTMeshoptCompression, KHRTextureBasisu } from '@gltf-transform/extensions'
import { dedup, prune, quantize, reorder, weld } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'
import sharp from 'sharp'
import { execFile } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'
const run = promisify(execFile), id = process.argv[2], B = `blender/build/${id}`, O = process.env.OUT ?? 'public/w'; mkdirSync(O, { recursive: true })
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready])
const M = JSON.parse(readFileSync(`${B}/meta.json`)), LM = JSON.parse(readFileSync(`${B}/lm.json`)), kb = (f) => Math.round(statSync(f).size / 1024)
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder }), doc = await io.read(`${B}/raw.glb`), root = doc.getRoot(); doc.setLogger(new Logger(Logger.Verbosity.ERROR))
const tmp = mkdtempSync(join(tmpdir(), 'pw-')), px = new Map(), kind = new Map()
for (const m of root.listMaterials()) {
  const n = m.getName(), p = n === 'plain' ? [128, 0, 128] : (M.px[n] ?? [512, 256, 256]).map((v) => (/^leaf/.test(n) || (M.light.tex_keep ?? []).includes(n) ? v : v * (M.light.tex ?? 1))), leaf = /^leaf/.test(n), mask = leaf || (m.getAlphaMode() !== 'OPAQUE' && !/^glass/.test(n))
  m.setOcclusionTexture(null).setDoubleSided(leaf || m.getDoubleSided() && mask).setAlphaMode(mask ? 'MASK' : /^glass/.test(n) ? 'BLEND' : 'OPAQUE'); if (mask) m.setAlphaCutoff(0.45)
  if (!p[1]) m.setNormalTexture(null); if (!p[2] && m.getMetallicRoughnessTexture()) m.setMetallicRoughnessTexture(null).setMetallicFactor(0).setRoughnessFactor(0.8)      // without its picture glTF would call it pure metal
  if (!/^glow/.test(n)) m.setEmissiveTexture(null).setEmissiveFactor([0, 0, 0])
  for (const [t, s, k] of [[m.getBaseColorTexture(), p[0], mask ? 'leaf' : 'col'], [m.getNormalTexture(), p[1], 'nor'], [m.getMetallicRoughnessTexture(), p[2], 'orm']]) if (t) { px.set(t, Math.max(px.get(t) ?? 0, s)); kind.set(t, k) }
}
for (const m of root.listMaterials()) if (/^(print|screen)/.test(m.getName())) m.setExtras({ ...m.getExtras(), id: m.getName() })      // dedup would make one of them: the page needs every name
await doc.transform(dedup({ propertyTypes: ['Texture', 'Material', 'Accessor'] }), prune({ keepAttributes: true, keepLeaves: true }), weld())
doc.createExtension(KHRTextureBasisu).setRequired(true); const list = []; let k = 0
await Promise.all(root.listTextures().map(async (t) => {
  const kd = kind.get(t) ?? 'col', want = px.get(t) ?? 512, s = t.getSize() ?? [1024, 1024], r = Math.min(1, want / Math.max(...s)), q = (v) => Math.max(4, Math.round((v * r) / 4) * 4), f = join(tmp, String(k++))
  await sharp(Buffer.from(t.getImage())).resize(q(s[0]), q(s[1]), { fit: 'fill', kernel: 'lanczos3' }).png().toFile(f + '.png')
  await run('basisu', ['-etc1s', '-q', { col: kind.get(t) && want === 128 ? '255' : '160', leaf: '200', nor: '150', orm: want === 128 ? '255' : '100' }[kd], '-comp_level', '2', '-max_threads', '2', '-mipmap', ...(kd === 'nor' ? ['-normal_map', '-mip_renorm'] : kd === 'orm' ? ['-linear', '-mip_linear'] : ['-srgb', '-mip_srgb']), '-ktx2', f + '.png', '-output_file', f + '.ktx2'])
  t.setImage(readFileSync(f + '.ktx2')).setMimeType('image/ktx2').setURI(`t${k}.ktx2`); list.push([kb(f + '.ktx2'), kd, `${q(s[0])}x${q(s[1])}`, root.listMaterials().find((m) => [m.getBaseColorTexture(), m.getNormalTexture(), m.getMetallicRoughnessTexture()].includes(t))?.getName()])
}))
rmSync(tmp, { recursive: true, force: true })
// positions stay exact floats (rounded to .25 mm), so that every node origin is its pivot; tiling UVs stay float, rounded
for (const me of root.listMeshes()) for (const p of me.listPrimitives()) { for (const [s, g] of [['POSITION', 2048], ['TEXCOORD_0', 2048]]) { const a = p.getAttribute(s); if (a) { const v = a.getArray(); for (let i = 0; i < v.length; i++) v[i] = Math.round(v[i] * g) / g } } if (!p.getAttribute('TEXCOORD_1')) console.log('! no light UV', me.getName()) }
await doc.transform(reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ pattern: /^(NORMAL|TEXCOORD)/, quantizeNormal: 8, quantizeTexcoord: 14 })); doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER })
await io.write(`${O}/${id}.glb`, doc)
const T = {}, D = {}; const walk = (n, r) => { for (const p of n.getMesh()?.listPrimitives() ?? []) { T[r] = (T[r] ?? 0) + p.getIndices().getCount() / 3; D[r] = (D[r] ?? 0) + 1 } for (const c of n.listChildren()) walk(c, r) }; for (const n of root.listScenes()[0].listChildren()) walk(n, n.getName())
const EV = M.light.gain ?? 1; if (EV !== 1) { M.light.k = (M.light.k ?? 0) * EV; M.sky = M.sky?.map((v) => +(v * EV).toFixed(4)); for (const a in LM.range ?? {}) LM.range[a] = +(LM.range[a] * EV).toFixed(4) }      // LIGHT['gain']: exposure of everything baked, without a new bake
const J = { key: { dir: norm(M.light.key ?? [0, 1, 0]), color: lum(M.light.col ?? [1, 1, 1]), k: M.light.k ?? 0 }, sky: M.sky, exposure: 1, lm: Object.fromEntries(Object.entries(LM.range ?? {}).map(([a, r]) => [a, { range: r, white: LM.white[a].uv.map((v, i) => +(i ? 1 - v : v).toFixed(5)) }])), strip: { len: 40, tris: [T.strip_a ?? 0, T.strip_b ?? 0], points: M.points }, kit: {} }
function norm(v) { const l = Math.hypot(...v); return v.map((x) => +(x / l).toFixed(4)) } function lum(c) { const l = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; return c.map((x) => +(x / l).toFixed(4)) }
for (const [n, v] of Object.entries(M.kit)) { J.kit[n] = { size: v.size, min: v.min, tris: T[n] ?? 0, ...(v.top != null ? { top: v.top } : {}), ...(Object.keys(v.points ?? {}).length ? { points: v.points } : {}), ...(v.parts?.length ? { parts: v.parts } : {}) } }
for (const a of ['strip', 'kit']) for (const s of ['', '_key']) { const f = `${B}/out/${id}_${a}${s}.webp`; if (existsSync(f)) copyFileSync(f, `${O}/${id}_${a}${s}.webp`) }
if (existsSync(`${B}/out/${id}_env.hdr`)) copyFileSync(`${B}/out/${id}_env.hdr`, `${O}/${id}_env.hdr`)
if (existsSync(`${B}/out/back.png`)) { await sharp(`${B}/out/back.png`).toColourspace('srgb').webp({ quality: 84, effort: 6, smartSubsample: true }).toFile(`${O}/${id}_back.webp`); J.back = { file: `${id}_back.webp`, range: (M.light.back ?? [1, 1.5])[1], hfov: 100, vfov: +((2 * Math.atan((Math.tan((50 * Math.PI) / 180) * 1550) / 3072) * 180) / Math.PI).toFixed(3), eye: [0, 3.2, 13.5] } }
J.mid = []; if (M.light.fog) J.fog = M.light.fog
for (let i = 0; i < 4; i++) {
  const f = `${B}/out/mid${i}.png`; if (!existsSync(f)) continue; const d = JSON.parse(readFileSync(`${B}/out/mid${i}.json`)), out = `${id}_mid${i}.webp`
  await run('uv', ['run', '-q', '--with', 'pillow', '--with', 'numpy', '--with', 'scipy', '--with', 'opencv-python-headless', '--with', 'openexr', 'python', 'blender/lib/midpost.py', id, String(i)])
  await sharp(`${B}/out/mid${i}_f.png`).webp({ quality: 82, alphaQuality: 80, effort: 6, smartSubsample: true }).toFile(`${O}/${out}`); J.mid.push({ file: out, range: M.light.mid_range ?? 1, z: d.z, y0: d.y0, w: d.w, h: d.h })
}
writeFileSync(`${O}/${id}.json`, JSON.stringify(J))
list.sort((a, b) => b[0] - a[0]); const tk = list.reduce((a, b) => a + b[0], 0), total = Object.values(T).reduce((a, b) => a + b, 0)
console.log('textures', list.length, tk + ' kB:', list.slice(0, 14).map((l) => l.join(' ')).join(' | ')); console.log('tris', total, Object.entries(T).sort((a, b) => b[1] - a[1]).slice(0, 14).map((e) => e.join(' ')).join(', ')); console.log('draws', D.strip_a, D.strip_b, 'kit materials', new Set(root.listNodes().filter((n) => n.getMesh() && !/^strip/.test(n.getName())).flatMap((n) => n.getMesh().listPrimitives().map((p) => p.getMaterial()))).size)
console.log(`${id}.glb ${kb(`${O}/${id}.glb`)} kB`, ['_strip', '_strip_key', '_kit', '_kit_key', '_back', '_mid0', '_mid1'].map((s) => (existsSync(`${O}/${id}${s}.webp`) ? `${s} ${kb(`${O}/${id}${s}.webp`)}` : '')).join(' '))
