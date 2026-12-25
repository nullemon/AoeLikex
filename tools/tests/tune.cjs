// Is a piece of music that is unpacked in bodies (js/tune.js) the very same as the whole one? Needs Playwright and the game on http://localhost:8123.   node tools/tests/tune.cjs [48000|44100] [pieces, with commas]
// Every piece is laid together from its bodies as Line does it, two rounds long, and compared with the whole piece as the browser unpacks it, at 44.1 and at 48 kHz.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', (e) => console.log('ERR', e.message)); await p.goto('http://localhost:8123/README.md'); let bad = 0;
  const only = process.argv[3] || ''; for (const rate of process.argv[2] ? [+process.argv[2]] : [48000, 44100]) {
    const out = await p.evaluate(async ([rate, only]) => {
      const { Tune, unpack } = await import('/js/tune.js'), info = await (await fetch('/assets/music/pieces.json')).json(), c = new OfflineAudioContext(2, 128, rate), rows = [];
      for (const name of Object.keys(info)) {
        if (only && !only.split(',').includes(name)) continue;
        const r = await fetch(`/assets/music/${name}.mp3`); if (!r.ok) { rows.push([name, 'missing']); continue; } const bytes = await r.arrayBuffer(), whole = await unpack(c, bytes.slice(0)), alone = await new Tune(new OfflineAudioContext(2, 128, rate), bytes, info[name]).open(), t = await new Tune(c, bytes, info[name]).open();
        const rounds = t.round ? 2 : 1, n = t.size * rounds, sum = [0, 1].map(() => new Float32Array(n + 1000)); let big = 0, ms = 0;
        for (let q = 0; q < rounds; q++) for (let k = 0; k < t.parts; k++) { const s = performance.now(), o = await t.part(k, q + k > 0); ms = Math.max(ms, performance.now() - s); big = Math.max(big, o.length * 8 / 2 ** 20); for (const ch of [0, 1]) { const x = o.getChannelData(ch), to = q * t.size + k * t.body; for (let i = 0; i < x.length; i++) sum[ch][to + i] += x[i]; } }
        // the whole one, laid on it where it fits best: against a whole one cut at the same grid (every sample), and against the file as it is (which may lie a part of a sample beside)
        const f = t.f, raw = f && !t.all ? await unpack(c, t.u.slice(f.at[0], f.end).buffer) : null, against = (w, frac, near) => {
          const at = Math.round(t.size / 2), v = (ch, i) => { if (!frac) return w[ch][i] || 0; let s = 0; const q = Math.round(i + frac); for (let m = -24; m <= 24; m++) { const x = i + frac - q - m; s += (w[ch][q + m] || 0) * (Math.abs(x) < 1e-9 ? 1 : Math.sin(Math.PI * x) / Math.PI / x * (0.5 + 0.5 * Math.cos(Math.PI * x / 25))); } return s; };
          let lag = near ?? 0, least = 1e9; if (near === undefined) for (let d = -4000; d <= 4000; d++) { let e = 0; for (let i = 0; i < 500; i++) { const x = sum[0][at + i * 7] - (w[0][at + d + i * 7] || 0); e += x * x; } if (e < least) { least = e; lag = d; } }
          let worst = 0, where = 0, e = 0, d2 = 0; const by = frac ? 331 : 1; for (const ch of [0, 1]) for (let i = frac ? 50 : 0; i < n - 50; i += by) { const m = i % t.size, y = v(ch, m + lag), d = Math.abs(sum[ch][i] - y); if (d > worst) { worst = d; where = i / rate; } e += y * y; d2 += d * d; }
          return { lag, worst, where, db: 10 * Math.log10(d2 / e + 1e-20) };
        }, chans = (b) => [0, 1].map((ch) => b.getChannelData(ch)), A = against(chans(raw || whole)); const near = against(chans(whole)).lag; let B = { db: 0 }; for (let k = -10; k <= 10; k++) { const q = against(chans(whole), k / 20 || 1e-6, near); if (q.db < B.db) B = { ...q, frac: k / 20 }; }
        rows.push([name, alone.all ? 'not cut when it is the first' : '', t.all ? 'WHOLE' : 'cut', t.round ? 'round' : 'once', `grid: ${A.db.toFixed(0)} dB, worst ${A.worst.toFixed(5)} at ${A.where.toFixed(2)} s`, `file: ${B.db.toFixed(0)} dB, ${B.lag + B.frac} samples beside, worst ${(B.worst || 0).toFixed(4)} at ${(B.where || 0).toFixed(2)} s`, `${big.toFixed(1)} MB instead of ${(whole.length * 8 / 2 ** 20).toFixed(0)}`, `${ms.toFixed(0)} ms`, A.worst > 0.004 || B.db > -45 || t.all ? 'WRONG' : 'ok']);
      }
      return rows;
    }, [rate, only]);
    for (const r of out) { if (r[r.length - 1] !== 'ok') bad++; console.log(rate, r.join(' | ')); }
  }
  console.log(bad ? `${bad} wrong` : 'all well'); await b.close(); process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('FAIL', e.message); process.exit(1); });
