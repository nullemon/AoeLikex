// How long a test plays. A battle with a village lasts about an hour of the game: up to twenty minutes to build, the first battle, and then the war for the camps, which cannot be won before minute 48 (js/missions/goon.js).
// A test that stops after 15 or 25 minutes therefore prints "NO END" for a battle that is going well. LIMIT=<seconds>: another limit. FIRST=1: stop when the first battle is decided, as the quick tests of old did.
export const LIMIT = +(process.env.LIMIT || 7200), FIRST = process.env.FIRST === '1';
export const goes = (g) => !g.over && g.time < LIMIT && !(FIRST && g.task.village && g.task.village.free);
const clock = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
// The result in words: the end of the round, or how far it came; and how the first battle went.
export function result(g) {
  const S = g.task && g.task.village && g.task.village.free, one = S ? `(first battle ${S.won ? 'won' : 'a setback'}${S.why ? ', ' + S.why : ''}, ${clock(S.t)})` : '';
  return `${g.over || (FIRST && S ? 'first battle over' : `NO END in ${clock(LIMIT)}`)} ${g.task.end || ''} ${one}`.replace(/ +/g, ' ').trim();
}
