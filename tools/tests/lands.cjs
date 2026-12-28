// The small views of the lands for the panel of Single Player, taken from the game itself:   node tools/tests/lands.cjs <address of the game> <folder for the pictures> [land ...]
const { chromium } = require('playwright'), { execFileSync } = require('child_process');
(async () => {
  const [at, to, ...some] = process.argv.slice(2), b = await chromium.launch();
  try {
    for (const l of some.length ? some : ['ganges', 'mewar', 'kaveri', 'punjab', 'narmada', 'godavari', 'odisha', 'tungabhadra']) {
      const p = await b.newPage({ viewport: { width: 1000, height: 900 } }); p.setDefaultTimeout(240000); p.on('pageerror', (e) => console.log('ERR', e.stack.slice(0, 300)));
      await p.goto(`${at}/?seed=5&land=${l}`); await p.waitForFunction(() => document.getElementById('btn-start') && !document.getElementById('btn-start').disabled);
      await p.evaluate(() => { document.querySelector('[data-age="2"]').click(); document.getElementById('btn-start').click(); }); await p.waitForFunction(() => window.app && app.game); await p.waitForTimeout(1500);
      await p.evaluate(() => { app.game.revealAll(); app.renderer.zoomTo = app.renderer.zoomMin(); document.getElementById('toasts')?.remove(); }); await p.waitForTimeout(5000);
      await p.screenshot({ path: `${to}/${l}.png`, clip: { x: 300, y: 190, width: 400, height: 400 } }); await p.close();
      execFileSync('python3', ['-c', 'import sys; from PIL import Image; i = Image.open(sys.argv[1]).convert("RGB").resize((144, 144), Image.LANCZOS); i.save(sys.argv[2], quality=84)', `${to}/${l}.png`, `${to}/${l}.webp`]); require('fs').unlinkSync(`${to}/${l}.png`); console.log(l);
    }
  } finally { await b.close(); }
})();
