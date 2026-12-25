// Puts screenshots from .cache/shots on one sheet:  node Tools/sheet.mjs out cols width name name …
import sharp from 'sharp'
const [out, c, w, ...f] = process.argv.slice(2), C = +c, W = +w, P = await Promise.all(f.map((n) => sharp(`.cache/shots/${n}.jpg`).resize({ width: W }).toBuffer({ resolveWithObject: true }))), H = Math.max(...P.map((p) => p.info.height))
await sharp({ create: { width: C * W, height: Math.ceil(P.length / C) * H, channels: 3, background: '#222' } }).composite(P.map((p, i) => ({ input: p.data, left: (i % C) * W, top: Math.floor(i / C) * H }))).jpeg({ quality: 88 }).toFile(`.cache/shots/${out}.jpg`)
