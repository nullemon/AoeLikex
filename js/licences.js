// The page "Licences" in the menu: whoever must be named by the terms of what the game uses, and nobody else. The credits film names only Juke (the owner's wish), so this page is the
// place where it is said: do not take it away while any of this is in the game. The whole list for the makers: docs/licences.md.
const link = (to, text) => `<a href="${to}" target="_blank" rel="noopener" style="color:inherit;overflow-wrap:anywhere">${text}</a>`;
const NAMED = [
  ['The conch that warns of an attack', `“Conch shell.ogg” by David Bolton, from ${link('https://commons.wikimedia.org/wiki/File:Conch_shell.ogg', 'Wikimedia Commons')}. Licence: ${link('https://creativecommons.org/licenses/by/2.5/', 'Creative Commons Attribution 2.5 (CC BY 2.5)')}. Changed: its notes were lengthened and bent, breath and an echo were added.`],
  ['The hills and valleys of the maps', `SRTM and GMTED2010 terrain data courtesy of the U.S. Geological Survey; ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration. Taken from ${link('https://github.com/tilezen/joerd/blob/master/docs/attribution.md', 'Terrain Tiles')}, cut and simplified.`],
];

export function licences(menu) {
  const first = menu.querySelector('.sheet'), page = document.createElement('div'), open = document.createElement('button');
  page.id = 'menu-licences'; page.className = 'sheet closed'; page.hidden = true; page.style.maxWidth = '520px';
  page.innerHTML = `<div class="tale" tabindex="0" style="max-height:calc(100dvh - 190px);overflow-y:auto;padding:2px 8px;margin-bottom:8px">${NAMED.map(([what, who]) => `<p style="margin:4px 0 12px;font-size:16px;line-height:22px"><b style="display:block">${what}</b>${who}</p>`).join('')}</div><button class="primary" type="button" style="width:100%;margin:0">Back</button>`;
  open.type = 'button'; open.id = 'btn-licences'; open.className = 'plain'; open.textContent = 'Licences'; open.style.cssText = 'display:block;margin:6px auto 0;min-height:36px;padding:0 14px;font-size:14px';
  const show = (on) => { first.hidden = on; page.hidden = !on; (on ? page.querySelector('.primary') : open).focus({ focusVisible: false, preventScroll: true }); };
  open.addEventListener('click', () => show(true)); page.querySelector('.primary').addEventListener('click', () => show(false));
  first.append(open); menu.append(page);
}
