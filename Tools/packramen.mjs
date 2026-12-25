// blender/build/ramen/{raw.glb, bake.exr} → public/m/ramen.glb: three shapes (bowl, sticks, pull) with one picture that has the light in it.   node Tools/packramen.mjs   (after blender/objects/ramen.py)
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS, EXTMeshoptCompression, EXTTextureWebP } from '@gltf-transform/extensions'
import { prune, quantize, reorder, weld } from '@gltf-transform/functions'
import { MeshoptEncoder } from 'meshoptimizer'
import sharp from 'sharp'
import { execFileSync } from 'node:child_process'
import { statSync } from 'node:fs'
const B = 'blender/build/ramen', py = `import OpenEXR, numpy as np
from PIL import Image
c = OpenEXR.File('${B}/bake_dn.exr').channels(); a = next((c[k].pixels[..., :3] for k in ('RGBA', 'RGB') if k in c), None); a = np.stack([c[k].pixels for k in 'RGB'], -1) if a is None else a; a = np.clip(a, 0, 1)
print('light', a.mean().round(3), np.percentile(a, 99).round(3)); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); Image.fromarray((a * 255 + .5).astype('u1')).save('${B}/bake.png')`
if (process.argv[2] !== 'fast') execFileSync('blender/blender.sh', ['-P', 'denoise.py', '--', 'in=build/ramen/bake.exr'], { stdio: 'ignore' })
console.log(execFileSync('uv', ['run', '-q', '--with', 'numpy', '--with', 'pillow', '--with', 'openexr', 'python', '-c', py]).toString().trim())
await MeshoptEncoder.ready
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder }), doc = await io.read(`${B}/raw.glb`), root = doc.getRoot(), m = root.listMaterials()[0]
doc.createExtension(EXTTextureWebP).setRequired(true); const px = await sharp(`${B}/bake.png`).resize(1024, 1024, { kernel: 'lanczos3' }).webp({ quality: 84, effort: 6, smartSubsample: true }).toBuffer()
m.setName('ramen').setBaseColorTexture(doc.createTexture('ramen').setImage(px).setMimeType('image/webp')).setBaseColorFactor([1, 1, 1, 1]).setRoughnessFactor(0.24).setMetallicFactor(0).setMetallicRoughnessTexture(null)
for (const me of root.listMeshes()) for (const p of me.listPrimitives()) { p.setMaterial(m); for (const s of p.listSemantics()) if (!['POSITION', 'NORMAL', 'TEXCOORD_0'].includes(s)) p.setAttribute(s, null) }
await doc.transform(prune(), weld(), reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ quantizePosition: 13, quantizeNormal: 8, quantizeTexcoord: 13 })); doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE })
await io.write('public/m/ramen.glb', doc); console.log(root.listNodes().map((n) => n.getName()).join(' '), Math.round(px.length / 1024) + ' kB picture,', Math.round(statSync('public/m/ramen.glb').size / 1024) + ' kB in all')
