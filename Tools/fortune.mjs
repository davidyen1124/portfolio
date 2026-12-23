// The scanned cookie of David's own Fortune Cookie (https://github.com/davidyen1124/fortune-cookie): "Fortune Cookie" by Frank McMains, CC BY 4.0.
// .cache/fortune/{cookie.glb,crust_color.webp} → assets/raw/fortune.glb: the whole cookie and its two halves, 1.7 wide, on its foot.
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dequantize, prune, transformMesh } from '@gltf-transform/functions'
import { MeshoptDecoder } from 'meshoptimizer'
import { readFileSync } from 'node:fs'
import sharp from 'sharp'
await MeshoptDecoder.ready
const d = await new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }).read('.cache/fortune/cookie.glb'), root = d.getRoot(), scene = root.listScenes()[0]
await d.transform(dequantize())
const tex = d.createTexture('crust').setMimeType('image/png').setImage(await sharp(readFileSync('.cache/fortune/crust_color.webp')).png().toBuffer())
const crust = d.createMaterial('fortune').setBaseColorTexture(tex).setRoughnessFactor(0.62).setMetallicFactor(0).setDoubleSided(true)
const want = { Cookie: 'whole', V0_L: 'l', V0_R: 'r' }, min = [9, 9, 9], max = [-9, -9, -9], mine = []
for (const n of root.listNodes()) {
  const name = want[n.getName()], mesh = n.getMesh()
  if (!name) { n.dispose(); continue }
  transformMesh(mesh, n.getWorldMatrix())
  for (const p of mesh.listPrimitives()) {
    if (p.getMaterial().getName() === 'crumb') { mesh.removePrimitive(p); continue }
    p.setMaterial(crust).setAttribute('TEXCOORD_1', null)
    const a = p.getAttribute('POSITION'), v = []; if (name === 'whole') for (let i = 0; i < a.getCount(); i++) { a.getElement(i, v); for (const k of [0, 1, 2]) { min[k] = Math.min(min[k], v[k]); max[k] = Math.max(max[k], v[k]) } }
  }
  mine.push([name, mesh]); n.dispose()
}
const s = 1.7 / (max[0] - min[0]), M = [s, 0, 0, 0, 0, s, 0, 0, 0, 0, s, 0, -s * (min[0] + max[0]) / 2, -s * min[1], -s * (min[2] + max[2]) / 2, 1]
for (const [name, mesh] of mine) { transformMesh(mesh, M); scene.addChild(d.createNode(name).addChild(d.createNode(name + '_mesh').setMesh(mesh))) }
await d.transform(prune())
for (const x of root.listExtensionsUsed()) if (/meshopt|quant/i.test(x.extensionName)) x.dispose()
await new NodeIO().registerExtensions(ALL_EXTENSIONS).write('assets/raw/fortune.glb', d)
console.log('fortune', min.map((x, i) => ((max[i] - x) * s).toFixed(2)).join(' × '))
