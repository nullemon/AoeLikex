// The story box as a film: node tools/tests/story_film.cjs <outfile.mp4> [id] [1280x720] [fps] [music] [seconds]    (server on 8123, Playwright, ffmpeg)
// Every picture is worked out in peace, one after the other, so a slow computer makes the same film as a quick one. Voices, where they exist, are laid at the moment at which the game would begin them.
const { chromium } = require('playwright'), { spawn, spawnSync } = require('child_process'), fs = require('fs'), path = require('path');
(async () => {
  const [out, id = 'haldighati', size = '1280x720', fps = '24', music = 'story_sad', most = '999'] = process.argv.slice(2), [w, h] = size.split('x').map(Number), root = path.join(__dirname, '..', '..');
  const voice = (n) => path.join(root, 'assets', 'voice', 'stories', `${id}_${n}.mp3`), len = (f) => fs.existsSync(f) ? +spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).stdout : 0;
  const b = await chromium.launch(), p = await (await b.newContext({ viewport: { width: w, height: h } })).newPage(); p.on('pageerror', (e) => console.log('ERROR', e.stack.slice(0, 400)));
  await p.goto(`http://localhost:8123/tools/tests/story.html?id=${id}`); await p.waitForFunction(() => window.story && story.on && story.box, {}, { timeout: 120000 });
  const n = await p.evaluate(() => story.pages.length), long = Array.from({ length: n }, (_, k) => len(voice(k + 1)));
  await p.evaluate(async ([fps, long]) => {
    story.pages.forEach((q) => story.need(story.pages.indexOf(q))); await Promise.all(story.pages.map((q) => story.scene(q.picture))); window.marks = {};
    const f = story.frame.bind(story), begin = story.begin.bind(story); story.frame = () => {}; story.begin = () => { begin(); const k = long[story.n]; if (k) story.long = k; window.marks[story.n] ??= story.clock; };
    window.tick = async () => { while (story.go && story.go.hold) await new Promise((ok) => setTimeout(ok, 20)); story.last = performance.now() - 1000 / fps; const r = window.requestAnimationFrame; window.requestAnimationFrame = () => 0; f(story.last + 1000 / fps); window.requestAnimationFrame = r; await new Promise((ok) => setTimeout(ok, 0)); return story.on; };
  }, [+fps, long]);
  const raw = out + '.raw.mp4', enc = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', fps, '-i', '-', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', raw], { stdio: ['pipe', 'inherit', 'inherit'] }); let k = 0;
  while (k < +most * +fps && await p.evaluate(() => tick())) { const shot = await p.screenshot({ type: 'jpeg', quality: 94, animations: 'allow' }); if (!enc.stdin.write(shot)) await new Promise((ok) => enc.stdin.once('drain', ok)); if (++k % 200 === 0) console.log(k, (k / fps).toFixed(0) + ' s'); }
  const marks = await p.evaluate(() => marks); await b.close(); enc.stdin.end(); await new Promise((ok) => enc.on('close', ok));
  const secs = k / fps, said = Object.keys(marks).map(Number).filter((q) => long[q]), args = ['-y', '-loglevel', 'error', '-i', raw, '-stream_loop', '-1', '-i', path.join(root, 'assets', 'music', music + '.mp3'), ...said.flatMap((q) => ['-i', voice(q + 1)])];
  const duck = said.length ? said.map((q) => `between(t,${(marks[q] + 0.6).toFixed(2)},${(marks[q] + long[q] + 1.4).toFixed(2)})`).join('+') : '0', mix = [`[1:a]volume='if(gt(${duck},0),0.32,0.9)':eval=frame,afade=t=in:d=1.5,afade=t=out:st=${Math.max(0, secs - 3).toFixed(2)}:d=3[m]`, ...said.map((q, i) => `[${i + 2}:a]adelay=${Math.round((marks[q] + 1.1) * 1000)}:all=1[v${i}]`), `[m]${said.map((q, i) => `[v${i}]`).join('')}amix=inputs=${said.length + 1}:duration=first:normalize=0[a]`].join(';');
  const r = spawnSync('ffmpeg', [...args, '-filter_complex', mix, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', secs.toFixed(2), '-movflags', '+faststart', out], { stdio: 'inherit' }); if (!r.status) fs.unlinkSync(raw);
  console.log(out, secs.toFixed(1), 's', JSON.stringify(marks), 'voices:', said.length);
})();
