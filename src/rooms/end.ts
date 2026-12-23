// The end, which is next to the beginning. Three cups, a diploma, his tools, a letter to write, and the biggest button on the shelf.
import * as THREE from 'three'
import { Room } from '../stage'
import { after, fact, once } from '../game'
import type { Thing } from '../phys'
import { duck } from '../duck'
import { babies } from '../babies'
import { people, type Flock } from '../flock'
import { sound } from '../sound'
import { F, cover, paper, pic, print, text } from '../prints'
import { view } from '../gfx'
import { button } from '../gadgets'
import { read } from '../hud'
import { burst, type Sheets } from '../fx'
import { breathe } from '../warm'
import { coarse, pick, rnd } from '../util'

const JOY = [['#ff5d73', '#ffd1d8', '#fff'], ['#ffd257', '#fff3c0', '#ff9a2e'], ['#6fd3ff', '#fff', '#9a8bff'], ['#8dff9a', '#fff', '#ffe36a']], BIG = 27.6
export class End extends Room {
  models = ['envelope', 'clipboard', 'trophy', 'rosette', 'toolchest', 'button', 'succulent', 'pawn']
  noises = ['clap', 'paper', 'metal', 'whoosh', 'party', 'cheer', 'boom', 'boom2', 'gong', 'inflate']
  label: [string, string] = ['HIRE DAVID', 'davidyen1124@gmail.com']
  title: [string, string] = ['That was David', 'say hi!']
  music = 'credits'
  lines = ['end', 'awards', 'mail', 'school', 'hire']
  spots: [number, number, string][] = [[3.4, 3, 'end'], [14, 1.6, 'mail'], [17.2, 1.4, 'awards'], [21.4, 1.6, 'school']]
  real: [number, number, string][] = [[14, 2.4, 'mail'], [BIG, 3.6, 'mail']]
  private letter!: Thing; private big!: Thing; private party = 0; private boomT = 0; private folk!: Flock; private paper!: Sheets; private pour = 0; private jump = 0

