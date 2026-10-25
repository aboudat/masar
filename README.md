# درب (Darb)

A pass-the-phone trivia board game. Two to four teams race to build a path of chips across a hex
map, one right answer at a time. Arabic and English, works offline.

Built the same way as [Al Mohtal](https://github.com/aboudat/almohtal) and
[Mob Rush](https://github.com/aboudat/mob-rush): a single vanilla `index.html` with no build step,
a separate `questions.js` bank, shipped as a PWA and wrapped as a TWA for Google Play.

## How a game runs

0. **Start screen.** Logo, title, Play, and a "how to play" sheet. If a game is in progress, a
   Continue button sits above Play.
1. **Setup.** Two to four teams, each with its own colour and crossing direction. Pick the map size,
   the answer timer, and whether special blocks are in play. Everything is saved on the device.
2. **Rules.** Every game opens on the colour legend and the seven steps.
3. **The map.** A square field of hexagons, each coloured by the kind of question it asks. Team 1
   starts at the bottom, team 2 at the top, team 3 on the left, team 4 on the right, and each has
   to reach the opposite side. A bar in the team's colour marks its starting side.
4. **A turn.** The team taps a glowing block: anything touching one of its chips, or any block on its
   starting side. The block's colour picks the question card.
5. **The card.** The next team takes the phone, flips the card, reads the question out, shows the
   answer and taps Right or Wrong. Right lays a chip and the same team goes again, so a hot streak
   can run a long way. Wrong passes the turn.
6. **Crossings.** Tapping a block another team holds draws a challenge card (rock paper scissors,
   hold your breath, staring contest, quick-fire maths, and more). Both teams play it out and tap
   the winner. If the challenger wins, the block changes hands and they keep playing.
7. **The win.** The first team with a connected chain of chips from its own side to the far side wins.

## The four colours

| Colour | Name | Questions |
| --- | --- | --- |
| Green | إمام (Imam) | Islamic studies |
| Red | أديب (Adeeb) | Culture and history |
| Yellow | لمّاح (Lammah) | Riddles and quick wits |
| Blue | فهيم (Fahim) | Science |

## Special blocks

- **Two-colour blocks** (about 12% of the map) let the team choose which of the two questions to take.
- **×2 blocks** (about 9%) need two right answers in a row to claim.
- Both can be switched off in setup.

## Game rules baked in

- A team's chips do not have to form one line. Any block touching any of its chips is fair game,
  so a team is never stranded, but only a chain connected to its starting side counts for the win.
- Losing a block in a challenge can cut a team's chain. The cut-off chips stay on the board and
  can be reconnected later.
- Questions are not repeated until every card of that colour has been asked. That memory is
  kept on the device across games, so a family can play many games without repeats.
- The bank holds about 105 questions per colour (420 in all) plus 22 challenge cards.
  **Append new entries at the end of a list and never reorder**, because the "already asked"
  memory stores array positions.
- Riddles do not always translate, so some Lammah entries carry a different riddle in each
  language with the same spirit.
- Team chips use violet, orange, pink and slate, kept clear of the four block colours. A chip shows
  the team's initial, or its number when the name is a default or two teams share an initial.
- A game in progress is saved after every move, including a half-answered card, and Continue
  lands back exactly there.
- Randomness uses `crypto.getRandomValues` with modulo rejection, like Al Mohtal.

## Look and feel

Same system as Al Mohtal: light, dark and auto themes, violet brand (`#6d3bf5`), direction-aware
screen slides, a 3D card flip, and everything collapsing under `prefers-reduced-motion`.

Set pieces: the splash draws four blocks in a climbing path and a chip hops across them to the
last one. A claimed block's chip drops in. A crossing stamps its challenge card in. The win
rains hexagons in the four colours.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The whole game: screens, board, logic, both languages |
| `questions.js` | Question bank (`DARB_Q`) and crossing challenges (`DARB_DUELS`) |
| `sw.js` | Service worker, offline cache. **Bump `CACHE` on every deploy** |
| `manifest.json` | PWA manifest, drives the TWA wrapper |
| `privacy.html` | Privacy policy for the Play listing |
| `make-icons.html` | Canvas icon generator. `?bare=512` renders one icon full-page for screenshots |
| `icon-192.png`, `icon-512.png` | App icons |
| `.well-known/assetlinks.json` | Digital Asset Links. **Fingerprints are still empty** |

## Running it locally

```bash
npx serve .
# or
python -m http.server 8000
```

`index.html#setup`, `#board`, `#q`, `#duel` and `#win` jump straight to a screen with a
sample mid-game map, for screenshots and quick checks. Note that they overwrite any saved game
on that device.

## Deploying and packaging

Same as Al Mohtal: Netlify for the live origin, GitHub Pages from `main` for iPhone testing
(Safari, Share, Add to Home Screen), and Bubblewrap for the Play build. `assetlinks.json` assumes
the package name `app.netlify.darb.twa`. Confirm it against the Bubblewrap config and paste in the
signing fingerprints before the first release.
