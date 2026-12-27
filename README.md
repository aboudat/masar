# مسار (Masar)

Play: https://masar-a8o.pages.dev · Android test APK: https://masar-download.pages.dev

A pass-the-phone trivia board game. Two to four teams race to build a path of chips diagonally
across a hexagon-shaped map, one right answer at a time. Arabic and English, works offline.

Built the same way as [Al Mohtal](https://github.com/aboudat/almohtal) and
[Mob Rush](https://github.com/aboudat/mob-rush): a single vanilla `index.html` with no build step,
a separate `questions.js` bank, shipped as a PWA and wrapped with Capacitor for Android
(`E:\scrumble\masar-android`, off-git).

## How a game runs

0. **Start screen.** Logo, title, Play, and a "how to play" sheet. If a game is in progress, a
   Continue button sits above Play.
1. **Setup.** Two to four teams, each with its own colour and crossing direction. Pick the map size
   (37, 61 or 91 blocks), the answer timer, special blocks, music and sounds. Everything is saved
   on the device.
2. **Rules.** Every game opens on the category legend and the seven steps.
3. **The map.** One big hexagon of blocks, each coloured by the kind of question it asks and marked
   with that category's emblem. Team 1 starts on the lower-left side and crosses to the upper right,
   team 2 starts lower right and crosses to the upper left, so their paths make an X through the
   middle. Team 3 climbs from the bottom to the top through the same middle, and team 4 comes down
   from the top. A solid bar in the team's colour marks its starting side, and the team on turn sees
   its finish line dashed.
4. **A turn.** The team taps a glowing block: anything touching one of its chips, or any block on its
   starting side. The block's category picks the question card.
5. **The card.** The next team takes the phone, flips the card and reads the question out. The
   answer is printed on the card for the reader, who then taps Right or Wrong. Right lays a chip and
   the same team goes again, so a hot streak can run a long way. Wrong passes the turn.
6. **Crossings.** Tapping a block another team holds draws a challenge card (rock paper scissors,
   hold your breath, staring contest, quick-fire maths, and more). Both teams play it out and tap
   the winner. If the challenger wins, the block changes hands and they keep playing.
7. **The win.** The first team with a connected chain of chips from its own side to the far side wins.

## The five categories

Each category is a stop on the route, with its own colour and emblem.

| Colour | Emblem | Name | Questions |
| --- | --- | --- | --- |
| Blue | 🧪 | مختبر (Lab) | Science |
| Yellow | 🐪 | قافلة (Caravan) | Culture and history |
| Red | 🕌 | منارة (Minaret) | Islamic studies |
| Green | 🧩 | لغز (Riddle) | Riddles and quick wits |
| Purple | 🎭 | مسرح (Stage) | Art, film and music, Arabic and international |

## Special blocks

- **Two-colour blocks** (about 12% of the map) let the team choose which of the two questions to take.
- **×2 blocks** (about 9%) need two right answers in a row to claim.
- **Spider-web blocks** (about one in seventeen, never on the rim) are taken with no question,
  but the team draws a web card that bans one category for it for the rest of the game, so its path
  has to go the long way round, and the turn ends. Banned blocks fade out on that team's turns,
  a two-colour block with one banned category offers only the other, and a badge on the turn bar
  shows the ban. A second web swaps the ban for a new category rather than adding one, so a team
  can never be walled in.
- All three can be switched off in setup.

## Game rules baked in

- A team's chips do not have to form one line. Any block touching any of its chips is fair game,
  so a team is never stranded, but only a chain connected to its starting side counts for the win.
- Losing a block in a challenge can cut a team's chain. The cut-off chips stay on the board and
  can be reconnected later.
- Questions are not repeated until every card of that category has been asked. A card counts as
  asked the moment it is drawn, and the game saves right away, so quitting or resuming cannot bring
  it back. That memory is kept on the device across games. Once a whole category has been asked, the
  card asked longest ago comes back first. The rule is the self-contained `Rotation` block in
  `index.html` (`@rotation-start` to `@rotation-end`). **`check-questions.js` is the checkpoint**:
  it runs that exact block through thousands of simulated draws and checks the bank for duplicate
  questions and challenge cards. `deploy.sh` and the Android `build-apk.js` run it first and refuse
  to publish on a failure.
- The bank holds about 710 questions across the five categories, plus 44 challenge cards.
  Each list has an easier part and a harder tail; `MASAR_HARD` marks where the harder cards
  start, and two draws in three come from the harder cards while any are left.
- No challenge card repeats within a game until all 44 have been played.
  **Append new entries at the end of a list and never reorder**, because the "already asked"
  memory stores array positions.
- Riddles do not always translate, so some Riddle entries carry a different riddle in each
  language with the same spirit.
- Team chips use violet, orange, pink and slate, kept clear of the block colours. A chip shows
  the team's initial, or its number when the name is a default or two teams share an initial.
- A game in progress is saved after every move, including a half-answered card, and Continue
  lands back exactly there.
- Randomness uses `crypto.getRandomValues` with modulo rejection, like Al Mohtal.

## Sound

- **Music.** A 68-second loop made with the ElevenLabs music model (`music_v2_5`): oud in maqam
  Hijaz over a darbuka maqsum rhythm with riq and soft bass, about 98 bpm. `make-sfx.py` finds the
  beats and cuts it on whole bars so it repeats without a seam. It drops low on the question card
  and ducks under every clip and result sound.
- **Effects.** Every effect is a recording made with ElevenLabs sound effects
  (`eleven_text_to_sound_v3`), trimmed and levelled by `make-sfx.py`, in `audio/sfx/`. They are
  decoded once into Web Audio buffers. The older synthesised versions are kept in the code only as
  the fallback for the moment before a file has loaded.

  | File | Plays when |
  | --- | --- |
  | `pick` | A block is chosen (a bright oud pluck, then its spoken name) |
  | `alarm` | A team taps a block another team holds |
  | `flip` | The question card turns over |
  | `tick`, `tock` | Each second of the answer timer, alternating |
  | `tick_hot` | Each of the last five seconds |
  | `timeup` | The timer runs out |
  | `right`, `wrong` | The reader taps Right or Wrong |
  | `chip` | A chip lands on a block |
  | `duel` | A crossing: darbuka roll, then the spoken line |
  | `win` | The win: fanfare, then the spoken line |
  | `creep`, `web` | Tapping a web block, and getting caught in it |
- **Voice.** Tapping a block says its category name, and a two-colour block says both. Crossings,
  webs and wins have their own lines. The clips are MP3s in `audio/ar/` and `audio/en/`, played in
  the game's current language. They are generated with ElevenLabs (`eleven_v4`) by
  `make-voice.py` in the owner's own voice, cloned in ElevenLabs ("Masar Host - My Voice"), for both
  languages. The script reads every take back with Whisper and keeps it only when it hears the
  exact words, retrying otherwise. Run `py make-voice.py` (or `py make-voice.py lab win` for some
  clips); the API key lives in `.env`, which is gitignored and never deployed. The Arabic web line
  is the exception: it is the owner's recording run through the ElevenLabs voice changer with the
  same clone, so a full run skips it.

  | Clip | Arabic | English |
  | --- | --- | --- |
  | `lab` | مختبر! | Lab! |
  | `qafila` | قافلة! | Caravan! |
  | `manara` | منارة! | Minaret! |
  | `lughz` | لغز! | Riddle! |
  | `masrah` | مسرح! | Stage! |
  | `duel` | وقت التحدي! | Challenge time! |
  | `web` | علقتم في الشبكة! | Caught in the web! |
  | `win` | مبروك! وصلتم! | Congratulations! You made it! |

- Music and sounds have separate switches in setup. In the game, the speaker at the top of the map
  and of the question card opens a sound panel with a level slider for each: the music, and the game
  sounds (effects and voice). Tapping an icon in the panel mutes just that one, and the levels are
  saved on the device. Audio starts on the first tap (browsers require it) and goes silent when the app is in the background.

## Look and feel

Same system as Al Mohtal: light, dark and auto themes, violet brand (`#6d3bf5`), direction-aware
screen slides, a 3D card flip, and everything collapsing under `prefers-reduced-motion`.

Set pieces: the splash draws a hexagon, a dotted route runs across it from a chip, and a flag goes
up at the far corner. A claimed block's chip drops in. A crossing stamps its challenge card in.
The win rains hexagons in the category colours.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The whole game: screens, board, logic, both languages |
| `check-questions.js` | No-repeat checkpoint, run before every deploy and APK build |
| `make-voice.py` | Regenerates the voice clips with ElevenLabs, Whisper-checked. Not deployed |
| `make-sfx.py` | Regenerates the effects and the music loop with ElevenLabs. Not deployed |
| `questions.js` | Question bank (`MASAR_Q`) and crossing challenges (`MASAR_DUELS`) |
| `audio/ar/`, `audio/en/` | Spoken category names and the crossing, web and win lines |
| `audio/sfx/` | Music loop and sound effects |
| `sw.js` | Service worker, offline cache. **Bump `CACHE` on every deploy** |
| `manifest.json` | PWA manifest |
| `privacy.html` | Privacy policy for the store listings |
| `make-icons.html` | Canvas icon generator. `?bare=512` renders one icon full-page, `?fg=432` the adaptive foreground |
| `icon-192.png`, `icon-512.png` | App icons |
| `.well-known/assetlinks.json` | Digital Asset Links, only needed for a TWA build. **Fingerprints are still empty** |

## Running it locally

```bash
npx serve .
```

`index.html#setup`, `#board`, `#q`, `#duel` and `#win` jump straight to a screen with a
sample mid-game map, for screenshots and quick checks. Note that they overwrite any saved game
on that device.

## Deploying and packaging

Live on Cloudflare Pages at **https://masar-a8o.pages.dev** (project `masar`). Publish with
`./deploy.sh` after bumping `CACHE` in `sw.js`.

The Android test build is a Capacitor wrapper in `E:\scrumble\masar-android` (app id
`com.masar.test`, `npm run apk`). The download page is Cloudflare Pages project `masar-download`.
