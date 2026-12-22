// Visual styles to choose between. Pick one with ?look=<key> in the address.
export const LOOKS = {
  classic: { name: 'Classic', grass: [98, 132, 56], dirt: [150, 125, 86] },
  pixel: { name: 'Pixel 1997', grass: [92, 124, 50], dirt: [158, 128, 84], pixel: 2, filter: 'contrast(1.12) saturate(1.1)', vary: 0.1 },
  retro: { name: 'Chunky 16-bit', grass: [84, 140, 60], dirt: [176, 140, 86], pixel: 3, filter: 'url(#poster) saturate(1.25)', outline: '#1a1208', vary: 0.06, flat: true },
  ink: { name: 'Storybook ink', grass: [150, 168, 104], dirt: [205, 184, 140], outline: '#2a1a10', filter: 'saturate(0.82) sepia(0.18) contrast(1.05)', vary: 0.08, flat: true },
  dry: { name: 'Dry season', grass: [158, 150, 84], dirt: [190, 132, 78], apron: [196, 126, 66], filter: 'saturate(0.95) contrast(1.05)', shadow: 0.3,
    light: ['rgba(255,214,150,0.16)', 'rgba(120,60,20,0.14)'] },
  monsoon: { name: 'Monsoon', grass: [52, 108, 52], dirt: [104, 88, 62], filter: 'saturate(1.15) brightness(0.92) contrast(1.08)', shadow: 0.22,
    light: ['rgba(170,200,215,0.20)', 'rgba(10,30,40,0.38)'] },
  golden: { name: 'Golden hour', grass: [120, 128, 52], dirt: [172, 128, 78], apron: [190, 124, 64], filter: 'contrast(1.12) saturate(1.12)', shadow: 0.42, long: true,
    light: ['rgba(255,170,70,0.24)', 'rgba(70,20,40,0.30)'] },
  miniature: { name: 'Court miniature', grass: [168, 188, 132], dirt: [226, 200, 160], outline: '#5a3a1c', filter: 'url(#poster) saturate(0.9) sepia(0.12)', vary: 0.04, flat: true,
    light: ['rgba(255,244,214,0.12)', 'rgba(150,110,60,0.16)'] },
  gritty: { name: 'Gritty', grass: [74, 92, 52], dirt: [118, 102, 80], apron: [120, 96, 70], filter: 'saturate(0.62) contrast(1.22) brightness(0.95)', shadow: 0.45,
    light: ['rgba(0,0,0,0)', 'rgba(0,0,0,0.5)'] },
};

let key = 'classic';
try {
  const q = new URLSearchParams(location.search).get('look') || localStorage.getItem('look');
  if (q && LOOKS[q]) key = q;
} catch (e) { /* no address or storage to read */ }
export const LOOK = { key, ...LOOKS[key] };

// Switch style while the page is open. The caller repaints tiles and sprites afterwards.
export function setLook(k) {
  if (!LOOKS[k]) return;
  for (const f of Object.keys(LOOK)) delete LOOK[f];
  Object.assign(LOOK, { key: k }, LOOKS[k]);
  try { localStorage.setItem('look', k); } catch (e) { /* storage unavailable */ }
}
