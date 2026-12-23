<a href="https://davidyen1124.github.io/portfolio/"><img src=".github/cover.jpg" alt="A rubber duck on an oak shelf next to the words DAVID YEN in red enamel letters, standing on encyclopedias" width="100%" /></a>

# David Yen · portfolio

**[Play it](https://davidyen1124.github.io/portfolio/)**

Every programmer explains their bugs to a rubber duck. This is what the duck knows.

A whole career stands on one very long shelf, newest job first. You are the duck, and far too many baby ducks are following you. Every
company's corner is a toy that does what the company does: call yourself at Zoom, crush a JavaScript bundle at Typeface, search a house at
Houzz, light the report cannon at Yahoo. At the far end a cassette deck fast-forwards you home. Nothing is screwed down.

| | Desk | Phone |
|---|---|---|
| Walk | arrow keys, or scroll | swipe, or the arrows |
| Hop | Space | ⤒ |
| Quack (hold it for a worse one) | X | the duck button |
| Throw a baby duck | click a thing | tap a thing |
| Grab anything | drag | drag |

Only here for the facts? The **Résumé** button opens all of it as a normal page, and so does a browser without JavaScript.

## How it's made

- TypeScript, Vite, [three.js](https://threejs.org) and [Rapier](https://rapier.rs). No framework, no physics faked.
- Objects are [Poly Haven](https://polyhaven.com) scans where one exists; the rest were modelled in Blender to survive standing next to them.
  Each room's light is baked in Cycles.
- Every noise is a CC0 recording from Freesound ([the list](public/audio/SOURCES.md)). The music was made on one Mac with ACE-Step, the
  voice with Qwen3-TTS: a seven-year-old who doesn't exist.
- Everything else that needs a credit: [licenses.txt](public/licenses.txt).

```bash
npm install
npm run dev        # http://localhost:5330
npm run build      # type-check, then dist/
npm run preview    # serve dist/ on http://localhost:5331
npm run check      # four silent browsers play the preview to the end
```

Pushing to `main` deploys to GitHub Pages.

## License

Code: [MIT](LICENSE). The résumé, the words and the voice are about one particular person, so please bring your own.
