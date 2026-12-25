import { PROJECTS } from './cv.mjs'
// What a caught page says: a few words, big, and one line under them. Every one of them stands in the résumé (src/cv.mjs).
export const FACTS: Record<string, [string, string]> = {
  meeting: ['Meeting SDK', 'Zoom meetings and webinars inside other people’s web apps.'], video: ['Video SDK', 'Video, audio and screen share, with your own buttons.'], redacted: ['██████ ███', 'He can’t talk about this one.'],
  js: ['65% less JavaScript', 'Code-splitting and lazy loading. Core Web Vitals went up.'], build: ['60 minutes → 2 seconds', 'Site builds, with Next.js, GraphQL and ISR.'], releases: ['Releases, twice as often', 'Marketing publishes its own pages from a CMS.'], canva: ['The Canva plugin', 'It helped close a major enterprise deal.'], canvas: ['An infinite canvas', 'Rich layout templates that many people edit at once.'], sockets: ['WebSockets on demand', 'They connect when somebody needs one. The error spikes ended.'],
  search: ['All Results', 'One search box that looks everywhere. People searched more.'], feed: ['Reusable feed parts', 'The home feed, rebuilt from TypeScript pieces used everywhere.'], lcp: ['Faster photo pages', 'Better LCP, with preconnect and lazy hydration.'], ab: ['One-click experiments', 'A/B hooks in the Prismic CMS.'],
  async: ['Reports in half the time', 'A batch pipeline became async Java services.'], cohort: ['Self-serve cohort reports', 'Put people in groups yourself. No ticket needed.'], anomaly: ['Odd numbers, found in minutes', 'A data-quality dashboard, built in React.'],
  coverage: ['90% test coverage', 'The Node.js back end of the “V.S.” forum.'], express: ['Moved to Express', 'Express and MongoDB, for a music app called iMusee.'], imusee: ['1,000 → 10,000 users', 'iMusee grew ten times.'],
  growth: ['300 → 3,000 users', 'Ten times the students, after a new MongoDB forum.'], modal: ['Page views, doubled', 'With one small window: the modal viewer.'], second: ['A full second faster', 'Off every single render.'], push: ['Push, in three zones', 'Notifications on Node.js and Redis, across three AWS zones.'],
  apps: ['Four Android apps', 'Designed, built and published by one student.'], installs: ['150,000+ installs', 'All four apps together.'], school: ['Computer science, 2015', 'Tamkang University, Taiwan.'],
  hackathon: ['Hackathon winner, 2024', 'Typeface: “Blend with Multi-channel Feeds”.'], food: ['First prize, 2013', 'IDEAS Show: Friendly Restaurant Taipei.'], band: ['First place, 2012', 'Mobile Hero: Chinese Band.'],
  ...Object.fromEntries(PROJECTS.map((p): [string, [string, string]] => [p.id, [p.name, p.text]])),
}
/** Where the pages of after hours lead to. */
export const LINKS = new Map(PROJECTS.map((p) => [p.id, p.live]))
export const GOLD = new Set(['hackathon', 'food', 'band'])
/** How impressed they are: recruiters behind him after so many pages. */
export const BIRDS = [1, 3, 6, 10, 12, 15, 19, 24, 31, 40, 52, 68, 90, 120, 160, 215, 290, 390, 520, 700, 940, 1260, 1640, 2050, 2460, 2850, 3100, 3180, 3207, 3214]
