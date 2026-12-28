// The little that the page may ask of the program: window.DESKTOP. In a browser there is no such thing, and the game shows no "Quit" there.
const { contextBridge, ipcRenderer: ipc } = require('electron');
let full = ipc.sendSync('isfull');
const heard = new Set(); ipc.on('full', (e, on) => { full = on; for (const f of heard) f(on); });
contextBridge.exposeInMainWorld('DESKTOP', {
  full: () => full, turn: () => ipc.send('turn'), onFull: (f) => { heard.add(f); },
  quit: () => ipc.send('quit'), staying: () => ipc.send('staying'), onAsk: (f) => { ipc.on('ask', () => f()); }, // ask: somebody wants to close the window
});
