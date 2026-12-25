// Why an answer is the right one, in the words of somebody who has sat there; every number comes from data/odds.json.
import { answer, total, worth, CHART, UPS } from './strategy.js';
export const NAME = { S: 'Stand', H: 'Hit', D: 'Double', P: 'Split', R: 'Surrender' };
const ING = { S: 'Standing', H: 'Hitting', D: 'Doubling', P: 'Splitting', R: 'Surrender' };
export const upName = (u) => (u === 1 ? 'an ace' : u === 8 ? 'an 8' : `a ${u}`);
const Up = (u) => upName(u).replace(/^a/, 'A');
const PAIR = { 1: 'Aces', 2: 'Twos', 3: 'Threes', 4: 'Fours', 5: 'Fives', 6: 'Sixes', 7: 'Sevens', 8: 'Eights', 9: 'Nines', 10: 'Tens' };
export const holds = (cards, up, canSplit = true) => {
  const { v, soft } = total(cards), pair = canSplit && cards.length === 2 && worth(cards[0].r) === worth(cards[1].r);
  return `${pair ? 'A pair of ' + PAIR[worth(cards[0].r)].toLowerCase() : soft ? 'Soft ' + v : 'Hard ' + v} against ${upName(up)}`;
};
export const RULE = {
  h8: '8 or less: always hit.', h9: '9: double against 3 to 6, else hit.', h10: '10: double against 2 to 9, else hit.', h11: '11: double against everything but an ace.',
  h12: '12: stand against 4, 5 and 6, else hit.', h13: '13: stand against 2 to 6, else hit.', h14: '14: stand against 2 to 6, else hit.',
  h15: '15: stand against 2 to 6, surrender to a 10, else hit.', h16: '16: stand against 2 to 6, surrender to 9, 10 and ace, hit 7 and 8.', h17: 'Hard 17 or more: always stand.',
  s13: 'Ace and 2: double against 5 and 6, else hit.', s14: 'Ace and 3: double against 5 and 6, else hit.', s15: 'Ace and 4: double against 4 to 6, else hit.', s16: 'Ace and 5: double against 4 to 6, else hit.',
  s17: 'Ace and 6: double against 3 to 6, else hit.', s18: 'Ace and 7: double 3 to 6, stand on 2, 7 and 8, hit 9, 10 and ace.', s19: 'Ace and 8: always stand.', s20: 'Ace and 9: always stand.',
  p2: 'Twos: split against 2 to 7, else hit.', p3: 'Threes: split against 2 to 7, else hit.', p4: 'Fours: split against 5 and 6, else hit.', p5: 'Fives are a 10: double against 2 to 9, else hit.',
  p6: 'Sixes: split against 2 to 6, else hit.', p7: 'Sevens: split against 2 to 7, else hit.', p8: 'Eights: always split.', p9: 'Nines: split, but stand against 7, 10 and ace.', p10: 'Tens: never split.', p1: 'Aces: always split.',
};
const count = (n) => ['none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][n];

export function why(key, odds, v) {
  const [row, us, n] = key.split(':'), u = +us, t = +row.slice(1), kind = row[0];
  const act = CHART[row][UPS.indexOf(u)], b = Math.round(odds.bust[u] * 100), makes = 100 - b, U = Up(u), weak = u >= 2 && u <= 6;
  v ??= t;
  if (n) {
    if (act === 'R') {
      if (u === 10 && row === 'h16') return 'Too late to surrender. Hit or stand is a coin flip here, not a cent apart on 10 dollars; the rule to keep is hit.';
      return `Surrender is only for your first two cards. Now hit: ${upName(u)} makes 17 or more ${makes} times in 100.`;
    }
    if (act === 'T') return `Doubling is only for two cards. With 18 against ${upName(u)}, which breaks ${b} times in 100, you are ahead: leave it.`;
    return kind === 's' ? 'Doubling is only for two cards. Take one more all the same: the ace falls back to 1, so nothing can break you.'
      : `Doubling is only for two cards. Take one all the same: nothing breaks a hard ${v}.`;
  }
  if (kind === 'h') {
    if (row === 'h8') return `No card can break a hard ${v}, so take one. It is too small to put more money on.`;
    if (t <= 11) {
      if (act === 'D') return `Four cards in thirteen make it ${t + 10}, and ${upName(u)} breaks ${b} times in 100. Now is the time for more money.`;
      if (t === 9) return u === 2 ? `Close, but a 2 breaks only ${b} times in 100. Take a card for the bet you have; doubling 9 begins at a 3.` : `${U} makes 17 or more ${makes} times in 100. Your 9 needs a card, not a second bet.`;
      if (t === 10) return `With ${u === 1 ? 'an ace' : 'a 10'} up, the dealer ends on 20 or 21 too often for a second bet. Take your card for the first one.`;
      return 'An ace is too strong for a second bet, and doubling gives you one card only. Hit, and stay free to take another.';
    }
    if (row === 'h17') return v >= 19 ? `${v} is a hand to be glad of. Leave it alone.` : `${count(v - 8)[0].toUpperCase() + count(v - 8).slice(1)} cards in thirteen break ${v === 18 ? 'an 18' : 'a 17'}. ${weak ? `And ${upName(u)} breaks by itself ${b} times in 100.` : v === 18 && u >= 7 && u <= 8 ? 'And 18 is ahead here.' : 'It is not a good hand, but a card makes it worse.'}`;
    if (act === 'S') return `${U} breaks ${b} times in 100${t === 12 ? `. Any ten breaks you first, so let the dealer draw it.` : `, and then even ${t} wins. The next card may well break you first.`}`;
    if (act === 'R') return row === 'h15' ? `Hit or stand, 15 against a 10 loses more than half your bet in the long run. Surrender costs exactly half.`
      : `The worst hand there is: eight cards in thirteen break it, and ${upName(u)} makes 17 or more ${makes} times in 100.`;
    if (t === 12 && weak) return `Only a ten breaks 12, four cards in thirteen. ${U} breaks ${b} times in 100, not quite enough to wait for.`;
    return `${U} makes 17 or more ${makes} times in 100, and standing on ${t} loses to all of them. ${t === 16 ? 'It feels wrong; hit anyway.' : t === 15 ? 'Hit, even if it often breaks.' : 'So take the card.'}`;
  }
  if (kind === 's') {
    if (row === 's19') return `19 already wins more than it loses. ${weak ? 'Doubling looks tempting, but it earns less.' : 'Leave it alone.'}`;
    if (row === 's20') return 'Twenty. Only 21 beats it, so leave it alone.';
    if (row === 's18') {
      if (act === 'S') return u === 2 ? 'Good enough to keep: 18 is ahead of a 2, and doubling begins one card later, at a 3.' : `18 is ${u === 7 ? 'one better than the 17 a 7 most often makes' : 'level with what an 8 most often makes'}. Keep it.`;
      if (act === 'H') return `18 looks finished, but ${upName(u)} makes better too often. The ace falls back to 1, so one card cannot break you.`;
      return `No card breaks you, and ${upName(u)} breaks ${b} times in 100. You are ahead: put the second bet out.`;
    }
    if (act === 'D') return `One card cannot break you, and ${upName(u)} breaks ${b} times in 100. Put more money out while the dealer is weak.`;
    return row === 's17' ? `Never stand on soft 17: it beats nothing unless the dealer breaks. ${weak ? 'A 2 is not weak enough to double.' : 'A card cannot break you.'}`
      : `The ace counts as 1 whenever you need it, so a card costs nothing. ${weak ? `${U} is not weak enough for a second bet.` : `${U} is too strong for a second bet.`}`;
  }
  if (t === 1) return 'Together they are a poor 12. Apart, each is an 11 waiting for a ten, even with just one card to come on each.';
  if (t === 8) return `16 is the worst hand there is; an 8 is a fair start. ${weak || u === 7 ? 'Two fair starts beat one bad hand.' : `Against ${upName(u)} you still lose, but less than in any other way.`}`;
  if (t === 10) return 'You hold 20. Only 21 beats it. Never break up a winning hand for two unfinished ones.';
  if (t === 5) return act === 'D' ? `Forget the pair: this is a 10. ${U} breaks ${b} times in 100, so double it.` : `Forget the pair: this is a 10. With ${upName(u)} up, take a card and leave the second bet in your stack.`;
  if (t === 9) return act === 'P' ? (weak ? `18 is good; two hands that start with 9 earn more while ${upName(u)} breaks ${b} times in 100.` : `${U} often ends on ${u + 10}, and your 18 ${u === 8 ? 'only ties that' : 'loses to that'}. Two nines have the better chance.`)
    : u === 7 ? 'A 7 most often ends on 17, and your 18 beats it. The one middle card where nines stay together.' : `Against ${upName(u)} two nines only put more money in danger. Stay on 18.`;
  if (t === 4) return act === 'P' ? `${U} breaks ${b} times in 100, and after the split you may double. Only a 5 and a 6 are weak enough.` : `No card breaks an 8, so take one. A 4 alone is a poor start${weak ? '; only a 5 or a 6 makes it worth splitting' : ''}.`;
  if (act === 'P') return { 6: `12 breaks on any ten. Two hands from 6 do better while ${upName(u)} breaks ${b} times in 100.`, 7: u === 7 ? '14 loses to the 17 a 7 likes to make. Two hands from 7 can tie it or beat it.' : `14 wins only when the dealer breaks. Two hands from 7 can win by themselves.` }[t]
    ?? `${u === 7 ? 'A 7 often stops at 17, and two hands can pass that.' : `${U} breaks ${b} times in 100, so have two bets out.`} You may double after the split, and that beats hitting.`;
  return t <= 3 ? `Too strong a card to put a second bet against. No card breaks ${upName(2 * t)}, so take one.` : `${U} makes 17 or more ${makes} times in 100. Do not send a second bet after the first: hit the ${2 * t}.`;
}
// What the other answer would have cost, on a bet of 10 dollars.
export function price(cards, up, can, chose, odds) {
  const { act } = answer(cards, up, can), { v, soft } = total(cards), pair = can.P && worth(cards[0].r);
  const o = pair ? odds.two[`p${pair}:${up}`] : odds[cards.length === 2 ? 'two' : 'three'][`${soft ? 's' : 'h'}${v}:${up}`];
  if (!o || chose === act || o[chose] === undefined || o[act] === undefined) return '';
  const d = (o[act] - o[chose]) * 25; // the chip on the table
  return d < 0.25 ? `${ING[chose]} is very nearly as good.` : `${ING[chose]} costs ${d.toFixed(2)} more on this 25.`;
}
export const verdict = (ok, act) => (ok ? `Right. ${NAME[act]}.` : `No. ${NAME[act]}.`);
export const INSURANCE = 'Never. It pays 2 to 1, but the dealer has the ten under the ace only 4 times in 13. Say no, whatever you hold.';
export const daysTo = (evening, now = new Date()) => { const [y, m, d] = evening.split('-').map(Number); return Math.round((Date.UTC(y, m - 1, d) - Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())) / 864e5); };
export const countdown = (evening, now) => { const n = daysTo(evening, now); return n > 1 ? `${n} days to the table.` : n === 1 ? 'Tomorrow at the table.' : n === 0 ? 'Tonight at the table.' : 'The dealer knows you now.'; };
