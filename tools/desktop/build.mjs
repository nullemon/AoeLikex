// Builds the program:   cd tools/desktop && npm ci && node build.mjs          dist/LegendsOfIndia-win/LegendsOfIndia.exe   (Windows, 64 bit; can be built on any computer)
//                       node build.mjs linux                                  dist/LegendsOfIndia-linux/LegendsOfIndia     (the same for Linux, for tests)
// Electron is fetched once from its makers' page, its checksum is compared with the one written here, and it is kept in dist/.cache. Nothing in dist/ belongs in the repository.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import crypto from 'node:crypto'; import { execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../..'), DIST = path.join(ROOT, 'dist'), pack = JSON.parse(fs.readFileSync(path.join(HERE, 'package.json'), 'utf8')), V = pack.electronVersion;
const SUMS = { // from checksums.json in the package "electron" on npm; to be changed together with electronVersion
  'win32-x64': '995589212d0daceb6e37e828dcc565765c343aba9bf2b7acbc4f912c8b1be3b3',
  'linux-x64': 'fac4e412c83c71d4fe78c098aba46486db84e76e7511bce28dfe914ee2c737a3',
};
const win = process.argv[2] !== 'linux', kind = win ? 'win32-x64' : 'linux-x64', OUT = path.join(DIST, win ? 'LegendsOfIndia-win' : 'LegendsOfIndia-linux');

// What the game needs. Everything else in the repository stays out: tools/, docs/, art/, alpha/, writing/, raw recordings, tests, README and HANDOFF.
const TAKE = ['index.html', 'css', 'js', 'assets'], EXT = new Set(['.html', '.css', '.js', '.json', '.png', '.webp', '.jpg', '.mp3', '.mp4', '.woff2', '.txt']); // .webm: the films lie there twice, and the program can play .mp4
const left = {};

