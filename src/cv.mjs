// The résumé. Facts: public/resume.pdf, except Zoom (AGENTS.md says what may be said). The words are new, the jokes are obviously jokes.
export const JOBS = [
  { name: 'Zoom', what: 'Where grown-ups wave at each other.', role: '<s>████████</s> Engineer', when: '2025 to now', where: '', did: [
    ['meeting', '<b>Meeting SDK:</b> Zoom meetings and webinars, inside other people’s web apps.'],
    ['video', '<b>Video SDK:</b> video, audio and screen share, with your own buttons around it.'],
    ['', '<s>██████ ███ ████████ ██ ████</s> and that is all he may say.'] ] },
  { name: 'Typeface', what: 'A.I. that makes ads, pictures and emails that look like your brand made them.', role: 'Senior Software Engineer', when: 'Nov 2023 to 2025', where: 'Bay Area', did: [
    ['js', 'Squeezed <b>65%</b> out of the JavaScript bundle with code-splitting and lazy loading. Core Web Vitals went up.'],
    ['build', 'Rebuilt the marketing site and blog on Next.js and GraphQL. With ISR, a build went from <b>60 minutes to 2 seconds</b>.'],
    ['releases', 'Let marketing publish landing pages straight from a CMS. Releases went out <b>twice as often</b>.'],
    ['canva', 'Shipped the <b>Canva plugin</b> that helped close a major enterprise deal.'],
    ['canvas', 'Built rich layout templates and an <b>infinite canvas</b> that many people edit at the same time.'],
    ['', 'Made WebSockets connect only when somebody needs one, which ended the error spikes.'] ] },
  { name: 'Houzz', what: 'Where people plan the kitchen they want.', role: 'Software Engineer', when: 'Sep 2021 to Jun 2023', where: 'Bay Area', did: [
    ['search', 'Built <b>All Results</b>: one search box that looks everywhere. People searched more.'],
    ['feed', 'Rebuilt the home feed from reusable TypeScript parts: make a piece once, use it everywhere.'],
    ['lcp', 'Made photo pages show their photo sooner (<b>LCP</b>) with preconnect and lazy hydration.'],
    ['ab', 'Put A/B hooks into the Prismic CMS. An experiment became <b>one click</b>.'] ] },
  { name: 'Yahoo', what: 'Ads for, like, everybody. And the numbers that say if they worked.', role: 'Senior Software Engineer', when: 'Feb 2017 to Sep 2021', where: 'Bay Area', did: [
    ['async', 'Turned a batch pipeline into async Java services. Reports arrive in <b>half the time</b>.'],
    ['cohort', 'Shipped self-serve cohort reports for Campaign Insights: put people in groups, no ticket needed.'],
    ['anomaly', 'Built a React dashboard for data quality that finds the odd one out <b>in minutes</b>.'] ] },
  { name: 'CHOCOLABS', what: 'Apps from Taipei. No chocolate.', role: 'R&amp;D Intern', when: 'Jul 2014 to Apr 2015', where: 'Taipei', did: [
    ['coverage', 'Wrote the Node.js back end of the “V.S.” forum with <b>90% test coverage</b>.'],
    ['listeners', 'Took iMusee, a music app, from <b>1,000 to 10,000</b> users…'],
    ['express', '…by moving it to Express and MongoDB.'] ] },
  { name: 'Dcard', what: 'Where Taiwan’s college students talk at midnight.', role: 'Founding Engineer', when: 'Dec 2013 to Nov 2015', where: 'Taipei', did: [
    ['growth', 'Re-architected the forum on MongoDB. It grew <b>tenfold, from 300 to 3,000</b> users.'],
    ['modal', 'Built the modal viewer that <b>doubled page views</b>.'],
    ['second', 'Took <b>a full second</b> off every render.'],
    ['push', 'Ran push notifications on Node.js and Redis across <b>three AWS zones</b>.'] ] },
  { name: 'Sparks Lab', what: 'His own Android apps, made between lectures.', role: 'Indie Android Developer', when: 'Sep 2012 to Nov 2015', where: 'Taipei', did: [
    ['apps', '<b>Four</b> published Android apps.'],
    ['installs', '<b>150,000+</b> installs.'] ] },
]
const live = (r) => `https://davidyen1124.github.io/${r}/`
export const PROJECTS = [
  { fact: 'organ', repo: 'organ-bank', name: 'Organ Bank.', live: live('organ-bank'), text: 'A human body where every organ is a television on a concrete wall.' },
  { fact: 'train', repo: 'caltrain-mcp', name: 'Caltrain MCP.', live: 'https://caltrain-mcp-rho.vercel.app', text: 'Train times for your A.I., so it can run for the train instead of you.' },
  { fact: 'gong', repo: 'chinese-band', name: 'Chinese Band.', live: live('chinese-band'), text: 'The app that won in 2012, playable in a browser at last.' },
  { fact: 'goodchoice', repo: 'mr-goodchoice', name: 'Mr. Goodchoice.', live: live('mr-goodchoice'), text: 'Push the blue button and the vegetables sing you a hoedown.' },
  { fact: 'beaver', repo: 'beaver-bounce', name: 'Beaver Bounce.', live: live('beaver-bounce'), text: 'A beaver on a pool float who may one day hit the corner.' },
  { fact: 'neck', repo: 'infinite-neck', name: 'Infinite Neck.', live: live('infinite-neck'), text: 'You scroll. He gets more neck. That is all of it.' },
  { fact: 'fortune', repo: 'fortune-cookie', name: 'Fortune Cookie.', live: live('fortune-cookie'), text: 'A scanned cookie with real physics and unreliable advice.' },
  { fact: 'enoki', repo: 'enoki-tomorrow', name: 'Enoki, Round Trip.', live: live('enoki-tomorrow'), text: 'A mushroom’s life story, told all the way through.' },
  { fact: 'fireworks', repo: 'fireworks', name: 'Fireworks.', live: live('fireworks'), text: 'Click to explode things. The neighbors are fine with it.' },
  { fact: 'pebbling', repo: 'joy-of-pebbling', name: 'Joy of Pebbling.', live: live('joy-of-pebbling'), text: 'A pebble with an afro paints other pebbles on an old VHS tape.' },
]
export const MORE = ['tomb-raver', 'pebble-prime', 'taiko-nights', 'jiaobei', 'coffee-day', 'rainforest-sounds', 'suffer-with-me', 'taiwan-weather-live', 'some-overly-unnecessary-project', 'Facebot', 'mrt-app', 'pixel-eyes', 'citrus-stare', 'cursed-face', 'manhattan-loudness', 'beaveragent', 'ultra-short', 'totp-website', 'bug-match', 'decision-tree', 'winter-solstice', 'cowculator', 'third-time-charm', 'pizza-party', 'bug-bash', 'cat-poop', 'boombox', 'pixel-alchemist', 'eraser-dsl-omg-so-fancy', 'museum-dot-map']
export const AWARDS = [
  ['hackathon', '<b>Winner, Typeface Hackathon 2024,</b> for “Blend with Multi-channel Feeds”.'],
  ['food', '<b>First prize, IDEAS Show 2013,</b> for Friendly Restaurant Taipei.'],
  ['band', '<b>First place, Mobile Hero 2012,</b> for Chinese Band.'],
]
export const COUNTED = Object.fromEntries([...JOBS.flatMap((j) => j.did.map((d) => d[0]).filter(Boolean)), ...PROJECTS.map((p) => p.fact), ...AWARDS.map((a) => a[0]), 'years', 'school', 'tools', 'hello'].map((f) => [f, 1]))
