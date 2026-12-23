// Writes index.html from src/cv.mjs, so the résumé can be read without the game, without JavaScript, and by a search engine.
import { writeFileSync } from 'node:fs'
import { JOBS, PROJECTS, MORE, AWARDS } from '../src/cv.mjs'
const gh = 'https://github.com/davidyen1124/'
const job = (j) => `
        <section class="job">
          <h3>${j.name}</h3>
          <p class="meta">${j.role}<br />${j.when}${j.where ? ` · ${j.where}` : ''}</p>
          <p>${j.what}</p>
          <ul>${j.did.map(([f, t]) => `
            <li${f ? ` data-fact="${f}"` : ''}>${t}</li>`).join('')}
          </ul>
        </section>`
const html = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <title>David Yen, full-stack engineer</title>
    <meta name="description" content="Eleven-plus years of full-stack engineering on one very long shelf. You are the rubber duck, and you brought friends." />
    <meta name="theme-color" content="#cfc3ad" />
    <link rel="canonical" href="%VITE_SITE%" />
    <meta property="og:type" content="website" />
    <meta property="og:title" content="David Yen, full-stack engineer" />
    <meta property="og:description" content="His whole career is on a shelf. You are the duck, and you brought friends." />
    <meta property="og:url" content="%VITE_SITE%" />
    <meta property="og:image" content="%VITE_SITE%og.jpg?v=3" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta property="og:image:alt" content="A big rubber duck with four baby ducks on its head, next to red letters that say David Yen" />
    <meta property="og:site_name" content="David Yen" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="icon" href="./favicon.ico?v=3" sizes="16x16 32x32 48x48" />
    <link rel="icon" href="./favicon.png?v=3" type="image/png" sizes="96x96" />
    <link rel="apple-touch-icon" href="./apple-touch-icon.png?v=3" />
  </head>
  <body class="loading">
    <canvas id="stage" aria-hidden="true"></canvas>

    <header id="hud">
      <button id="home" type="button" title="Back to the start">David Yen</button>
      <p id="title" aria-live="polite"></p>
      <div id="tools">
        <button id="paper" type="button" aria-haspopup="dialog" aria-controls="cv">Résumé <b id="count">0/${Object.keys((await import('../src/cv.mjs')).COUNTED).length}</b></button>
        <button id="sound" type="button" aria-pressed="true" aria-label="Sound"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z" /><path class="waves" d="M15 9c1.6 1.6 1.6 4.4 0 6M17.6 6.6c3 3 3 7.8 0 10.8" /><path class="cross" d="M15.5 9.5l5 5M20.5 9.5l-5 5" /></svg></button>
      </div>
    </header>
    <a id="visit" href="#" target="_blank" rel="noopener" inert><b></b> <span>Open it <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" /></svg></span></a>
    <div id="fact" role="status"></div>
    <div id="caption" aria-live="polite"></div>

    <div id="start">
      <button id="go" type="button"><i></i><span>Loading the shelf</span></button>
      <p id="how"></p>
    </div>
    <div id="pads" aria-hidden="true">
      <button data-pad="left" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7" /></svg></button><button data-pad="right" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7" /></svg></button>
      <button data-pad="quack" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M12.1 9.800c.5-.7.8-1.500.8-2.400a4 4 0 1 0-6.900 2.800c-.5 1.300-1.900 1.900-4 1.300.1 5 3 8.500 7.700 8.500h2.800c3.500 0 5.800-2.200 5.800-5 0-2.300-1.700-3.700-4.200-3.900" /><path d="M12.9 6.600l3.300.9-3.500 1.900" /><path d="M9.300 6.700h.01" /><path d="M19.1 5c1 1.4 1 3.600 0 5M21.900 3.400c1.700 2.400 1.700 5.800 0 8.200" /></svg></button><button data-pad="jump" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M5 15l7-7 7 7" /></svg></button>
    </div>
    <div id="ff" aria-hidden="true"><b><svg viewBox="0 0 44 24"><path d="M20 2v20L2 12zM42 2v20L24 12z" /></svg></b> <span>2012</span></div>

    <main id="cv" aria-label="Résumé">
      <article>
        <button class="x" type="button" aria-label="Back to the shelf">×</button>
        <header>
          <h1>David Yen</h1>
          <p class="lede">Full-stack engineer in Sunnyvale, California. I make big things feel small and slow things feel fast. In TypeScript, mostly, for <span data-fact="years">eleven-plus years</span>.</p>
          <p class="links"><a href="mailto:davidyen1124@gmail.com" data-fact="hello">davidyen1124@gmail.com</a> <a href="./resume.pdf" target="_blank" rel="noopener">Résumé as a PDF</a> <a href="https://github.com/davidyen1124" target="_blank" rel="noopener">GitHub</a></p>
          <p class="note">A tick means the duck has played with it.</p>
        </header>
        <h2>Work</h2>${JOBS.map(job).join('')}
        <h2>After hours</h2>
        <p>Fifty-odd public repositories, made at night, for fun.</p>
        <ul class="projects">${PROJECTS.map((p) => `
          <li data-fact="${p.fact}"><b>${p.name}</b> ${p.text} <span><a href="${p.live}" target="_blank" rel="noopener">Open it</a> <a href="${gh}${p.repo}" target="_blank" rel="noopener">Code</a></span></li>`).join('')}
        </ul>
        <p class="more">And the rest of the pile: ${MORE.map((r) => `<a href="${gh}${r}" target="_blank" rel="noopener">${r}</a>`).join(', ')}.</p>
        <h2>Awards</h2>
        <ul>${AWARDS.map(([f, t]) => `
          <li data-fact="${f}">${t}</li>`).join('')}
        </ul>
        <h2>School</h2>
        <ul><li data-fact="school"><b>B.S. in Computer Science,</b> Tamkang University, Taiwan, 2015.</li></ul>
        <h2>Tools</h2>
        <ul><li data-fact="tools">TypeScript, JavaScript, React, Next.js, Node.js, Python, AWS. One duck.</li></ul>
        <footer>
          <button id="tidy" type="button">Put everything back</button>
          <p class="note">No cookies, no tracking. Models: <a href="https://polyhaven.com" target="_blank" rel="noopener">Poly Haven</a> scans (CC0), a fortune cookie scanned by Frank McMains (CC BY 4.0), and the rest made for this shelf. Sounds: CC0 recordings from Freesound. The kid's voice and the music are synthetic: no real child was recorded. <a href="./licenses.txt">All credits</a></p>
        </footer>
      </article>
    </main>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
`
writeFileSync('index.html', html)
console.log('index.html', html.length)