async function electron() {
  const name = `electron-v${V}-${kind}.zip`, at = path.join(DIST, '.cache', name), sum = (b) => crypto.createHash('sha256').update(b).digest('hex');
  if (fs.existsSync(at)) { const b = fs.readFileSync(at); if (sum(b) === SUMS[kind]) return b; }
  const url = `https://github.com/electron/electron/releases/download/v${V}/${name}`; console.log('fetching', url);
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}. Load it by hand and put it into dist/.cache/`);
  const b = Buffer.from(await r.arrayBuffer()); if (sum(b) !== SUMS[kind]) throw new Error('The checksum of Electron is wrong: nothing is built.');
  fs.mkdirSync(path.dirname(at), { recursive: true }); fs.writeFileSync(at, b); return b;
}
function unzip(b, to) {
  let e = b.length - 22; while (b.readUInt32LE(e) !== 0x06054b50) e--; let p = b.readUInt32LE(e + 16);
  for (let n = b.readUInt16LE(e + 10); n--;) {
    const how = b.readUInt16LE(p + 10), size = b.readUInt32LE(p + 20), a = b.readUInt16LE(p + 28), x = b.readUInt16LE(p + 30), c = b.readUInt16LE(p + 32), mode = b.readUInt32LE(p + 38) >>> 16, h = b.readUInt32LE(p + 42), name = b.toString('utf8', p + 46, p + 46 + a); p += 46 + a + x + c;
    const f = path.join(to, name); if (!f.startsWith(to + path.sep)) throw new Error('strange name in the archive: ' + name); if (name.endsWith('/')) { fs.mkdirSync(f, { recursive: true }); continue; }
    const s = h + 30 + b.readUInt16LE(h + 26) + b.readUInt16LE(h + 28), raw = b.subarray(s, s + size); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, how ? zlib.inflateRawSync(raw) : raw); if (mode & 0o111 && process.platform !== 'win32') fs.chmodSync(f, mode & 0o777);
  }
}
function take(from, to) {
  const s = fs.statSync(from); if (path.basename(from).startsWith('.')) return;
  if (s.isDirectory()) { for (const n of fs.readdirSync(from)) take(path.join(from, n), path.join(to, n)); return; }
  const ext = path.extname(from).toLowerCase(); if (!EXT.has(ext)) { left[ext || path.basename(from)] = (left[ext || path.basename(from)] || 0) + s.size; return; }
  fs.mkdirSync(path.dirname(to), { recursive: true }); fs.copyFileSync(from, to);
}
const weigh = (at) => { const s = fs.lstatSync(at); return s.isDirectory() ? fs.readdirSync(at).reduce((n, f) => n + weigh(path.join(at, f)), 0) : s.size; }, mb = (n) => (n / 1e6).toFixed(0) + ' MB';

try { execFileSync(process.platform === 'win32' ? 'python' : 'python3', [path.join(ROOT, 'tools/stamp.py'), '--check'], { stdio: 'pipe' }); } catch (e) { if (e.code !== 'ENOENT') console.warn('NOTE: python3 tools/stamp.py should be run first, the version marks are old.'); }
const zip = await electron(); fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true }); unzip(zip, OUT);
const app = path.join(OUT, 'resources/app'); fs.rmSync(path.join(OUT, 'resources/default_app.asar'), { force: true });
for (const f of fs.readdirSync(path.join(OUT, 'locales'))) if (f !== 'en-US.pak') fs.rmSync(path.join(OUT, 'locales', f)); // words of the browser itself, never seen
for (const n of TAKE) take(path.join(ROOT, n), path.join(app, 'game', n));
for (const f of ['main.js', 'preload.cjs', 'icon.png']) fs.copyFileSync(path.join(HERE, f), path.join(app, f));
const { name, productName, version, author, type, main } = pack; fs.writeFileSync(path.join(app, 'package.json'), JSON.stringify({ name, productName, version, author, type, main }, null, 2));
const page = path.join(app, 'game/index.html'); fs.writeFileSync(page, fs.readFileSync(page, 'utf8').replace(/<meta name="claude:search"[^>]*>\n?/, '')); // a line for a web page only
fs.renameSync(path.join(OUT, 'LICENSE'), path.join(OUT, 'LICENSE.electron.txt')); fs.copyFileSync(path.join(ROOT, 'tools/desktop/SOURCES.txt'), path.join(OUT, 'SOURCES.txt')); /* the source of the heights asks to be named */ // LICENSES.chromium.html lies there already
const exe = path.join(OUT, win ? 'LegendsOfIndia.exe' : 'LegendsOfIndia'); fs.renameSync(path.join(OUT, win ? 'electron.exe' : 'electron'), exe);

const { flipFuses, FuseVersion, FuseV1Options: F } = await import('@electron/fuses'); // the program cannot be used as anything else than this game
await flipFuses(exe, { version: FuseVersion.V1, [F.RunAsNode]: false, [F.EnableNodeOptionsEnvironmentVariable]: false, [F.EnableNodeCliInspectArguments]: false, [F.GrantFileProtocolExtraPrivileges]: false });
if (win) { // its own icon, name and version
  const { NtExecutable, NtExecutableResource, Resource, Data } = await import('resedit'), nt = NtExecutable.from(fs.readFileSync(exe)), res = NtExecutableResource.from(nt);
  const icon = Data.IconFile.from(fs.readFileSync(path.join(HERE, 'icon.ico'))), old = Resource.IconGroupEntry.fromEntries(res.entries)[0]; Resource.IconGroupEntry.replaceIconsForResource(res.entries, old.id, old.lang, icon.icons.map((i) => i.data));
  const v = Resource.VersionInfo.fromEntries(res.entries)[0], lang = v.getAllLanguagesForStringValues()[0], n = version.split('.').map(Number); v.setFileVersion(n[0], n[1], n[2], 0, lang.lang); v.setProductVersion(n[0], n[1], n[2], 0, lang.lang);
  v.setStringValues(lang, { ProductName: productName, FileDescription: productName, CompanyName: author, LegalCopyright: author, InternalName: 'LegendsOfIndia', OriginalFilename: 'LegendsOfIndia.exe' }); v.removeStringValue(lang, 'SquirrelAwareVersion'); v.outputToResourceEntries(res.entries);
  res.outputResource(nt); fs.writeFileSync(exe, Buffer.from(nt.generate()));
}
console.log(`${path.relative(ROOT, exe)}, version ${version}, Electron ${V}\n  all together ${mb(weigh(OUT))}: the game ${mb(weigh(path.join(app, 'game')))}, the program around it ${mb(weigh(OUT) - weigh(app))}`);
for (const [k, n] of Object.entries(left)) console.log(`  left out: ${k} ${mb(n)}`);
