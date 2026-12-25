// The résumé. Facts: public/resume.pdf, except Zoom (AGENTS.md says what may be said). The jokes are obviously jokes.
export const JOBS = [
  { name: 'Zoom', what: 'Where grown-ups wave at each other.', role: '<s>████████</s> Engineer', when: '2025 to now', where: '', did: [
    ['meeting', '<b>Meeting SDK:</b> Zoom meetings and webinars, inside other people’s web apps.'],
    ['video', '<b>Video SDK:</b> video, audio and screen share, with your own buttons around it.'],
    ['redacted', '<s>██████ ███ ████████ ██ ████</s> and that is all he may say.'] ] },
  { name: 'Typeface', what: 'A.I. that makes ads, pictures and emails that look like your brand made them.', role: 'Senior Software Engineer', when: 'Nov 2023 to 2025', where: 'Bay Area', did: [
    ['js', 'Squeezed <b>65%</b> out of the JavaScript bundle with code-splitting and lazy loading. Core Web Vitals went up.'],
    ['build', 'Rebuilt the marketing site and blog on Next.js and GraphQL. With ISR, a build went from <b>60 minutes to 2 seconds</b>.'],
    ['releases', 'Let marketing publish landing pages straight from a CMS. Releases went out <b>twice as often</b>.'],
    ['canva', 'Shipped the <b>Canva plugin</b> that helped close a major enterprise deal.'],
    ['canvas', 'Built rich layout templates and an <b>infinite canvas</b> that many people edit at the same time.'],
    ['sockets', 'Made WebSockets connect only when somebody needs one, which ended the error spikes.'] ] },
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
    ['imusee', 'Took iMusee, a music app, from <b>1,000 to 10,000</b> users…'],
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
const pages = (r) => `https://davidyen1124.github.io/${r}/`
/** After hours, newest first. repo: only where the code is public. */
export const PROJECTS = [
  { id: 'mrt', line: 'f_mrt', name: 'Taipei MRT', live: 'https://taipei-main-station.pages.dev', text: 'A whole Taipei Metro station in the browser. Trains, a rush hour, and one strict rule: no eating.' },
  { id: 'bus', line: 'f_bus', name: 'Taipei Bus', live: 'https://taipei-bus-ride.pages.dev', text: 'A ride on a city bus. The driver is late. Hold on to something.' },
  { id: 'momo', line: 'f_momo', repo: 'momo-sim', name: 'Momo Sim', live: 'https://momo-sim.pages.dev', text: 'You are my cat. Nobody is home. Be bad.' },
  { id: 'rave', line: 'f_rave', repo: 'momo-rave', name: 'Momo Rave', live: pages('momo-rave'), text: 'The same cat, at night, on a rooftop, with speakers.' },
  { id: 'flop', line: 'f_flop', repo: 'flop-fight', name: 'Flop Fight', live: 'https://flop-fight.pages.dev', text: 'Two people. One priority seat. No bones.' },
  { id: 'egg', line: 'f_egg', repo: 'santa-egg-city', name: 'Santa Egg City', live: pages('santa-egg-city'), text: 'Christmas City with one typo, taken seriously. Santa pays for it.' },
  { id: 'pig', line: 'f_pig', repo: 'blue-ribbon-pig', name: 'Blue Ribbon Pig', live: pages('blue-ribbon-pig'), text: 'A picture book about a pig who loves to cook. He reads the menu last.' },
  { id: 'rice', line: 'f_rice', repo: 'rice-ball-riot', name: 'Rice Ball Riot', live: 'https://riceballriot.pages.dev', text: 'The rice balls got out of the soup, and they are fast.' },
  { id: 'bar', line: 'f_bar', repo: 'minibar-panic', name: 'Minibar Panic', live: pages('minibar-panic'), text: 'Sip it. Slip it back. Don’t get charged.' },
  { id: 'cake', line: 'f_cake', repo: 'slice-of-life-crisis', name: 'Slice of Life Crisis', live: pages('slice-of-life-crisis'), text: 'Cut the cake. Blow out the candle. Feel something.' },
]
export const MORE = ['organ-bank', 'tomb-raver', 'joy-of-pebbling', 'suffer-with-me', 'pebble-prime', 'enoki-tomorrow', 'mr-goodchoice', 'rainforest-sounds', 'coffee-day', 'fortune-cookie', 'taiwan-weather-live', 'jiaobei', 'beaver-bounce', 'chinese-band', 'infinite-neck', 'pixel-eyes', 'route66-diary', 'beaveragent', 'citrus-stare', 'suear-mjpeg-over-adb', 'manhattan-loudness', 'chunlian-cam', 'taiko-nights', 'mrt-app', 'cursed-face', 'gut-feel-exchange', 'museum-dot-map', 'inkflow', 'route-cause-analysis', 'caltrain-mcp']
export const AWARDS = [
  ['hackathon', '<b>Winner, Typeface Hackathon 2024,</b> for “Blend with Multi-channel Feeds”.'],
  ['food', '<b>First prize, IDEAS Show 2013,</b> for Friendly Restaurant Taipei.'],
  ['band', '<b>First place, Mobile Hero 2012,</b> for Chinese Band.'],
]
/** The pages one can catch. */
export const PAGES = [...JOBS.flatMap((j) => j.did.map((d) => d[0])), ...AWARDS.map((a) => a[0]), 'school']
