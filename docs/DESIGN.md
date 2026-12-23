# The Shelf: David Yen's portfolio as a sideways game

**One line.** A career stands on one very long shelf. You are a rubber duck, a flock of baby ducks follows you, and every company's
corner is a toy that does what the company does.

**First ten seconds.** D-A-V-I-D-Y-E-N in heavy enamel letters, a rubber duck beside it. Press Play, walk right, the letters fall over and
baby ducks burst out of them. A kid's voice: "Oopsie. That was his name. BABIES!" Six keycaps (TS, React, Next, Node, Python, AWS) are
trampolines, the laptop types what is walked on until it says IT WORKS!, and the bubble tea makes everybody fast.

**Second version, December 2026, from David's notes.** No damage bill, no gags that have nothing to do with a job (Mom's phone call, HR,
the cookie banner). Every room is rebuilt around two questions: what does the company do, and what did David do there? One voice, an
American kid. Captions light up word by word and lie on the front edge of the shelf, never on the duck. Big buttons.

**Borrowed and not.** A walkable résumé exists as a genre (Robby Leonardi's 2D one, Bruno Simon's 3D car). Not from them: a real shelf with
scanned objects, a talking seven-year-old duck, babies with bodies that climb onto its head and get thrown at things, and every résumé
number acted out by an object.

## How it plays
| | Desktop | Phone |
|---|---|---|
| Walk | ← → or A D, or scroll | ◀ ▶, or swipe |
| Jump (twice) | Space, ↑, W | ⌃ |
| Quack (hold for a bigger one) | X or Enter | the duck button |
| Throw a baby duck at it | click it | tap it |
| Grab | drag anything, the duck too | drag |

- A quack is a real push on everything near. Every fact found bursts into more babies and confetti (30 at most on a phone, 54 on a desk).
- Every quarter of a minute something happens that happens to every engineer: a bug to chase, the servers go down (and so does gravity), a
  Friday release, traffic, scaling up, dark mode, a memory leak (`src/chaos.ts`).
- The résumé counter opens the whole résumé as a normal page at any time. Nothing is locked, nobody has to play.

## Units
1 u = 10 cm. The duck is 1.15 u tall. The lane the duck walks is z = 0; rooms run z −5 (wall) … +2.4 (front edge).
A room is a cubby of the shelf: board, back wall, a divider on each side with a duck-sized arch.

## The rooms, left to right
| id | x | the company | what David did there, as a toy |
|---|---|---|---|
| after1–3 | −124 … −34 | After hours: his side projects, one exhibit each | each one does its thing and offers its link |
| end | −34 … 0 | David | résumé on a clipboard, an envelope to write to him, trophies, diploma, a giant HIRE DAVID button and its party |
| now | 0 … 30 | David | his tools are trampolines, his laptop ships |
| zoom | 30 … 56 | video calls: the duck is on the big screen, live | ZOOM IN and ZOOM OUT resize the duck. Video SDK: MORE, FLIP, COLOR change the call. Meeting SDK: calls appear in the TV, the laptop, the phone. What he does there stays TOP SECRET |
| typeface | 56 … 84 | A.I. that makes ads: MAKE AN AD throws duck ads | the clamp crushes bundle.js by 65 %, `build` turns an hour into two seconds, the stamp ships twice, the plug connects Canva, cursors draw on the shared canvas |
| houzz | 84 … 112 | homes: a sofa, frames, a garden | one search box finds everything (and throws it), kitchen islands rebuild the feed, frames load early, A/B swaps the wall in one click |
| yahoo | 112 … 140 | ads and numbers | the odd one out on the dashboard is a rat, the cannon delivers reports twice as fast, five groups sort themselves |
| choco | 140 … 166 | apps, no chocolate | nine of ten squares are covered, the iMusee record goes 1,000 → 10,000, the Express train takes everybody along |
| dcard | 166 … 192 | college friends at midnight | ×10 turns 300 users into 3,000, one bell rings in three zones, the post viewer doubles page views, the watch takes a second off |
| sparks | 192 … 220 | his own Android apps | four phones fall like dominoes, the counter runs to 150,000 and it rains phones, a guzheng to jump on, two first prizes, and ◀◀ |

Rewind: the ◀◀ key (its arrows point left, the way the duck flies) throws you back through every company, 2012 → now, into After hours. After hours leads to the end, the end leads
to the start. Walking left from the start finds the contact desk at once.

## Voice
One duck, about seven, American. Short words, big feelings, true numbers. It says what the company does or what David did there, and it
follows only from what just happened. No real child was recorded: the voice is designed and spoken by a model on the Mac (`Tools/audio/kid.py`).

## Screen
Top left the name; middle the company and its years, only while you walk in; right the résumé counter and sound. Under it a paper label
with the fact you just earned, and on the left a link when an exhibit has one. The caption: three or four words at a time, the one being
said in yellow. On a phone four buttons of 88 px in one row, the caption between them (above them when the phone is upright).
