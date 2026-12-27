// The heads for tools/tests/first_hand.cjs: the practice players of open matches (levels_play.mjs), whose every order is carried out by the mouse hand of first_hand.cjs.
import { Person } from './levels_play.mjs';
let head = null, t = 0;
export const PLAY = { open(g, kind) { if (!head || head.real !== g) { head = new Person(g, kind); t = g.time; } for (let n = Math.min(12, Math.max(1, Math.round(g.time - t))); n > 0; n--) { head.hand.orders = 9; head.hand.fight = false; head.update(1); } t = g.time; } };
