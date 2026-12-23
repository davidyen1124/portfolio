// Writes index.html from src/cv.mjs, so the résumé can be read without the game, without JavaScript, and by a search engine.
import { writeFileSync } from 'node:fs'
import { JOBS, PROJECTS, MORE, AWARDS } from '../src/cv.mjs'
const gh = 'https://github.com/davidyen1124/'
const job = (j) => `
        <section class="job">
          <h3>${j.name}</h3>
          <p class="meta">${j.role}<br />${j.when}${j.where ? ` · ${j.where}` : ''}</p>
          ${j.intro ? `<p>${j.intro}</p>` : ''}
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
    <meta name="description" content="Eleven-plus years of full-stack engineering on one very long shelf. You are the rubber duck. Nothing is screwed down." />
    <meta name="theme-color" content="#cfc3ad" />
    <link rel="canonical" href="https://davidyen1124.github.io/portfolio/" />
    <meta property="og:type" content="website" />
    <meta property="og:title" content="David Yen, full-stack engineer" />
    <meta property="og:description" content="His whole career is on a shelf. You are the duck. Nothing is screwed down." />
    <meta property="og:url" content="https://davidyen1124.github.io/portfolio/" />
    <meta property="og:image" content="https://davidyen1124.github.io/portfolio/og.jpg" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="icon" href="./favicon.png" type="image/png" sizes="96x96" />
    <link rel="apple-touch-icon" href="./apple-touch-icon.png" />
  </head>
  <body class="loading">
    <canvas id="stage" aria-hidden="true"></canvas>

    <header id="hud">
      <button id="home" type="button" title="Back to the start">David Yen</button>
      <output id="year" aria-label="Year">2026</output>
      <div id="tools">
        <button id="paper" type="button" aria-haspopup="dialog" aria-controls="cv">Résumé <b id="count">0/${Object.keys((await import('../src/cv.mjs')).COUNTED).length}</b></button>
        <button id="sound" type="button" aria-pressed="true" aria-label="Sound"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z" /><path class="waves" d="M15 9c1.6 1.6 1.6 4.4 0 6M17.6 6.6c3 3 3 7.8 0 10.8" /><path class="cross" d="M15.5 9.5l5 5M20.5 9.5l-5 5" /></svg></button>
      </div>
    </header>
    <p id="damages" hidden><span>Damages</span> <b>$0</b></p>
    <a id="visit" href="#" target="_blank" rel="noopener" inert><b></b> <span>Open the real one <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" /></svg></span></a>
    <div id="fact" role="status"></div>
    <p id="caption" aria-live="polite"></p>

    <div id="start">
      <button id="go" type="button"><i></i><span>Loading the shelf</span></button>
      <p id="how"></p>
    </div>
    <div id="pads" aria-hidden="true">
      <button data-pad="left" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7" /></svg></button><button data-pad="right" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7" /></svg></button>
      <button data-pad="quack" tabindex="-1">quack</button><button data-pad="jump" tabindex="-1"><svg viewBox="0 0 24 24"><path d="M5 15l7-7 7 7" /></svg></button>
    </div>
    <div id="ff" aria-hidden="true"><b>▶▶</b> <span>2012</span></div>

    <section id="bot" role="dialog" aria-label="DavidBot" hidden>
      <button class="x" type="button" aria-label="Close">×</button>
      <p id="said" aria-live="polite"></p>
      <div id="chips"></div>
      <form><input name="q" autocomplete="off" enterkeyhint="send" maxlength="120" placeholder="Ask the robot" aria-label="Ask the robot" /><button type="submit">Ask</button></form>
    </section>

    <main id="cv" aria-label="Résumé">
      <article>
        <button class="x" type="button" aria-label="Back to the shelf">×</button>
        <header>
          <h1>David Yen</h1>
          <p class="lede">Full-stack engineer in Sunnyvale, California. I make big things feel small and slow things feel fast. Mostly in TypeScript, for <span data-fact="years">eleven-plus years</span>.</p>
          <p class="links"><a href="mailto:davidyen1124@gmail.com" data-fact="hello">davidyen1124@gmail.com</a> <a href="./resume.pdf" target="_blank" rel="noopener">Résumé as a PDF</a> <a href="https://github.com/davidyen1124" target="_blank" rel="noopener">GitHub</a></p>
          <p class="note">A tick means the duck has seen it happen. You can read all of it without the duck.</p>
        </header>
        <h2>Work</h2>${JOBS.map(job).join('')}
        <h2>After hours</h2>
        <p>Fifty-odd public repositories. Nobody asked for any of them.</p>
        <ul class="projects">${PROJECTS.map((p) => `
          <li data-fact="${p.fact}"><b>${p.name}</b> ${p.text} <span><a href="${p.live}" target="_blank" rel="noopener">Open it</a> <a href="${gh}${p.repo}" target="_blank" rel="noopener">Code</a></span></li>`).join('')}
        </ul>
        <p class="more">Also in the pile: ${MORE.map((r) => `<a href="${gh}${r}" target="_blank" rel="noopener">${r}</a>`).join(', ')}.</p>
        <h2>Awards</h2>
        <ul>${AWARDS.map(([f, t]) => `
          <li data-fact="${f}">${t}</li>`).join('')}
        </ul>
        <h2>School</h2>
        <ul><li data-fact="school"><b>B.S. in Computer Science,</b> Tamkang University, Taiwan, 2015.</li></ul>
        <h2>Tools</h2>
        <ul><li data-fact="tools">TypeScript, JavaScript, React, Next.js, Node.js, Python, AWS. One duck.</li></ul>
        <footer>
          <button id="tidy" type="button">Tidy the shelf</button>
          <p class="note">No cookies, no tracking, no camera. The webcam is a prop. Models: <a href="https://polyhaven.com" target="_blank" rel="noopener">Poly Haven</a> scans (CC0), a fortune cookie scanned by Frank McMains (CC BY 4.0), and the rest made for this shelf. Sounds: CC0 recordings from Freesound. Voices and music are synthetic. The duck is real. <a href="./licenses.txt">All credits</a></p>
        </footer>
      </article>
    </main>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
`
writeFileSync('index.html', html)
console.log('index.html', html.length)
