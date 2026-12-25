<a href="https://davidyen1124.github.io/portfolio/"><img src=".github/cover.jpg" alt="A small monkey with enormous eyes in a yellow hoodie runs from a flock of ostriches in blazers while résumé pages fly" width="100%" /></a>

# Run, David!

**[Run](https://davidyen1124.github.io/portfolio/)**

It is two in the morning. A monkey is eating noodles. The door opens, and a very long neck comes in.

"Hiii! David? Quick question!"

This is my résumé, chased by ostriches. They wear blazers, they have business cards, and they only want fifteen minutes. My pages keep
falling out of my backpack, newest job first, and every page I catch is something I really did. It also happens, immediately, all over
the place.

| | |
|---|---|
| ![Zoom](.github/zoom.jpg) | ![Typeface](.github/typeface.jpg) |
| **Zoom.** Don't ask what I do there. | **Typeface.** 65% less JavaScript. You'll see it get pressed. |
| ![Houzz](.github/houzz.jpg) | ![Yahoo](.github/yahoo.jpg) |
| **Houzz.** Whatever you do, don't look up. | **Yahoo.** Four and a half years of numbers, in mine carts. |
| ![CHOCOLABS](.github/chocolabs.jpg) | ![Dcard](.github/dcard.jpg) |
| **CHOCOLABS.** There's no chocolate. I checked. | **Dcard.** 300 users, then 3,000. All of them are owls. |
| ![Sparks Lab](.github/sparks.jpg) | ![The end of the page](.github/edge.jpg) |
| **Sparks Lab.** 150,000 installs, downhill. | **Before 2012.** The page just ends. |

Then I jump off the page and onto my desk, past ten wagons with the things I make after work.

![After hours](.github/after.jpg)

And on the very last page, where nobody ever looks, they find what they came for.

![My email address, eight metres wide, with ostriches standing on it](.github/email.jpg)

The noodles are cold by then.

| | Desk | Phone |
|---|---|---|
| Jump (hold it for higher) | Space | right button, or swipe up |
| Slide | ↓ | left button, or swipe down |
| Throw a banana peel | X | the banana |

Nobody can lose. If they catch you, they compliment you.

Only here for the facts? The **Résumé** button opens all of it as a normal page, and so does a browser without JavaScript.

## How it's made

- TypeScript, Vite, [three.js](https://threejs.org), a little [Rapier](https://rapier.rs) for the things that get knocked over. No framework.
- The animals are sculpted in code and painted by a shader: one bouncy skeleton for everybody, two draw calls per species. That is how
  3,214 ostriches fit on a phone.
- The places are built in Blender with [Poly Haven](https://polyhaven.com) materials, their light baked in Cycles. The animals still
  throw real shadows on them.
- Noises are CC0 recordings ([the list](public/audio/SOURCES.md)). The voices and the band were made on one Mac, with Qwen3-TTS and
  ACE-Step. The kid does not exist. Neither does Janet, I hope.
- Everything else that needs a credit: [licenses.txt](public/licenses.txt).

```bash
npm install
npm run dev        # http://localhost:5330
npm run build      # type-check, then dist/
npm run preview    # serve dist/ on http://localhost:5331
npm run check      # silent browsers run away for a minute and a half
```

Pushing to `main` deploys to GitHub Pages.

## License

Code: [MIT](LICENSE). The résumé, the words and the monkey are about one particular person, so please bring your own.
