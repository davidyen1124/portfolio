// Writes index.html from src/cv.mjs, so the résumé can be read without the game, without JavaScript, and by a search engine.
import { writeFileSync } from 'node:fs'
import { JOBS, PROJECTS, MORE, AWARDS } from '../src/cv.mjs'
const gh = 'https://github.com/davidyen1124/', V = 4      // V: raise it when the link preview or the icons change
const li = (f, t) => `
            <li data-fact="${f}">${t}</li>`
const job = (j) => `
        <section class="job">
          <h3>${j.name}</h3>
          <p class="meta">${j.role}<br />${j.when}${j.where ? ` · ${j.where}` : ''}</p>
          <p>${j.what}</p>
          <ul>${j.did.map((d) => li(...d)).join('')}
          </ul>
        </section>`
// line icons, drawn for this page
const icon = (d, box = '0 0 48 48') => `<svg viewBox="${box}" aria-hidden="true">${d}</svg>`
const I = {
  page: icon('<path d="M13 6h17l8 8v28H13z"/><path d="M29 6v9h9M19 23h13M19 30h13M19 37h8"/>'),
  bird: icon('<path d="M20 44c1-8 1-15-1-21-4-1-7-5-7-9 0-5 4-9 9-9 4 0 7 2 9 5l13 5c1 1 0 3-1 3l-12 3c-3 3-3 14-2 23"/><circle cx="21" cy="13" r="4.5"/><path d="M20 13h.1"/>'),
  map: icon('<path d="M6 12l12-5 12 5 12-5v29l-12 5-12-5-12 5z"/><path d="M18 7v29M30 12v29"/>'),
  doc: icon('<path d="M11 5h26v38H11z"/><path d="M18 14h12M18 22h12M18 30h7"/>'),
  sound: icon('<path d="M8 19v10h7l10 9V10L15 19z"/><path class="waves" d="M31 18c3 3 3 9 0 12M36 13c6 6 6 16 0 22"/><path class="cross" d="M32 19l10 10M42 19L32 29"/>'),
  jump: icon('<path d="M10 40c2-16 9-26 24-28"/><path d="M23 6l12 6-6 12"/>'),
  slide: icon('<path d="M8 12c2 14 10 21 28 22"/><path d="M27 24l10 10-11 8"/>'),
  banana: icon('<path d="M12 9c-2 18 7 30 27 30 2 0 3-3 1-4-13-3-19-12-20-26 0-3-7-4-8 0z"/><path d="M20 9l1-4h-6l-1 3"/>'),
  prev: icon('<path d="M30 8L14 24l16 16"/>'), next: icon('<path d="M18 8l16 16-16 16"/>'), x: icon('<path d="M12 12l24 24M36 12L12 36"/>'), run: icon('<path d="M12 6l30 18-30 18z"/>'),
}
const html = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <title>Run, David! David Yen, full-stack engineer</title>
    <meta name="description" content="Eleven-plus years of full-stack engineering as a chase. He is a monkey, the recruiters are ostriches, and his résumé is falling out of his backpack." />
    <meta name="theme-color" content="#fff6e2" />
    <link rel="canonical" href="%VITE_SITE%" />
    <meta property="og:type" content="website" />
    <meta property="og:title" content="Run, David!" />
    <meta property="og:description" content="A résumé, chased by ostriches. They only want fifteen minutes." />
    <meta property="og:url" content="%VITE_SITE%" />
    <meta property="og:image" content="%VITE_SITE%og.jpg?v=${V}" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta property="og:image:alt" content="A small monkey with enormous eyes runs from a flock of ostriches in blazers while résumé pages fly" />
    <meta property="og:site_name" content="David Yen" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="icon" href="./favicon.ico?v=${V}" sizes="16x16 32x32 48x48" />
    <link rel="icon" href="./favicon.png?v=${V}" type="image/png" sizes="96x96" />
    <link rel="apple-touch-icon" href="./apple-touch-icon.png?v=${V}" />
  </head>
  <body data-state="load">
    <canvas id="stage" aria-hidden="true"></canvas>

    <header id="hud">
      <div id="counts">
        <span class="pop" title="Pages of his résumé">${I.page}<b id="n-pages">0/29</b></span>
        <span class="pop" title="Recruiters behind him">${I.bird}<b id="n-birds">1</b></span>
      </div>
      <nav>
        <button id="b-map" type="button" aria-label="Map">${I.map}</button>
        <button id="b-cv" type="button" aria-label="Résumé">${I.doc}<span>Résumé</span></button>
        <button id="b-sound" type="button" aria-pressed="true" aria-label="Sound">${I.sound}</button>
      </nav>
    </header>
    <div id="fact" role="status"></div>
    <p id="cap" aria-live="polite"></p>
    <p id="hint"></p>

    <section id="title">
      <h1><span>Run,</span> <span>David!</span></h1>
      <p>David Yen, full-stack engineer</p>
      <button id="go" type="button"><i></i>${I.run}<span>Run!</span></button>
    </section>

    <div id="pads">
      <button data-do="slide" type="button" tabindex="-1" aria-label="Slide">${I.slide}</button>
      <button data-do="banana" type="button" tabindex="-1" aria-label="Throw a banana peel">${I.banana}<b id="n-bananas">×3</b></button>
      <button data-do="jump" type="button" tabindex="-1" aria-label="Jump">${I.jump}</button>
    </div>

    <section id="float" aria-live="polite">
      <button id="prev" type="button" aria-label="The one before">${I.prev}</button>
      <div><h2></h2><p></p><span><a id="f-open" target="_blank" rel="noopener">Open it</a><a id="f-code" target="_blank" rel="noopener">Code</a></span></div>
      <button id="next" type="button" aria-label="The next one">${I.next}</button>
    </section>

    <section id="end">
      <h2 id="end-h"></h2>
      <p id="end-p"></p>
      <div><a class="big" href="mailto:davidyen1124@gmail.com">Email David</a><a href="./resume.pdf" target="_blank" rel="noopener">PDF</a><a href="https://github.com/davidyen1124" target="_blank" rel="noopener">GitHub</a><button id="after" type="button">After hours</button><button id="again" type="button">Run again</button></div>
    </section>

    <div id="map" hidden><div><h2>Where to?</h2><button class="x" type="button" aria-label="Close the map">${I.x}</button><ol></ol></div></div>
    <div id="wipe" aria-hidden="true"><i></i></div>

    <main id="cv" aria-label="Résumé">
      <article>
        <button class="x" type="button" aria-label="Back to the chase">${I.x}</button>
        <header>
          <h1>David Yen</h1>
          <p class="lede">Full-stack engineer in Sunnyvale, California, for eleven-plus years. I make big things feel small and slow things feel fast. In TypeScript, mostly.</p>
          <p class="links"><a href="mailto:davidyen1124@gmail.com">davidyen1124@gmail.com</a> <a href="./resume.pdf" target="_blank" rel="noopener">PDF</a> <a href="https://github.com/davidyen1124" target="_blank" rel="noopener">GitHub</a></p>
        </header>
        <h2>Work</h2>${JOBS.map(job).join('')}
        <h2>After hours</h2>
        <ul class="projects">${PROJECTS.map((p) => `
          <li><h3>${p.name}</h3><p>${p.text}</p><span><a href="${p.live}" target="_blank" rel="noopener">Open it</a>${p.repo ? ` <a href="${gh}${p.repo}" target="_blank" rel="noopener">Code</a>` : ''}</span></li>`).join('')}
        </ul>
        <p class="more">And the rest of the pile: ${MORE.map((r) => `<a href="${gh}${r}" target="_blank" rel="noopener">${r}</a>`).join(', ')}.</p>
        <h2>Awards</h2>
        <ul>${AWARDS.map((d) => li(...d)).join('')}
        </ul>
        <h2>School</h2>
        <ul>${li('school', '<b>B.S. in Computer Science,</b> Tamkang University, Taiwan, 2015.')}
        </ul>
        <h2>Tools</h2>
        <ul><li>JavaScript, TypeScript, React 18, Next.js, Node.js, Python, AWS. One tail.</li></ul>
        <footer>
          <p>No cookies, no tracking. Scans and materials: <a href="https://polyhaven.com" target="_blank" rel="noopener">Poly Haven</a> (CC0). Sounds: CC0 recordings. All voices and the music are synthetic; no real child was recorded. <a href="./licenses.txt">All credits</a></p>
        </footer>
      </article>
    </main>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
`
writeFileSync('index.html', html)
console.log('index.html', html.length)
