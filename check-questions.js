#!/usr/bin/env node
/* Question checkpoint. deploy.sh and the Android build run this first, and stop if it fails.

   1. The bank: no question appears twice anywhere in the game, no empty fields, every category
      has cards, the harder-cards marker sits inside each list, and no challenge card repeats.
   2. The rotation: the Rotation block is cut out of index.html and run as-is (the same code the
      game runs) through thousands of simulated draws per category, over many games, including
      quitting and resuming. It fails if a card ever comes back while an unseen one was still
      available, or if a repeat is not the card asked longest ago.

   Run:  node check-questions.js            (exit code 0 = pass, 1 = fail) */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const SRC = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
const fail = [];

/* ---------- pull the real code and data ---------- */
function cutBlock(startMark, endMark) {
  const a = SRC.indexOf(startMark), b = SRC.indexOf(endMark, a);
  if (a < 0 || b < 0) throw new Error('markers not found: ' + startMark);
  return SRC.slice(a, b + endMark.length);
}
const Rotation = vm.runInNewContext(cutBlock('/* @rotation-start', '/* @rotation-end */') + '\nRotation;');
const sandbox = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'questions.js'), 'utf8'), sandbox);
const Q = sandbox.window.MASAR_Q || {}, HARD = sandbox.window.MASAR_HARD || {}, DUELS = sandbox.window.MASAR_DUELS || [];
const CAT_IDS = [...SRC.matchAll(/\{ id:'([a-z]+)',\s*color:/g)].map(m => m[1]);
if (CAT_IDS.length !== 5) fail.push('expected 5 categories in index.html, found ' + CAT_IDS.length);

/* ---------- 1. the bank ---------- */
const norm = s => String(s).toLowerCase()
  .replace(/[ً-ْـ]/g, '')
  .replace(/[أإآ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
  .replace(/[^\p{L}\p{N}\p{Extended_Pictographic}]+/gu, ' ').trim();
const seenAr = new Map(), seenEn = new Map();
let total = 0;
for (const id of CAT_IDS) {
  const list = Q[id];
  if (!Array.isArray(list) || !list.length) { fail.push('category ' + id + ' has no questions in questions.js'); continue; }
  if (!(HARD[id] > 0 && HARD[id] <= list.length)) fail.push('MASAR_HARD.' + id + ' (' + HARD[id] + ') is outside its list of ' + list.length);
  list.forEach((q, i) => {
    total++;
    const where = id + '[' + i + ']';
    if (!Array.isArray(q) || q.slice(0, 4).some(x => typeof x !== 'string' || !x.trim())) { fail.push('empty field at ' + where); return; }
    for (const [map, txt] of [[seenAr, q[0]], [seenEn, q[2]]]) {
      const k = norm(txt);
      if (map.has(k)) fail.push('duplicate question: "' + txt + '" at ' + where + ' and ' + map.get(k));
      else map.set(k, where);
    }
  });
}
Object.keys(Q).forEach(id => { if (CAT_IDS.indexOf(id) < 0) fail.push('questions.js has a list "' + id + '" that no category uses'); });
const duelSeen = new Map();
DUELS.forEach((d, i) => {
  const k = norm(d[0]);
  if (duelSeen.has(k)) fail.push('duplicate challenge card at ' + i + ' and ' + duelSeen.get(k));
  else duelSeen.set(k, i);
});

/* ---------- 2. the rotation ---------- */
function rng(seed) {
  let x = seed >>> 0 || 1;
  return n => { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; return x % n; };
}
let draws = 0;
for (const id of CAT_IDS) {
  const list = Q[id] || [];
  if (!list.length) continue;
  const rnd = rng(id.length * 104729 + list.length);
  let hist = { n: 0, p: {} };
  const all = list.map((_, k) => k);
  const hardFrom = HARD[id] || list.length;
  const target = list.length * 3 + 7;              // three full trips through the deck and then some
  for (let d = 1; d <= target; d++) {
    // the same call the game makes in pickQ()
    const k = Rotation.choose(all, hist, rnd, rnd(3) < 2 ? (x => x >= hardFrom) : null);
    if (Rotation.played(hist, k)) {
      const unseen = Rotation.fresh(all, hist);
      if (unseen.length) fail.push(id + ' draw ' + d + ': repeated card ' + k + ' while ' + unseen.length + ' unseen were left');
      if (hist.p[k] !== hist.p[Rotation.oldest(all, hist)]) fail.push(id + ' draw ' + d + ': repeat was not the oldest asked card');
    }
    Rotation.mark(hist, k);                        // asked the moment it is drawn
    draws++;
    // every so often the game is closed and reopened: history goes through JSON like localStorage
    if (rnd(25) === 0) hist = JSON.parse(JSON.stringify(hist));
  }
}
const conv = Rotation.fromList([9, 2, 5]);
if (!(conv.p[9] < conv.p[2] && conv.p[2] < conv.p[5] && conv.n === 3)) fail.push('Rotation.fromList does not keep the play order');

/* ---------- report ---------- */
const sizes = CAT_IDS.map(id => (Q[id] || []).length);
console.log('Question checkpoint: ' + CAT_IDS.length + ' categories, ' + total + ' questions, ' + DUELS.length + ' challenge cards; ' + draws + ' simulated draws.');
console.log('Cards per category before any repeat on one device: ' + CAT_IDS.map((id, i) => id + ' ' + sizes[i]).join(', ') + '.');
if (fail.length) {
  console.error('\nFAILED (' + fail.length + '):\n- ' + fail.slice(0, 40).join('\n- ') + (fail.length > 40 ? '\n- ...' : ''));
  process.exit(1);
}
console.log('PASS: no card can repeat before its whole category is used up, and repeats come back oldest first.');
