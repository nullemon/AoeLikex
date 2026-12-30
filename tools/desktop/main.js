// Legends of India as a program of its own (Electron). It shows the same game as the browser does. The files lie beside this one in game/ and are handed to the page by a
// protocol of our own, game://india/. There is no server and no port, and nothing goes to the internet or comes from it. How it is built: build.mjs.
import { app, BrowserWindow, Menu, ipcMain, protocol, session } from 'electron';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { Readable } from 'node:stream';

const HERE = path.dirname(fileURLToPath(import.meta.url)), GAME = path.join(HERE, 'game'), HOME = 'game://india/index.html';
app.setName('Legends of India'); const KEPT = path.join(app.getPath('appData'), 'Legends of India'), OLD = path.join(app.getPath('appData'), 'Age of India'); // until December 2026 the game was called Age of India: what was saved then comes along
try { if (!fs.existsSync(KEPT) && fs.existsSync(OLD)) fs.renameSync(OLD, KEPT); } catch (e) { /* in use or not allowed: then the old folder goes on */ } app.setPath('userData', !fs.existsSync(KEPT) && fs.existsSync(OLD) ? OLD : KEPT); // saved games, volumes and settings lie here, away from the program: a new version finds them again
const NOTE = path.join(app.getPath('userData'), 'window.json');

app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required'); // sound from the first moment
app.commandLine.appendSwitch('force_high_performance_gpu');                   // the strong graphics card where there are two
for (const s of ['disable-background-networking', 'disable-component-update', 'disable-domain-reliability', 'no-pings', 'disable-breakpad']) app.commandLine.appendSwitch(s);
app.commandLine.appendSwitch('host-resolver-rules', 'MAP * ~NOTFOUND'); app.commandLine.appendSwitch('no-proxy-server'); // whatever the browser inside should try by itself: no address on the internet is ever found
app.commandLine.appendSwitch('disable-features', 'SpareRendererForSitePerProcess,HardwareMediaKeyHandling,MediaSessionService'); // the media keys belong to the player's own music
protocol.registerSchemesAsPrivileged([{ scheme: 'game', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true, codeCache: true } }]);
Menu.setApplicationMenu(null); // no menu bar, and with it go the browser's keys: load again, close, zoom, print, developer tools

const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json', png: 'image/png', webp: 'image/webp', jpg: 'image/jpeg', svg: 'image/svg+xml', mp3: 'audio/mpeg', ogg: 'audio/ogg', wav: 'audio/wav', mp4: 'video/mp4', webm: 'video/webm', woff2: 'font/woff2' };
const RULES = "default-src 'self' data: blob:; script-src 'self' 'unsafe-inline' blob:; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-src 'none'; form-action 'none'";
const plain = (status, headers = {}) => new Response(null, { status, headers });

async function serve(request) {
  if (request.method !== 'GET' && request.method !== 'HEAD') return plain(405);
  let file; try { const u = new URL(request.url); if (u.host !== 'india') return plain(404); file = path.normalize(path.join(GAME, decodeURIComponent(u.pathname))); } catch (e) { return plain(400); }
  if (!file.startsWith(GAME + path.sep)) return plain(403);
  let size; try { const s = await fs.promises.stat(file); if (!s.isFile()) return plain(404); size = s.size; } catch (e) { return plain(404); }
  const headers = { 'content-type': TYPES[path.extname(file).slice(1).toLowerCase()] || 'application/octet-stream', 'accept-ranges': 'bytes', 'cache-control': 'no-cache', 'x-content-type-options': 'nosniff', 'content-security-policy': RULES };
  const want = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range') || ''); let from = 0, to = size - 1, status = 200;
  if (want && (want[1] || want[2])) { // films and music ask for a part of the file
    if (want[1]) { from = +want[1]; if (want[2]) to = Math.min(to, +want[2]); } else from = Math.max(0, size - +want[2]);
    if (from > to) return plain(416, { 'content-range': `bytes */${size}` });
    status = 206; headers['content-range'] = `bytes ${from}-${to}/${size}`;
  }
  headers['content-length'] = String(size ? to - from + 1 : 0);
  if (request.method === 'HEAD' || !size) return new Response(null, { status, headers });
  if (status === 200 && size < 4 * 2 ** 20) return new Response(await fs.promises.readFile(file), { status, headers });
  return new Response(Readable.toWeb(fs.createReadStream(file, { start: from, end: to })), { status, headers });
}

