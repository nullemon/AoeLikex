// node --import ./tools/great.mjs tools/tests/<test>.mjs: runs any test with the great siege machines, as if their new pictures were there already (js/bigsiege.js). Without the pictures all rules run with the small ones.
import { readFileSync } from 'node:fs'; import { bigsiege } from '../js/bigsiege.js';
const man = JSON.parse(readFileSync(new URL('../assets/sprites/manifest.json', import.meta.url))), pic = (w, h) => ({ pixel: 2, dirs: [0], anims: { idle: [0, 1] }, frames: [[0, 0, w, h, w / 2, h - 30, 0]] });
bigsiege({ units: { ...man.units, stonethrower: pic(330, 310), mahashila: pic(320, 280), rathamusala: pic(300, 260), siegegun: pic(270, 170), ram: pic(280, 210) } });
