// What a battle on real ground (js/lands.js) lays out by itself: ore, fruit and wood where the game needs them, and ground that must stay clear.
//   land: rich(country, { spots: [['stone', 40, 61, 4]], bare: [[50, 69, 9]], also: { starts: [...], inland: true } })
// It gives a land like country.with(). Places as everywhere in js/missions/, without O.
// spots: about n tiles of 'tree', 'stone', 'iron' or 'berry' round a place, never in water or on a crag; bare: no trees within r, and no wells, carts or cattle.
export const rich = (country, { spots = [], bare = [], also = {} }) => {
  const clear = (x, y) => bare.some(([a, b, r]) => Math.hypot(x - a, y - b) < r), under = also.grow || country.grow;
  return country.with({
    ...also,
    keep: also.keep ? (x, y) => clear(x, y) || also.keep(x, y) : clear,
    grow(x, y, rnd) {
      if (!'#~='.includes(country.kind(x, y))) {
        const at = spots.find(([, a, b, n]) => Math.hypot(x - a, y - b) < Math.sqrt(n / Math.PI) + 0.2);
        if (at) return at[0] !== 'tree' || rnd() < 0.85 ? at[0] : null;
        if (clear(x, y)) return null;
      }
      return under.call(this, x, y, rnd);
    },
  });
};
