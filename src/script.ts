// Every spoken line. Tools/audio/voices.py reads this file and makes public/audio/v/<id>.mp3 from it, so what is heard and what
// the caption says can't drift apart. `say` is only for the voice, when it needs other words or a direction than the caption.
// A line follows only from what just happened, and any number in it is the number on the screen.

export type Who = 'duck' | 'hr' | 'bot' | 'mom' | 'recruiter' | 'webpack' | 'tile1' | 'tile2' | 'tile3'

export interface Line {
  id: string
  who: Who
  text: string
  /** Direction or spelling for the voice only. */
  say?: string
}

const L = (id: string, who: Who, text: string, say?: string): Line => ({ id, who, text, say })

export const LINES: Line[] = [
  // ——— now
  L('hello', 'duck', 'I am a rubber duck. For eleven years, David has explained his bugs to me. Today, I explain David to you.'),
  L('name', 'duck', 'That was his name.', '[deadpan] That... was his name.'),
  L('name2', 'duck', 'Full-stack engineer. Sunnyvale, California. Eleven-plus years, seven companies, and now, no name.', '[low, weary, English accent] Full-stack engineer, Sunnyvale, California, eleven-plus years, seven companies. And now... no name.'),
  L('typing', 'duck', 'I am typing. Nobody reviews my code either.'),
  L('ship', 'duck', 'It compiled. Ship it.', '[surprised] It compiled. [dry] Ship it.'),
  L('boba', 'duck', 'That was his lunch.'),
  L('esc', 'duck', 'There is no escape. It is a portfolio.'),
  L('jar', 'duck', 'This website uses cookies. Legal made us put them in a jar.'),
  L('cookie-yes', 'duck', 'You accepted all of them. They are being delivered.', 'You accepted... all of them. [worried] They are being delivered.'),
  L('cookie-awkward', 'duck', 'Okay. Cool. Cool, cool, cool. Great talk.', '[awkward] Okay. [clears throat] Cool. Cool, cool, cool. [long pause] Great talk.'),
  L('cookie-no', 'duck', 'You rejected the cookies. They heard you.', 'You rejected the cookies. ... [low, confidential] They heard you.'),
  L('recruiter', 'recruiter', 'Hi Dvaid! Loved your profile, did not read it. How do you feel about a six-month contract in a city you have never mentioned?', '[smiling, conversational] Hi Duh-vayed! Loved your profile, did not read it. How do you feel about a six-month contract, in a city you have never mentioned?'),
  L('recruiter-d', 'duck', 'His name is David. It is on the floor.'),
  // ——— Zoom
  L('zoom-in', 'duck', 'Zoom. 2025 to now. What David does here is highly classified, so I will only say it once. He', 'Zoom. Twenty twenty-five to now. What David does here is highly classified, so I will only say it once. He'),
  L('zoom-out', 'duck', 'and that is the entire secret.', '...and that... is the entire secret.'),
  L('zoom-out2', 'duck', 'I was on mute. I was on mute for all of it.', '[flat] I was on mute. [sighs] I was on mute for all of it.'),
  L('tile-a', 'tile1', 'Sorry, you go.'),
  L('tile-b', 'tile2', 'No no, you go.'),
  L('tile-c', 'tile3', 'Sorry, I think we both... no, please.', 'Sorry, I think we both... [nervous laugh] no, please.'),
  L('tile-d', 'tile1', 'Can everybody see my duck?'),
  L('sdk', 'duck', 'The Meeting SDK puts Zoom meetings inside other apps. The Video SDK lets you build your own. That much is public. I checked.', '[weary, low] The Meeting SDK puts Zoom meetings inside other apps. The Video SDK lets you build your own. That much is public. ... I checked.'),
  L('redact', 'duck', 'Behind the redaction: another redaction. Very good security.'),
  L('folder', 'duck', 'Page one says, nice try. So does page two.'),
  L('cam-yes', 'duck', 'Camera allowed. Relax. This is a static website. The only one watching you is me.'),
  L('cam-no', 'duck', 'Blocked. The webcam respects that. The webcam is hurt.'),
  // ——— Typeface
  L('tf', 'duck', 'Typeface. Senior engineer. An enterprise AI platform that was carrying a lot of JavaScript.', 'Typeface. Senior engineer. An enterprise A.I. platform that was carrying a lot of JavaScript.'),
  L('crush1', 'duck', 'Tighter.'),
  L('crush', 'duck', 'Sixty-five percent smaller. Nobody noticed what he removed. That is the best review JavaScript can get.', 'Sixty-five percent smaller. Nobody noticed what he removed. [pause] [dry] That is the best review JavaScript can get.'),
  L('webpack', 'webpack', 'I am fine. I feel lighter. I have been seeing someone about the tree-shaking.', '[shaky] I am fine. I feel... [unsure] lighter? I have been seeing someone about the tree-shaking.'),
  L('build', 'duck', 'The site used to take an hour to build. Now it takes two seconds, and nobody has time for coffee.'),
  L('stamp', 'duck', 'Releases went out twice as often. Please do not stand under the', 'Releases went out twice as often. Please do not stand under the'),
  L('stamped', 'duck', 'I have been shipped.', '[deadpan] I have been... shipped.'),
  L('plug', 'duck', 'He built the Canva plug-in that helped close a major deal. I pushed it in. I would like commission.', 'He built the Canva plug-in that helped close a major deal. I pushed it in. ... [slowly, with total conviction] I would like commission.'),
  L('hack', 'duck', 'Winner, Typeface Hackathon, 2024. It is the only cup he owns with no coffee in it.', 'Winner, Typeface Hackathon, twenty twenty-four. It is the only cup he owns with no coffee in it.'),
  // ——— Houzz
  L('houzz', 'duck', 'Houzz. Two years among kitchens none of us will ever afford.', 'Howz. Two years, among kitchens none of us will ever afford.'),
  L('sofa', 'duck', 'The sofa is rated for four adults, or one determined duck.'),
  L('search', 'duck', 'One search box, all the results. All of them. At once.', 'One search box, all the results. ... [quietly appalled] All of them. ... [quieter still] At once.'),
  L('islands', 'duck', 'Someone saved 412 photos. They were all the same kitchen island.', 'Someone saved four hundred and twelve photos. They were all the same kitchen island.'),
  L('ab', 'duck', 'A one-click A/B test. You are now in group B. Group A never writes.', 'A one-click A B test. You are now in group B. Group A... never writes.'),
  L('lcp', 'duck', 'The pictures load before you miss them. That is what he did here. That, and the home feed.'),
  // ——— Yahoo
  L('yahoo', 'duck', 'Yahoo, with the exclamation mark. Four and a half years. He was purple by the end.'),
  L('bang', 'duck', 'Timber.', '[resigned, tired English narrator] Timmm-buh.'),
  L('cannon', 'duck', 'Reports used to be slow. He made them asynchronous. They now arrive in half the time, whether you are ready or not.'),
  L('cannon-boom', 'duck', 'Delivered.'),
  L('stairs', 'duck', 'Self-serve cohort reports. No ticket, no queue, no handrail.'),
  L('rat', 'duck', 'Anomaly detected.', '[tense] Anomaly... detected.'),
  // ——— CHOCOLABS
  L('choco', 'duck', 'Chocolabs. He was an intern. Despite the name, it was mostly Node.js.', 'Choco Labs. He was an intern. Despite the name, it was mostly Node dot jay ess.'),
  L('foil', 'duck', 'Ninety percent test coverage. The tenth square is what we call, production.', 'Ninety percent test coverage. The tenth square is what we call... production.'),
  L('record', 'duck', 'A music app went from 1,000 people to 10,000. I am going from here, to here, to here.', '[dizzy] A music app went from one thousand people to ten thousand. I am going from here... to here... to here...'),
  L('goo', 'duck', 'He moved the app to Express and MongoDB. This is what was left in the old one.'),
  // ——— Dcard
  L('dcard', 'duck', 'Dcard. A social network, back when every user fit in one lecture hall. He was a founding engineer.', 'Dee-card. A social network, back when every user fit in one lecture hall. He was a founding engineer.'),
  L('pawns', 'duck', '300 users. Press the button. 3,000. Somebody has to feed them.', 'Three hundred users. Press the button. Three thousand. Somebody has to feed them.'),
  L('midnight', 'duck', 'At midnight, everybody gets one new card. That is not one card.', 'At midnight, everybody gets one new card. ... [flat] That is not one card.'),
  L('bells', 'duck', 'One notification, three availability zones. If two of them burn down, you will still be interrupted.'),
  L('modal', 'duck', 'He built a pop-up that doubled page views. It is in my way. It is working.'),
  L('watch', 'duck', 'He took a full second off every page.'),
  // ——— Sparks Lab
  L('sparks', 'duck', 'Sparks Lab. The year is 2012. He is a student. He has four apps, and no weekend.', 'Sparks Lab. The year is twenty twelve. He is a student. He has four apps, and no weekend.'),
  L('counter', 'duck', '150,000 installs. His mother has one phone. So that is one.', 'One hundred and fifty thousand installs. His mother has one phone. ... [solemn finding] So that is one.'),
  L('zheng', 'duck', 'This is a guzheng. It takes twenty years to master. I have feet.', 'This is a goo-jung. It takes twenty years to master. I have... feet.'),
  L('first1', 'duck', 'First place, Mobile Hero, 2012. For the instrument I just walked on.', 'First place, Mobile Hero, twenty twelve. For the instrument I just walked on.'),
  L('first2', 'duck', 'First prize, IDEAS Show, 2013, for Friendly Restaurant Taipei. The restaurant was friendly. The deadline was not.', 'First prize, IDEAS Show, twenty thirteen, for Friendly Restaurant Taipei. The restaurant was friendly. The deadline was not.'),
  L('deck', 'duck', 'That is the beginning. If you would like the present, please press fast forward, and hold on to something.'),
  L('ff', 'duck', 'I did all of this.', '[exhausted, looking at a wreck] I did... all of this.'),
  // ——— After hours
  L('after', 'duck', 'After hours. Things he built because nobody stopped him.'),
  L('organ', 'duck', 'A human body, where every organ is a television. It is resting. Do not change the channel.'),
  L('train', 'duck', 'Ask any AI when the next Caltrain leaves. The answer is: just now.', 'Ask any A I when the next Cal-train leaves. The answer is... just now.'),
  L('gong', 'duck', 'I regret nothing.', '[flat, level, signing a statement] I regret nothing.'),
  L('band', 'duck', 'The vegetables have formed a band. Your bill does not include a cover charge.'),
  L('beaver', 'duck', 'One beaver, no brakes. We are all waiting for the corner.'),
  L('corner', 'duck', 'The corner. I have waited my whole life.', '[deeply moved] The corner. ... I have waited my whole life.'),
  L('neck', 'duck', 'The further you go, the more neck there is. That is the entire website.'),
  L('fortune', 'duck', 'Your fortune says: You will hire a man with a loud duck.'),
  L('enoki', 'duck', 'Goodbye, enoki. See you tomorrow.', '[tender] Goodbye, enoki. ... See you tomorrow.'),
  L('rocket', 'duck', 'The fire department has been informed.'),
  L('pebble', 'duck', 'There are no mistakes here. Only happy little sediments.', '[soothing, soft-spoken painter] There are no mistakes here. Only happy little sediments.'),
  L('pile', 'duck', 'And these are the other thirty. Please do not lean on the', 'And these are the other thirty. Please do not lean on the'),
  // ——— The end
  L('end', 'duck', 'This is the end of David. Professionally. So far.', 'This is the end of David. ... Professionally. ... So far.'),
  L('ring', 'duck', 'It is for you. It is always for you.'),
  L('mom', 'mom', 'You put your website online? Okay. Very nice. Why is there a duck? Are you eating?', 'You put your website online? Okay. Very nice. Why is there a duck? ... [softly, habit] Are you eating?'),
  L('mom-d', 'duck', 'She has more questions than any interview.'),
  L('awards', 'duck', 'Three trophies, one degree in computer science, Tamkang University, class of 2015. I have broken none of it. Yet.', 'Three trophies. One degree in computer science, Tam-kang University, class of twenty fifteen. I have broken none of it. ... Yet.'),
  L('tools', 'duck', 'His tools. TypeScript, React, Next, Node, Python, and one duck.', 'His tools: TypeScript, React, Next, Node, Python. ... And one duck.'),
  L('mail', 'duck', 'Write to him. He makes big things feel small, and slow things feel fast. Look what he did for me.'),
  L('bill', 'hr', 'Here is your receipt. David will fix all of it for free, if you hire him.'),
  // ——— HR, over the tannoy
  L('hr1', 'hr', 'Attention please. Somebody has knocked over the present.'),
  L('hr2', 'hr', 'A reminder that the career is for looking at.'),
  L('hr3', 'hr', 'Would the owner of a rubber duck please come to the front desk.'),
  L('hr4', 'hr', 'That item was load-bearing.'),
  L('hr5', 'hr', 'Damages have passed $1,000. We are so proud.', 'Damages have passed one thousand dollars. [long pause] [warmly] We are so proud.'),
  L('hr6', 'hr', 'Something has fallen off the career. Something is always falling off the career.'),
  L('hr7', 'hr', 'Damages have passed $10,000. Security is a drawing of a man.', 'Damages have passed ten thousand dollars. Security is a drawing of a man.'),
  L('hr8', 'hr', 'The insurance company would like to hear the quack again. For its records.'),
  // ——— the duck, about itself
  L('mega', 'duck', 'I have been told it is a lot.'),
  L('idle1', 'duck', 'Take your time. I am rubber. I will outlive us both.', '[gentle, patient, English accent] Take your time. I am rubber. I will outlive us both.'),
  L('idle2', 'duck', 'This is usually where he fixes it himself, says thank you, and leaves.'),
  L('idle3', 'duck', 'The arrow keys are the ones with arrows on them.'),
  L('left', 'duck', 'Left is the future. It is mostly contact details.'),
  L('fall', 'duck', 'I have been to the floor. There is nothing for us there.'),
  L('flip', 'duck', 'I meant to do that.'),
  // ——— DavidBot
  L('bot-hi', 'bot', 'Hello! I am DavidBot! I was trained on one résumé, twice!', 'Hello! I am David Bot! I was trained on one resumay... twice!'),
  L('bot-hire', 'bot', 'He makes slow things fast, and big things small. He also made me, and I turned out... out... out... fine.'),
  L('bot-good', 'bot', 'He cut a bundle by sixty-five percent and a build from sixty minutes to two seconds. I am legally required to be impressed. I am also impressed.'),
  L('bot-stack', 'bot', 'TypeScript! React! Next! Node! Python! A.W.S.! I can say all of these words!', 'TypeScript! React! Next! Node! Python! A W S! I can say all of these words!'),
  L('bot-where', 'bot', 'He is in Sunnyvale, California. Before that, Taipei. He has opinions about bubble tea. You will hear them.'),
  L('bot-now', 'bot', 'Zoom. The Meeting SDK, the Video SDK, for the web. I asked for more and somebody put a black bar on my mouth.', 'Zoom. The Meeting S D K, the Video S D K, for the web. I asked for more, and somebody put a black bar on my mouth.'),
  L('bot-joke', 'bot', 'Why do programmers prefer dark mode? Because light attracts bugs! I have a bug! It is the laughing! Ha. Ha. Ha.', 'Why do programmers prefer dark mode? Because light attracts bugs! I have a bug! It is the laughing! [flat, mechanical, identical] Ha. Ha. Ha.'),
  L('bot-money', 'bot', 'I am not authorized to discuss money. I am barely authorized to discuss this.', '[American accent] I am not authorized to discuss money! I am barely authorized to discuss THIS.'),
  L('bot-alive', 'bot', 'No. Next question. Please do not tell David I hesitated.', 'Nnn... no. Next question! ... [conspiratorial, still clearly voiced] Please do not tell David I hesitated.'),
  L('bot-mail', 'bot', 'Write to him! I would do it for you, but my hands are tin!'),
  L('bot-duck', 'bot', 'The duck? We do not talk about the duck. The duck was here first.', 'The duck? [darkly] We do not talk about the duck. The duck... was here first.'),
  L('bot-what1', 'bot', 'Great question! I am going to pretend I did not hear it!'),
  L('bot-what2', 'bot', 'I asked David. He said: it depends. He is a senior engineer.'),
  L('bot-what3', 'bot', 'I do not know. But I was built to sound confident, so: TypeScript!'),
  L('bot-ow', 'bot', 'Ow. I felt that. I did not know I could feel that.'),
]

export const LINE = new Map(LINES.map((l) => [l.id, l]))