let win = null, sure = false, asked = 0;
const remembered = () => { try { return JSON.parse(fs.readFileSync(NOTE, 'utf8')); } catch (e) { return {}; } };
const remember = () => { if (win) try { fs.writeFileSync(NOTE, JSON.stringify({ full: win.isFullScreen(), box: win.getNormalBounds() })); } catch (e) { /* then it begins as the first time */ } };
const turn = () => { if (win) win.setFullScreen(!win.isFullScreen()); };
const keep = () => { session.defaultSession.flushStorageData(); }; // saved games go to the disk now: left alone, the browser inside puts it off for a minute and more, and a power cut would take the last save with it
const quit = () => { sure = true; remember(); keep(); app.quit(); };

function open() {
  const was = remembered(), box = was.box && was.box.width >= 1024 && was.box.height >= 576 ? { width: was.box.width, height: was.box.height } : { width: 1280, height: 720 };
  win = new BrowserWindow({
    ...box, minWidth: 1024, minHeight: 576, center: true, fullscreen: was.full !== false, fullscreenable: true, show: false, backgroundColor: '#000000', title: 'Legends of India', icon: path.join(HERE, 'icon.png'), autoHideMenuBar: true,
    webPreferences: { preload: path.join(HERE, 'preload.cjs'), sandbox: true, contextIsolation: true, nodeIntegration: false, devTools: false, spellcheck: false, webviewTag: false },
  });
  win.once('ready-to-show', () => { win.show(); win.focus(); }); // black until the first picture is there
  win.on('page-title-updated', (e) => e.preventDefault());
  for (const [ev, on] of [['enter-full-screen', true], ['leave-full-screen', false]]) win.on(ev, () => { win.webContents.send('full', on); remember(); });
  win.on('close', (e) => { // the cross of the window, Alt+F4: the page is asked, it may have a battle to keep. If it does not answer, the window closes all the same
    if (sure) return; e.preventDefault(); const mine = ++asked; win.webContents.send('ask');
    setTimeout(() => { if (asked === mine && !sure) quit(); }, 2500);
  });
  win.on('query-session-end', () => { sure = true; keep(); }); win.on('session-end', () => { sure = true; keep(); }); // Windows is shut down: do not hold it up
  win.on('closed', () => { win = null; });
  const web = win.webContents;
  web.setWindowOpenHandler(() => ({ action: 'deny' }));
  web.on('will-navigate', (e) => { if (!e.url.startsWith('game://india/')) e.preventDefault(); });
  web.on('before-input-event', (e, k) => { if (k.type === 'keyDown' && !k.isAutoRepeat && (k.key === 'F11' || (k.key === 'Enter' && k.alt && !k.control))) { e.preventDefault(); turn(); } });
  let fell = 0; web.on('render-process-gone', (e, why) => { if (why.reason === 'clean-exit' || sure) return; if (Date.now() - fell < 60000) return quit(); fell = Date.now(); web.reload(); }); // the page broke down: once more from the start screen, "Continue" has the last minute
  win.loadURL(HOME);
}

if (!app.requestSingleInstanceLock()) app.quit(); // one copy at a time
else {
  app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.show(); win.focus(); } });
  app.on('window-all-closed', () => app.quit());
  ipcMain.on('quit', quit); ipcMain.on('staying', () => { asked++; }); ipcMain.on('turn', turn); ipcMain.on('isfull', (e) => { e.returnValue = !!win && win.isFullScreen(); });
  app.whenReady().then(() => {
    const s = session.defaultSession; protocol.handle('game', serve);
    s.setSpellCheckerLanguages([]); s.setSpellCheckerEnabled(false); // or it fetches a dictionary from the internet at the first start
    s.webRequest.onBeforeRequest({ urls: ['http://*/*', 'https://*/*', 'ws://*/*', 'wss://*/*', 'ftp://*/*', 'file:///*'] }, (d, done) => done({ cancel: true })); // nothing goes out
    s.setPermissionRequestHandler((w, what, done) => done(false)); s.setPermissionCheckHandler(() => false); s.on('will-download', (e) => e.preventDefault());
    open(); setInterval(keep, 10000);
  });
}
