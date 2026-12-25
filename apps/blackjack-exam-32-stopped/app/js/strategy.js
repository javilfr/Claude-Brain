// The one right answer at these tables: six decks, the dealer stands on every 17, double after a split, late surrender.
// S stand, H hit, D double (else hit), T double (else stand), P split, R surrender (else hit). Columns: the dealer's 2 3 4 5 6 7 8 9 10 A.
export const UPS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 1];
export const CHART = {
  h8: 'HHHHHHHHHH', h9: 'HDDDDHHHHH', h10: 'DDDDDDDDHH', h11: 'DDDDDDDDDH', h12: 'HHSSSHHHHH', h13: 'SSSSSHHHHH', h14: 'SSSSSHHHHH',
  h15: 'SSSSSHHHRH', h16: 'SSSSSHHRRR', h17: 'SSSSSSSSSS',
  s13: 'HHHDDHHHHH', s14: 'HHHDDHHHHH', s15: 'HHDDDHHHHH', s16: 'HHDDDHHHHH', s17: 'HDDDDHHHHH', s18: 'STTTTSSHHH', s19: 'SSSSSSSSSS', s20: 'SSSSSSSSSS',
  p2: 'PPPPPPHHHH', p3: 'PPPPPPHHHH', p4: 'HHHPPHHHHH', p5: 'DDDDDDDDHH', p6: 'PPPPPHHHHH', p7: 'PPPPPPHHHH', p8: 'PPPPPPPPPP', p9: 'PPPPPSPPSS', p10: 'SSSSSSSSSS', p1: 'PPPPPPPPPP',
};
export const ROWS = Object.keys(CHART);
export const CELLS = ROWS.flatMap((r) => UPS.map((u) => `${r}:${u}`));
export const worth = (rank) => (rank === 'A' ? 1 : 'TJQK'.includes(rank) ? 10 : Number(rank));
export const total = (cards) => {
  const hard = cards.reduce((a, c) => a + worth(c.r), 0), soft = hard <= 11 && cards.some((c) => c.r === 'A');
  return { v: soft ? hard + 10 : hard, soft };
};
const row = (kind, v) => (kind === 'h' ? 'h' + Math.min(17, Math.max(8, v)) : kind === 's' ? 's' + Math.min(20, v) : 'p' + v);
// can: { D, P, R }: what the table allows at this moment
export function answer(cards, up, can) {
  const { v, soft } = total(cards), pair = cards.length === 2 && worth(cards[0].r) === worth(cards[1].r) && worth(cards[0].r);
  const r = pair && can.P ? row('p', pair) : soft ? (v === 12 ? 's13' : row('s', v)) : row('h', v);
  const code = CHART[r][UPS.indexOf(up)];
  const act = code === 'D' ? (can.D ? 'D' : 'H') : code === 'T' ? (can.D ? 'D' : 'S') : code === 'R' ? (can.R ? 'R' : 'H') : code;
  const plain = code === 'T' ? 'D' : code;
  return { act, row: r, key: `${r}:${up}${act === plain ? '' : ':n'}` }; // :n, the same cards when doubling or giving up is no longer possible
}
export const right = (key) => { const [r, u, n] = key.split(':'), c = CHART[r][UPS.indexOf(+u)]; return !n ? (c === 'T' ? 'D' : c) : c === 'T' ? 'S' : 'H'; };
