// The stone tablets that lie over the land (goals, leaders, messages, news, the hint): no name and no word of the picture is written under them.
const WHICH = ['#tasks', '#toasts > *', '#leaders > *', '#news', '#hint', '#works .line > *', '#herald'];
// Where they lie now, in pixels of the page. Not asked in every frame: it costs time.
export const papers = () => WHICH.flatMap((q) => [...document.querySelectorAll(q)]).filter((e) => !e.hidden).map((e) => e.getBoundingClientRect()).filter((r) => r.width > 4 && r.height > 4);
const meets = (P, x, y, w, h) => x < P.right && x + w > P.left && y < P.bottom && y + h > P.top;
// Does a word with its middle at x, y lie under one of them? wide: half of its breadth.
export const covered = (list, x, y, wide, high = 12) => list.some((P) => meets(P, x - wide, y - high, wide * 2, high * 2));
// The height at which a small tablet (x, y, w, h) is free: below whatever covers it, but never lower than `most`.
export function free(list, x, y, w, h, most = 1e9) { for (let k = 0; k < 6; k++) { const P = list.find((q) => meets(q, x, y, w, h)); if (!P) break; y = P.bottom + 4; } return Math.min(y, most); }
