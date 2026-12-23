import sharp from 'sharp'
const [c, ...n] = process.argv.slice(2), W = Math.floor(2000 / c), m = await sharp(`.cache/shots/${n[0]}.jpg`).metadata(), H = Math.round(W * m.height / m.width)
const im = await Promise.all(n.map((f) => sharp(`.cache/shots/${f}.jpg`).resize(W, H, { fit: 'contain' }).toBuffer()))
await sharp({ create: { width: W * c, height: H * Math.ceil(n.length / c), channels: 3, background: '#000' } }).composite(im.map((input, i) => ({ input, left: (i % c) * W, top: Math.floor(i / c) * H }))).jpeg({ quality: 88 }).toFile('.cache/shots/sheet.jpg')
