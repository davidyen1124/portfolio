// Makes the art with Codex CLI's built-in image_gen tool (the imagegen skill), one `codex exec` per image.
// Copied from RiceBallRiot, MomoDanceArcade Tools/gen.mjs (from Zoomies). An entry's `refs` are attached to the run with -i;
// an entry with `edit: true` edits its first ref instead of drawing a new picture.
//
// usage: node Tools/gen.mjs [--force] [-j 4] [name ...]   (default: every entry in art/manifest.mjs)
//        a name ending in * picks every entry that starts with it, e.g. 'book-*'
//        --force re-rolls: the old picture moves to art/rejects/<name>.<n>.png and its log to
//        art/logs/<name>.<n>.jsonl, so every attempt stays on record.
//        --note "..." appends a re-roll note to the brief (what to fix this time).
// Output: art/raw/<name>.png, logs in art/logs/<name>.jsonl
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { ASSETS, CUTOUT, STYLE } from '../art/manifest.mjs'

const ROOT = path.resolve(import.meta.dirname, '..')
const RAW = path.join(ROOT, 'art/raw')
const LOG = path.join(ROOT, 'art/logs')
const REJECTS = path.join(ROOT, 'art/rejects')
const GEN = path.join(os.homedir(), '.codex/generated_images')
for (const d of [RAW, LOG, REJECTS]) fs.mkdirSync(d, { recursive: true })

const argv = process.argv.slice(2)
const force = argv.includes('--force')
const opt = (flag) => (argv.indexOf(flag) >= 0 ? argv[argv.indexOf(flag) + 1] : undefined)
const jobs = Number(opt('-j') || 4)
const note = opt('--note')
const names = argv.filter((a, i) => !a.startsWith('-') && !['-j', '--note'].includes(argv[i - 1]))

const picked = ASSETS.filter((a) => (names.length ? names.some((n) => (n.endsWith('*') ? a.name.startsWith(n.slice(0, -1)) : n === a.name)) : true))
const raw = (name) => path.join(RAW, name + '.png')
const has = (name) => fs.existsSync(raw(name))
// a ref with a slash is a project file (e.g. refs/momo-back.jpg); otherwise another generated picture
const refPath = (ref) => (ref.includes('/') ? path.join(ROOT, ref) : raw(ref))
const hasRef = (ref) => fs.existsSync(refPath(ref))

const HEAD = [
  'Use the imagegen skill with your built-in image_gen tool (NOT the CLI fallback, no API key needed).',
  'Make exactly ONE image_gen call, then reply with just DONE. Do not write code, do not create or edit files, do not ask questions.',
]
const ALPHA = 'This image MUST have a genuinely transparent background (real alpha channel): request a transparent background from image_gen and keep the alpha.'

const brief = (a) =>
  [
    ...HEAD,
    a.refs?.length &&
      (a.edit
        ? 'The first attached image is the EDIT TARGET: edit it with image_gen (built-in edit mode) and change only what the brief says.' +
          (a.refs.length > 1 ? ' Any other attached image is only a reference, described in the brief.' : '')
        : 'The attached image is a REFERENCE, described in the brief. Use it as the reference input image for image_gen; make a new image, do not edit it.'),
    a.transparent ? ALPHA : 'This image is OPAQUE and full-bleed: it fills the whole canvas. Do not make it transparent.',
    '',
    `Canvas: ${a.size}.`,
    '',
    'BRIEF:',
    a.prompt,
    note ? `\nTHIS IS A RE-ROLL. Fix this: ${note}` : '',
    '',
    a.plain ? a.style || '' : STYLE,
    a.transparent && !a.keepPos ? CUTOUT : '',
  ]
    .filter((l) => l !== undefined && l !== false)
    .join('\n')

// Moves the previous attempt (picture and log) aside so a re-roll never loses it.
function shelve(name) {
  let n = 1
  while (fs.existsSync(path.join(REJECTS, `${name}.${n}.png`)) || fs.existsSync(path.join(LOG, `${name}.${n}.jsonl`))) n++
  if (has(name)) fs.renameSync(raw(name), path.join(REJECTS, `${name}.${n}.png`))
  for (const ext of ['jsonl', 'err', 'brief.txt']) {
    const f = path.join(LOG, `${name}.${ext}`)
    if (fs.existsSync(f)) fs.renameSync(f, path.join(LOG, `${name}.${n}.${ext}`))
  }
}

function run(a) {
  return new Promise((resolve) => {
    // --image is variadic, so it goes after the "-" that means "prompt on stdin"
    const images = (a.refs || []).flatMap((ref) => ['-i', refPath(ref)])
    const args = ['exec', '--skip-git-repo-check', '-m', 'gpt-6.2-sol', '-c', 'model_reasoning_effort="low"', '-C', RAW, '--json', '-', ...images]
    const t0 = Date.now()
    const text = brief(a)
    fs.writeFileSync(path.join(LOG, a.name + '.brief.txt'), text + '\n')
    const p = spawn('codex', args, { stdio: ['pipe', 'pipe', 'pipe'] })
    const out = fs.createWriteStream(path.join(LOG, a.name + '.jsonl'))
    let first = ''
    p.stdout.on('data', (d) => {
      if (!first) first = d.toString()
      out.write(d)
    })
    p.stderr.pipe(fs.createWriteStream(path.join(LOG, a.name + '.err')))
    p.stdin.end(text)
    p.on('close', (code) => {
      out.end()
      const tid = (first.match(/"thread_id":"([^"]+)"/) || [])[1]
      const dir = tid && path.join(GEN, tid)
      const pngs = dir && fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith('.png')) : []
      const secs = Math.round((Date.now() - t0) / 1000)
      if (pngs.length) {
        const newest = pngs.map((f) => path.join(dir, f)).sort((x, y) => fs.statSync(y).mtimeMs - fs.statSync(x).mtimeMs)[0]
        fs.copyFileSync(newest, raw(a.name))
        console.log(`ok   ${a.name.padEnd(20)} ${secs}s`)
        resolve(true)
      } else {
        console.log(`FAIL ${a.name.padEnd(20)} exit=${code} ${secs}s thread=${tid}`)
        resolve(false)
      }
    })
  })
}

async function asset(a) {
  if (has(a.name)) {
    if (!force) return
    shelve(a.name)
  }
  const missing = (a.refs || []).find((ref) => !hasRef(ref))
  if (missing) return console.log(`skip ${a.name.padEnd(20)} its reference ${missing} does not exist yet`)
  // one more try if a run comes back without an image
  if (!(await run(a))) await run(a)
}

// an entry waits until the references made in this run are done
const queue = [...picked]
const pending = new Set(queue.map((a) => a.name))
const waits = (a) => (a.refs || []).some((ref) => pending.has(ref))
console.log(`${queue.length} asset(s), ${jobs} at a time`)
await Promise.all(
  Array.from({ length: Math.min(jobs, queue.length) }, async () => {
    while (queue.length) {
      const i = queue.findIndex((a) => !waits(a))
      if (i < 0) {
        await new Promise((r) => setTimeout(r, 500))
        continue
      }
      const a = queue.splice(i, 1)[0]
      await asset(a)
      pending.delete(a.name)
    }
  }),
)
console.log('all done')
