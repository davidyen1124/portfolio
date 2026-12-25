// a player for the checks: looks ahead like a person, presses the real keys
window.bot = async () => {
  const at = (f) => performance.getEntriesByType('resource').map((e) => e.name).filter((n) => n.includes(f)).at(-1); const { game } = await import(at('/src/main.ts')); const { input } = await import(at('/src/input.ts')); window.G = game; window.I = input
  const key = (t, c) => dispatchEvent(new KeyboardEvent(t, { code: c, key: c, bubbles: true })); let up = 0, down = 0, wait = 0; window.log = []; let last = '', lb = 0
  const f = () => {
    requestAnimationFrame(f); if (!window.botOn || game.phase !== 'run') return; const r = game.r, L = game.level(), now = performance.now()
    if (up && now > up) { key('keyup', 'Space'); up = 0 } if (down && now > down) { key('keyup', 'ArrowDown'); down = 0 }
    if (r.state !== last) { last = r.state } if (game.caught !== lb) { lb = game.caught; log.push('caught at ' + (L ? (r.x - L.x0).toFixed(1) : 'page')) }
    if (r.state === 'caught' && now > wait) { wait = now + 120; key('keydown', 'Space'); key('keyup', 'Space') }
    if (!L || now < wait) return; const jump = (ms) => { key('keydown', 'Space'); up = now + ms; wait = now + 130 }
    const lowAhead = L.walls.find((w) => w.live && w.y0 > r.y + 0.42 && w.y0 < r.y + 1.4 && w.x0 > r.x - 0.2 && w.x0 - r.x < 1.6)
    if (r.grounded) {
      if (lowAhead) { if (!down) { key('keydown', 'ArrowDown'); down = now + (lowAhead.x1 - r.x) / 6 * 1000 + 120 } return }
      const v = Math.max(4, r.vx), here = r.y, near = L.under(r.x + v * 0.11 + 0.15, here + 0.45), front = L.walls.find((w) => w.live && w.y0 < here + 0.4 && w.y1 > here + 0.5 && w.x0 > r.x && w.x0 - r.x < v * 0.28 + 0.4)
      if (front || !near || near.y < here - 1.6) { let to = null; for (let x = r.x + v * 0.3; x < r.x + 7; x += 0.3) { const g = L.under(x, here + 3); if (g && (!front || x > front.x0)) { to = { x, y: g.y }; break } } const hook = L.hooks.find((h) => h.live && h.x > r.x && h.x - r.x < 5); const d = to ? to.x - r.x : 9, h = to ? to.y - here : 2; if (!hook && to && h < -1.2 && d < 1.5) return; jump(hook ? 420 : Math.min(430, Math.max(90, 60 + Math.max(0, h + 0.3) * 150 + Math.max(0, d - 2.5) * 90))) }
      else { const p = L.pages.find((p) => !p.got && !p.gone && p.x - r.x > 0 && p.x - r.x < 2.6 && p.y > here + 1.7); if (p) jump(160 + (p.y - here - 1.7) * 160) }
    } else if (r.state === 'air') { const h = L.hooks.find((h) => h.live && h.x > r.x - 0.4 && Math.hypot(h.x - r.x, h.y - r.y - 1) < 2.7); if (h && r.vy < 5) jump(60) }
    if (game.items.bananas > 1 && game.flock.gap < 2.2 && Math.random() < 0.02) { key('keydown', 'KeyX'); key('keyup', 'KeyX') }
  }
  f(); return true
}
