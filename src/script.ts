// Every spoken line. One voice: a rubber duck who is seven. Tools/audio/kid.py reads this file and makes public/audio/v/<id>.mp3 and the time of
// every word, so what is heard and what lights up can't drift apart. `say` is only for the voice, when it needs another spelling.
// Rules: what the company does, or what David did there, in words a first-grader would use. The numbers are the résumé's. Under twelve words if it can be.

export interface Line { id: string; text: string; /** Spelling for the voice only. Same number of words. */ say?: string }
const L = (id: string, text: string, say?: string): Line => ({ id, text, say })

export const LINES: Line[] = [
  // ——— David
  L('hello', 'Hi! I’m a duck! This is David! He builds websites. Let’s go!'),
  L('name', 'Oopsie. That was his name. BABIES!', 'Oopsie. That was his name! BABIES!!'),
  L('years', 'He did computers for eleven years! I’m only seven.'),
  L('throw', 'You can throw them! They like it!'),
  L('stack', 'David is full stack. Look! Now I’m full stack too!'),
  L('k0', 'TypeScript!', 'Type-script!'),
  L('k1', 'React!'),
  L('k2', 'Next!'),
  L('k3', 'Node!'),
  L('k4', 'Python!'),
  L('k5', 'AWS!', 'A-W-S!'),
  L('tools', 'Those are his tools! They’re really bouncy!'),
  L('typing', 'I’m coding! I’m coding! I’m coding!'),
  L('ship', 'It works! Ship it!'),
  L('boba', 'Bubble tea! Uh oh. I feel really, really FAST!', 'Bubble tea! Uh oh. I feel really, really FAST!!'),
  // ——— Zoom
  L('zoom', 'This is Zoom! It’s where grown-ups wave at each other.'),
  L('big', 'Zoom in! I’m HUGE!', 'Zoom in! I’m huge!'),
  L('small', 'Zoom out! Now I’m teeny tiny!'),
  L('meeting', 'He puts Zoom inside other apps. Boop! There’s a meeting in the TV!', 'He puts Zoom inside other apps. Boop! There’s a meeting in the T-V!'),
  L('video', 'You can build your own Zoom! With your own buttons!'),
  L('me', 'That’s me! And me! And me! And me!'),
  L('unmute', 'I was on mute. Did you hear my song?'),
  L('secret', 'What does David do here? Shh! It’s a secret!'),
  L('secret2', 'It’s a duck! I knew it!'),
  // ——— Typeface
  L('typeface', 'This is Typeface! A computer makes ads for big companies!', 'This is Type-face! A computer makes ads for big companies!'),
  L('ads', 'I only asked for one ad!'),
  L('squish', 'That’s too much JavaScript! Squish it! Squish it!', 'That’s too much Java-Script! Squish it! Squish it!'),
  L('js', 'Sixty-five percent smaller! Now it goes super fast!'),
  L('build', 'Building the website took a whole hour. Now it takes two seconds!'),
  L('releases', 'New pages! Twice as many! Stamp! Stamp! Stamp!'),
  L('stamped', 'Ow! I got shipped!', 'Ow! I got shipped!'),
  L('canva', 'He made a plug-in for Canva! It helped win a really big customer!'),
  L('canvas', 'Everybody can draw on the same page! At the same time!'),
  L('hackathon', 'He won the hackathon! First place!'),
  // ——— Houzz
  L('houzz', 'This is Houzz! It’s for making your home pretty!', 'This is Howz! It’s for making your home pretty!'),
  L('sofa', 'Boing! Boing! Again! Again!'),
  L('search', 'One search finds everything! Everything! Every... oh no.'),
  L('feed', 'He makes one piece, and then you use it everywhere! Look out!'),
  L('lcp', 'The pictures are already here! He made them super fast!'),
  L('ab', 'Option A! Option B! One click! B has GIANT babies!'),
  // ——— Yahoo
  L('yahoo', 'Yahoo! They show ads to, like, everybody!'),
  L('bang', 'Uh oh. Timber!'),
  L('async', 'Reports were so slow! Now they come twice as fast!'),
  L('ride', 'Three! Two! One! Woohoo!', 'Three! Two! One! Woo-hoo!'),
  L('cohort', 'You put people in groups! All by yourself! Whoa!'),
  L('anomaly', 'One of those is NOT a duck! Get it!', 'One of those is not a duck! Get it!'),
  L('caught', 'We found the weird one! In, like, two minutes!'),
  // ——— CHOCOLABS
  L('choco', 'Chocolabs! They make apps. Not chocolate. Okay, a little chocolate.', 'Choco-labs! They make apps. Not chocolate. Okay, a little chocolate.'),
  L('coverage', 'Ninety percent is tested! That one isn’t. I touched it.'),
  L('imusee', 'This app plays music! I’m so dizzy!'),
  L('listeners', 'One thousand people! Now ten thousand people! Everybody dance!'),
  L('express', 'He moved it all to Express! Choo choo! Get on!'),
  // ——— Dcard
  L('dcard', 'This is Dcard! College kids in Taiwan make friends here!', 'This is Dee-card! College kids in Taiwan make friends here!'),
  L('growth', 'Three hundred people! Press it! Three thousand people!'),
  L('midnight', 'It’s midnight! Everybody gets a new friend!'),
  L('push', 'Ding! Ding! Ding! Three places at once!', 'Ding. Ding. Ding. Three places at once!'),
  L('modal', 'Read one! Now the next one! And the next one!'),
  L('second', 'He made it one whole second faster! Look! Backwards!'),
  // ——— Sparks Lab
  L('sparks', 'Sparks Lab was all his! He was still in school!'),
  L('apps', 'He made four apps! One, two, three, four. Oops.'),
  L('installs', 'A hundred and fifty thousand phones got them! Heads up!'),
  L('band', 'This app plays Chinese music! It won first place!'),
  L('food', 'His restaurant app won first prize, too!'),
  L('deck', 'This is the very beginning! Press that! Hold on tight!'),
  L('ff', 'Whoa! Can we do that again?'),
  // ——— After hours
  L('after', 'He makes this stuff at night! Just for fun!'),
  L('organ', 'It’s a body made of TVs! The heart is on!', 'It’s a body made of T-Vs! The heart is ON!'),
  L('train', 'This one tells your A.I. when the train comes!', 'This one tells your A-I when the train comes!'),
  L('gong', 'GONG! I can still hear it.', 'Gong! I can still hear it.'),
  L('goodchoice', 'The vegetables are singing! Why are they singing?'),
  L('beaver', 'Go in the corner! Go in the corner!'),
  L('corner', 'He did it! He did it! He did it!'),
  L('neck', 'His neck gets longer. That’s it. That’s the whole website!'),
  L('fortune', 'There’s a secret in the cookie! Crack it!'),
  L('enoki', 'Bye-bye, mushroom! See you tomorrow!'),
  L('fireworks', 'Fireworks! Click, click, click, BOOM!', 'Fireworks! Click, click, click, boom!'),
  L('pebbling', 'He’s a rock. He paints other rocks. I love him.'),
  L('pile', 'And this is everything else! Don’t lean on it. Oops.'),
  // ——— the end
  L('end', 'That’s David! That’s all of him! Now press the big one!'),
  L('awards', 'Three first places! One! Two! Three!', 'Three first places! One, two, three!'),
  L('school', 'He went to college in Taiwan! For computers!'),
  L('mail', 'Write him a letter! Say hi from me!'),
  L('hire', 'You pressed it! You pressed it! PARTY!', 'You pressed it! You pressed it! Party!'),
  // ——— what happens to every engineer
  L('c-bug', 'A bug! A bug! Everybody get the bug!'),
  L('c-bug2', 'We got the bug!'),
  L('c-down', 'The server is down! Wait. Now everything is up!'),
  L('c-friday', 'Uh oh! He pushed on a Friday!'),
  L('c-scale', 'Scale up! Scale up! I’m so big!'),
  L('c-dark', 'Dark mode! Dance party!', 'Dark mode! DANCE PARTY!!'),
  L('c-leak', 'Memory leak! It’s everywhere!'),
  L('c-traffic', 'So many users! So many users!'),
  // ——— the duck, about itself
  L('mega', 'QUACK! That was me.', 'Quack! That was me.'),
  L('held', 'Hey! Put me down! No, wait. Higher!'),
  L('idle1', 'Are you still there? Poke something!'),
  L('idle2', 'Come on! There’s so much more stuff!'),
  L('flip', 'I totally meant to do that.'),
]
export const LINE = new Map(LINES.map((l) => [l.id, l]))

/** What the small ones shout, all over each other. Not written down on the screen. */
export const BARKS: Record<string, string[]> = {
  kid: ['Hey!', 'Hee hee hee!', 'Boop!', 'Hi!', 'Ow!'],
  whee: ['Wheeee!', 'Woo hoo!', 'Whoa!'],
  yay: ['Yay!', 'Again! Again!', 'Yaaaay!'],
  uhoh: ['Uh oh!', 'Oh no!', 'Aaaah!'],
}
