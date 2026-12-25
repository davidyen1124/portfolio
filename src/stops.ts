// The companies, newest first, and what stands on the page before each.
import type { Level } from './level'
import type { Mood } from './paint'
import type { PageText } from './paperway'
import type { World, WorldId } from './world'
import { Zoom } from './levels/zoom'
import { Typeface } from './levels/typeface'
import { Houzz } from './levels/houzz'
import { Yahoo } from './levels/yahoo'
import { Chocolabs } from './levels/chocolabs'
import { Dcard } from './levels/dcard'
import { Sparks } from './levels/sparks'
import { Edge } from './levels/edge'
import { Email } from './levels/email'
import { After } from './levels/after'

export interface Stop { id: WorldId; Level: new (w: World) => Level; line: string; music: string; mood: Mood; page?: PageText; /** Its button on the map. */ map?: [string, string] }
export const OFFICE: Mood = { key: [-0.5, 0.6, 0.6], lit: [1.06, 0.95, 0.8], dark: [0.44, 0.42, 0.66], rim: [0.3, 0.36, 0.66] }
export const STOPS: Stop[] = [
  { id: 'zoom', Level: Zoom, line: 'p_zoom', music: 'zoom', map: ['Zoom', '2025 to now'], mood: { key: [-0.6, 0.75, 0.4], lit: [1, 0.96, 1.08], dark: [0.52, 0.46, 0.8], rim: [0.6, 0.25, 0.5] }, page: { name: 'Zoom', role: 'Engineer', when: '2025 to now', what: 'Where grown-ups wave at each other.', bars: true } },
  { id: 'typeface', Level: Typeface, line: 'p_typeface', music: 'typeface', map: ['Typeface', '2023 to 2025'], mood: { key: [-0.5, 0.7, 0.5], lit: [1.12, 1.03, 0.88], dark: [0.62, 0.52, 0.62], rim: [0.45, 0.32, 0.14] }, page: { name: 'Typeface', role: 'Senior Software Engineer', when: 'Nov 2023 to 2025', what: 'A.I. that makes ads, pictures and emails in your brand’s own style.' } },
  { id: 'houzz', Level: Houzz, line: 'p_houzz', music: 'houzz', map: ['Houzz', '2021 to 2023'], mood: { key: [-0.4, 0.8, 0.45], lit: [1.1, 1.08, 1.02], dark: [0.7, 0.62, 0.84] }, page: { name: 'Houzz', role: 'Software Engineer', when: 'Sep 2021 to Jun 2023', what: 'Where people plan the kitchen they want.' } },
  { id: 'yahoo', Level: Yahoo, line: 'p_yahoo', music: 'yahoo', map: ['Yahoo', '2017 to 2021'], mood: { key: [-0.7, 0.45, 0.6], lit: [1.15, 1, 0.82], dark: [0.68, 0.48, 0.6], rim: [0.45, 0.26, 0.1] }, page: { name: 'Yahoo', role: 'Senior Software Engineer', when: 'Feb 2017 to Sep 2021', what: 'Ads for everybody. And the numbers that say if they worked.' } },
  { id: 'chocolabs', Level: Chocolabs, line: 'p_chocolabs', music: 'chocolabs', map: ['CHOCOLABS', '2014 to 2015'], mood: { key: [-0.3, 0.8, 0.5], lit: [1, 0.96, 1], dark: [0.58, 0.54, 0.78], rim: [0.5, 0.2, 0.42] }, page: { name: 'CHOCOLABS', role: 'R&D Intern', when: 'Jul 2014 to Apr 2015', what: 'Apps from Taipei. No chocolate.' } },
  { id: 'dcard', Level: Dcard, line: 'p_dcard', music: 'dcard', map: ['Dcard', '2013 to 2015'], mood: { key: [0.6, 0.7, 0.1], lit: [0.9, 0.98, 1.08], dark: [0.46, 0.5, 0.76], rim: [0.36, 0.5, 0.8] }, page: { name: 'Dcard', role: 'Founding Engineer', when: 'Dec 2013 to Nov 2015', what: 'Where Taiwan’s college students talk at midnight.' } },
  { id: 'sparks', Level: Sparks, line: 'p_sparks', music: 'sparks', map: ['Sparks Lab', '2012 to 2015'], mood: { key: [0.5, 0.6, 0.6], lit: [1.08, 1.09, 1.12], dark: [0.68, 0.72, 0.96] }, page: { name: 'Sparks Lab', role: 'Indie Android Developer', when: 'Sep 2012 to Nov 2015', what: 'His own Android apps, made between lectures.' } },
  { id: 'desk', Level: Edge, line: '', music: 'edge', map: ['The very beginning', 'before 2012'], mood: { key: [-0.4, 0.8, 0.45], lit: [1.08, 1.06, 1.02], dark: [0.68, 0.6, 0.8] } },
  { id: 'desk', Level: After, line: '', music: 'parade', map: ['After hours', 'ten side projects'], mood: { key: [-0.4, 0.8, 0.45], lit: [1.08, 1.06, 1.02], dark: [0.68, 0.6, 0.8] } },
  { id: 'desk', Level: Email, line: '', music: 'edge', mood: { key: [-0.4, 0.8, 0.45], lit: [1.08, 1.06, 1.02], dark: [0.68, 0.6, 0.8] } },
]
