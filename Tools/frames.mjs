// The pictures in the ten photo frames of the parade: the link pictures of the projects themselves (.cache/ref), cut to the frame.
import sharp from 'sharp'
const A = +(process.argv[2] ?? 1.55)
for (const n of ['mrt', 'bus', 'momo', 'rave', 'flop', 'egg', 'pig', 'rice', 'bar', 'cake']) { const r = await sharp(`.cache/ref/${n}.jpg`).resize({ width: 832, height: Math.round(832 / A), fit: 'cover', position: 'centre' }).webp({ quality: 80 }).toFile(`public/art/p/${n}.webp`); console.log(n, (r.size / 1024) | 0, 'KB') }