  async build() {
    await breathe()
    // the résumé, on paper
    const board = this.put('clipboard', { at: [8.0, 0, -2.6], tilt: [78, 0, 0], scale: 1.5, kind: 'fixed', mass: 1, sound: 'wood', blob: false }); board.solid = true
    this.sign(2.3, 2.0, 0.03, print(690, 600, (g, w, h) => {
      paper(g, w, h, '#fbf7ec', 0.4); text(g, 'David Yen', 60, 150, 118, { font: F.serif, italic: true, weight: 400 }); text(g, 'Résumé', 60, 216, 50, { weight: 800, color: '#c4161c' }); g.fillStyle = '#2b2722'
      ;[0.8, 0.62, 0.7, 0, 0.74, 0.5, 0.66, 0.4].forEach((l, i) => l && g.fillRect(60, 262 + i * 40, (w - 120) * l, 14))
    }).tex, { at: [8.0, 0.08, -2.42], tilt: [-12, 0, 0], kind: 'fixed', mass: 1, sound: 'paper', blob: false }).onPoke = () => { read(true); return true }
    board.onPoke = () => { read(true); return true }

    await breathe()
    // write to him
    this.letter = this.put('envelope', { at: [13.6, 0, -1.6], turn: -5, scale: 1.25, kind: 'fixed', mass: 3, sound: 'paper' }); this.letter.solid = true
    this.face(this.letter, 'print', print(850, 550, (g, w, h) => {
      paper(g, w, h, '#e7cfa2', 0.6); text(g, 'David Yen', 60, 250, 132, { font: F.serif, italic: true, weight: 400 }); text(g, 'davidyen1124@gmail.com', 60, 350, 62, { weight: 700, max: w - 110 }); text(g, 'Sunnyvale, California', 60, 430, 50, { weight: 500 })
      g.fillStyle = '#f7f1e2'; g.fillRect(w - 170, 34, 128, 152); g.fillStyle = '#f6b22c'; g.fillRect(w - 158, 46, 104, 128); g.fillStyle = '#fff3d0'; g.beginPath(); g.ellipse(w - 106, 124, 34, 26, 0, 0, 7); g.arc(w - 88, 92, 18, 0, 7); g.fill()
    }))
    const wave = () => { sound.hit('paper', this.letter.x); this.letter.jiggle(1.2); this.paper.emit(12, this.letter.x, 2, -1, 0, 11, 1, 6); fact('hello'); once('mail', { wait: 4 }) }
    this.letter.onPoke = () => { wave(); return true }; this.letter.onQuack = (f) => { if (f > 2) wave(); return false }

    await breathe()
    // three first places
    ;[[17.1, 'HACKATHON', 'Typeface · 2024'], [19.1, 'IDEAS SHOW', '1st · 2013'], [21.1, 'MOBILE HERO', '1st · 2012']].forEach(([x, a, b], i) => {
      const t = this.put('trophy', { at: [x as number, 0.8, -2.7], scale: 0.86, turn: [6, 0, -8][i], mass: 3, sound: 'metal', shape: 'hull' })
      this.face(t, 'print', print(420, 150, (g, w, h) => { g.fillStyle = '#c9a45a'; g.fillRect(0, 0, w, h); text(g, a as string, w / 2, 70, 58, { align: 'center', max: 390, weight: 800 }); text(g, b as string, w / 2, 130, 48, { align: 'center', max: 390 }) }))
    })
    this.card('diploma', print(960, 648, (g, w, h) => {
      paper(g, w, h, '#f6efdc', 0.7); g.strokeStyle = '#a98a4e'; g.lineWidth = 6; g.strokeRect(34, 34, w - 68, h - 68); g.lineWidth = 2; g.strokeRect(46, 46, w - 92, h - 92)
      text(g, 'Tamkang University', w / 2, 168, 88, { font: F.serif, weight: 400, align: 'center' }); text(g, 'David Yen', w / 2, 322, 128, { font: F.serif, italic: true, weight: 400, align: 'center' }); text(g, 'B.S. Computer Science', w / 2, 430, 68, { font: F.serif, weight: 400, align: 'center' }); text(g, '2015', w / 2, 520, 60, { font: F.serif, weight: 400, align: 'center' })
      g.fillStyle = '#b3261e'; g.beginPath(); for (let i = 0; i < 40; i++) { const a = (i / 40) * 6.283, r = i % 2 ? 46 : 54; g.lineTo(w - 140 + Math.cos(a) * r, h - 130 + Math.sin(a) * r) } g.fill()
    }))
    const boss = await pic('boss')
    this.card('thanks', print(1120, 718, (g, w, h) => { g.fillStyle = '#ffd257'; g.fillRect(0, 0, w, h); cover(g, boss, w - 520, 40, 480, h - 80, 0.5, 0.3); text(g, 'Your site', 56, 230, 118, { weight: 850, max: 500 }); text(g, 'could be', 56, 350, 118, { weight: 850, max: 500 }); text(g, 'this fun.', 56, 470, 118, { weight: 850, max: 500 }); text(g, 'Press it  →', 56, 634, 84, { color: '#c4161c', weight: 800 }) }))

    await breathe()
    // the tools, one more time
    this.put('toolchest', { at: [24.0, 0, -3.3], scale: 0.62, turn: -6, kind: 'fixed', mass: 14, sound: 'metal' }).solid = true
    ;['TypeScript', 'React', 'Next.js', 'Node.js', 'Python', 'AWS'].forEach((n, i) => { const p = print(300, 90, (g, w, h) => { paper(g, w, h, '#f7f1e2', 0.3); text(g, n, w / 2, 64, 62, { align: 'center', max: w - 20, weight: 800 }) }); this.sign(1.35, 0.4, 0.06, p.tex, { at: [22.6 + (i % 3) * 1.5, 0.0, 0.95 + (i > 2 ? 0.62 : 0)], tilt: [-68, rnd(-9, 9), 0], mass: 0.15, sound: 'tiny', blob: false }, 0, '#d8ccb0').body?.sleep() })

    await breathe()
    // go on
    this.folk = await people(this.id)
    this.paper = this.leaves(null, 0.34, 0.24, coarse ? 90 : 200, '#ffd257')
    this.big = button(this, BIG, 0, '#e0232f', 'HIRE DAVID', () => this.hire(), { scale: 2.7, again: 2.2 })
    this.put('succulent', { at: [31.6, 0, -3.6], mass: 1.6, sound: 'ceramic', shape: 'hull' })
  }
  private hire() {
    this.party = 9; this.boomT = 0; this.pour = coarse ? 36 : 80; once('hire', { urgent: true }); view.shake = 0.35; view.punch = 0.1; sound.hit('gong', this.big.x, 0.8, 1.3); sound.hit('party', this.big.x); sound.hit('cheer', this.big.x); fact('hello'); fact('school')
    babies.burst(coarse ? 14 : 26, this.big.x, 2.4, 0, 17); babies.dance = 10; if (duck.ground === this.big || Math.abs(duck.x - this.big.x) < 1.6) duck.launch(rnd(-3, 3), 25)
    void sound.play('hoedown', 1.1); after(10, () => { if (this.live) void sound.play(this.music) })
  }
  tick(h: number) {
    if (this.near(21.2, 1.2)) fact('school')
    if (this.near(13.6, 1.2)) fact('hello')
    if (this.pour > 0) { this.pour--; this.folk.drop(this.x0 + BIG + rnd(-8, 8), rnd(8, 11), rnd(-2.4, 1.4), rnd(-2, 2), -4, 0) }
    if (this.party > 0) {
      this.party -= h
      if ((this.boomT -= h) < 0) { this.boomT = rnd(0.2, 0.45); const x = this.x0 + BIG + rnd(-6.5, 5), y = rnd(3.4, 6.4); burst(x, y, -2.4, coarse ? 50 : 90, 10, pick(JOY), 1.5, 0.17, -5); sound.hit(Math.random() < 0.5 ? 'boom' : 'boom2', x, 0.55, rnd(0.9, 1.3)); this.paper.emit(8, x, 7.5, rnd(-2, 1), 0, -1, 0, 5) }
      if ((this.jump -= h) < 0) { this.jump = 0.42; this.folk.each((b, p) => { if (p.y < 1) { const v = b.linvel(); b.setLinvel({ x: v.x + rnd(-1, 1), y: rnd(5, 9), z: v.z }, true) } }) }
    }
  }
  tidy() { this.party = this.pour = 0 }
}
void THREE
